"use client";

import { CircleCheck, CircleX, Play } from "lucide-react";
import dynamic from "next/dynamic";
import { useEffect, useRef, useState } from "react";

import { celebrate } from "@/components/motion";
import type { Draft } from "@/lib/draft";
import { CodeRunner, type RunStatus, type SqlResult, type Table } from "@/lib/runner";
import type { SqlSpec } from "@/lib/types";

const CodeEditor = dynamic(() => import("@/components/code-editor"), {
  ssr: false,
  loading: () => <div className="h-48 animate-pulse bg-sunken" />,
});

const START = "SELECT\n";

export function Rows({ columns, rows }: { columns: string[]; rows: unknown[][] }) {
  return (
    <div className="max-h-64 overflow-auto">
      <table className="w-full border-collapse font-mono text-[13px]">
        <thead>
          <tr>
            {columns.map((column, index) => (
              <th
                key={`${column}-${index}`}
                className="sticky top-0 border-b border-line bg-surface px-3 py-1.5 text-left font-medium text-muted"
              >
                {column}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, index) => (
            <tr key={index} className="border-b border-line/60 last:border-0">
              {row.map((cell, position) => (
                <td key={position} className="whitespace-nowrap px-3 py-1.5">
                  {cell === null ? <span className="text-muted">NULL</span> : String(cell)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/** Write a query against a real SQLite database that lives in this tab. */
export function SqlWorkspace({
  spec,
  draft,
  busy,
  onDraft,
  onRun,
  onSubmit,
}: {
  spec: SqlSpec;
  draft: Draft;
  busy: boolean;
  onDraft: (draft: Draft) => void;
  onRun: () => void;
  onSubmit: (input: { is_correct: boolean; code_text?: string; mistake_type?: string }) => void;
}) {
  const code = draft.code.sql ?? START;
  const runner = useRef<CodeRunner | null>(null);
  const [tables, setTables] = useState<Table[] | null>(null);
  const [open, setOpen] = useState(0);
  const [status, setStatus] = useState<RunStatus | null>(null);
  const [result, setResult] = useState<SqlResult | null>(null);
  const editor = useRef<HTMLElement>(null);
  const [failure, setFailure] = useState<string | null>(null);

  useEffect(() => {
    const current = new CodeRunner();
    runner.current = current;
    current.tables(spec).then(setTables, (cause: Error) => {
      if (runner.current === current) setFailure(cause.message);
    });
    return () => {
      runner.current = null;
      current.dispose();
    };
  }, [spec]);

  async function runQuery() {
    setResult(null);
    setFailure(null);
    setStatus("running");
    onRun();
    try {
      runner.current ??= new CodeRunner();
      const next = await runner.current.query(code, spec, setStatus);
      setResult(next);
      if (next.passed) celebrate(editor.current);
    } catch (cause) {
      setFailure(cause instanceof Error ? cause.message : String(cause));
    } finally {
      setStatus(null);
    }
  }

  const table = tables?.[open];
  return (
    <div className="space-y-4">
      <section className="card overflow-hidden" aria-label="Tables">
        <div className="flex gap-1 overflow-x-auto border-b border-line p-2">
          {tables ? (
            tables.map((item, index) => (
              <button
                key={item.name}
                type="button"
                aria-pressed={index === open}
                onClick={() => setOpen(index)}
                className={`min-h-8 rounded-md px-3 font-mono text-[13px] font-medium ${
                  index === open ? "bg-sunken text-ink" : "text-muted hover:text-ink"
                }`}
              >
                {item.name}
              </button>
            ))
          ) : (
            <p className="px-2 py-1.5 text-sm text-muted">Loading the tables…</p>
          )}
        </div>
        {table ? <Rows columns={table.columns} rows={table.rows} /> : null}
      </section>

      <section ref={editor} className="card overflow-hidden" aria-label="Your query">
        <CodeEditor
          language="sql"
          value={code}
          onChange={(value) => {
            setResult(null);
            setFailure(null);
            onDraft({ ...draft, code: { ...draft.code, sql: value } });
          }}
        />
        {failure ? (
          <pre
            role="alert"
            className="whitespace-pre-wrap border-t border-line bg-bad-soft p-4 font-mono text-[13px] text-bad"
          >
            {failure}
          </pre>
        ) : null}
        {result ? (
          <div className="border-t border-line">
            <p
              role="status"
              className={`flex items-center gap-2 px-4 py-3 font-medium ${result.passed ? "text-good" : "text-bad"}`}
            >
              {result.passed ? <CircleCheck className="h-5 w-5" /> : <CircleX className="h-5 w-5" />}
              {result.passed ? "Your result matches" : result.problem}
            </p>
            {result.rows.length ? <Rows columns={result.columns} rows={result.rows} /> : null}
          </div>
        ) : null}
        <div className="flex flex-wrap items-center justify-end gap-2 border-t border-line p-3">
          <span className="mr-auto pl-1 text-xs text-muted">SQLite</span>
          <button
            type="button"
            className={`btn ${result?.passed ? "btn-secondary" : "btn-primary"}`}
            disabled={status !== null || busy || !tables}
            onClick={() => void runQuery()}
          >
            <Play />
            {status ? "Running…" : "Run query"}
          </button>
          {result?.passed ? (
            <button
              type="button"
              className="btn btn-primary"
              disabled={busy}
              onClick={() => onSubmit({ is_correct: true, code_text: code })}
            >
              {busy ? "Submitting…" : "Submit"}
            </button>
          ) : null}
        </div>
      </section>
      <button
        type="button"
        className="btn btn-quiet"
        disabled={busy}
        onClick={() => onSubmit({ is_correct: false, code_text: code, mistake_type: "unknown" })}
      >
        Stop here and see the answer
      </button>
    </div>
  );
}
