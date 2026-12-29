"use client";

import { Check, CircleCheck, Play, X } from "lucide-react";
import dynamic from "next/dynamic";
import { useEffect, useRef, useState } from "react";

import { Rows } from "@/components/sql-workspace";
import { DifficultyBadge, Rich, Segmented } from "@/components/ui";
import { readDraft, rememberLanguage, writeDraft } from "@/lib/draft";
import {
  CodeRunner,
  formatCall,
  languagesFor,
  LANGUAGE_NAMES,
  runLabel,
  starterCode,
  type Language,
  type RunStatus,
  type SqlResult,
  type Table,
  type TestResult,
} from "@/lib/runner";
import type { AssessmentQuestion, CodeSpec, SqlSpec } from "@/lib/types";

const CodeEditor = dynamic(() => import("@/components/code-editor"), {
  ssr: false,
  loading: () => <div className="h-80 animate-pulse bg-sunken" />,
});

export type CodeAnswer = { code: string; language: Language | "sql"; passed: number };

/** Tests after the first two stay hidden, as they do in a real online test. */
const SHOWN = 2;

function Outcome({ spec, results }: { spec: CodeSpec; results: TestResult[] }) {
  const failed = results.findIndex((result) => !result.passed);
  const result = failed < 0 ? null : results[failed];
  return (
    <div className="border-t border-line p-4" role="status">
      <ul className="flex flex-wrap gap-1.5">
        {results.map((item, index) => (
          <li
            key={index}
            className={`inline-flex items-center gap-1 rounded-md border border-line px-2 py-1 text-xs font-medium ${
              item.passed ? "text-good" : "text-bad"
            }`}
          >
            {item.passed ? <Check className="h-3.5 w-3.5" /> : <X className="h-3.5 w-3.5" />}
            {index < SHOWN ? `Example ${index + 1}` : "Hidden"}
            <span className="sr-only">{item.passed ? "passed" : "failed"}</span>
          </li>
        ))}
      </ul>
      {result ? (
        <pre className="mt-3 max-h-48 overflow-auto whitespace-pre-wrap break-words rounded-md bg-sunken p-3 font-mono text-[13px]">
          {failed < SHOWN
            ? `${formatCall(spec, spec.tests[failed][0])}\nExpected ${JSON.stringify(spec.tests[failed][1])}\n`
            : "A hidden test fails.\n"}
          {result.error ?? (failed < SHOWN ? `Got ${result.actual}` : "Think about empty input, repeats and large values.")}
        </pre>
      ) : null}
    </div>
  );
}

function TableView({ tables }: { tables: Table[] | null }) {
  const [open, setOpen] = useState(0);
  if (!tables) return <p className="text-sm text-muted">Loading the tables…</p>;
  return (
    <div className="card overflow-hidden">
      <div className="flex gap-1 overflow-x-auto border-b border-line p-2">
        {tables.map((item, index) => (
          <button
            key={item.name}
            type="button"
            aria-pressed={index === open}
            onClick={() => setOpen(index)}
            className={`min-h-8 rounded-md px-3 font-mono text-[13px] font-medium ${
              index === open ? "bg-sunken" : "text-muted hover:text-ink"
            }`}
          >
            {item.name}
          </button>
        ))}
      </div>
      <Rows columns={tables[open].columns} rows={tables[open].rows} />
    </div>
  );
}

/** One coding problem inside a timed test. Every run is marked, and the best one counts. */
export function TestCode({
  question,
  draftKey,
  best,
  onSave,
}: {
  question: AssessmentQuestion;
  draftKey: string;
  best: number | null;
  onSave: (answer: CodeAnswer) => void;
}) {
  const spec = question.code_spec as CodeSpec | SqlSpec;
  const sql = "language" in spec ? spec : null;
  const [draft, setDraft] = useState(() => {
    const stored = readDraft(draftKey);
    if (Object.keys(stored.code).length || !question.code || !question.language) return stored;
    // Another browser: carry on from the saved run.
    const language = question.language === "sql" ? stored.language : question.language;
    return { ...stored, language, code: { [question.language]: question.code } };
  });
  const languages = sql ? [] : languagesFor(spec as CodeSpec);
  const picked = languages.includes(draft.language) ? draft.language : "python";
  const [firstLanguage] = useState(picked);
  const language = sql ? "sql" : picked;
  const code = draft.code[language] ?? (sql ? "SELECT\n" : starterCode(spec as CodeSpec, picked));
  const runner = useRef<CodeRunner | null>(null);
  const [status, setStatus] = useState<RunStatus | null>(null);
  const [tables, setTables] = useState<Table[] | null>(null);
  const [results, setResults] = useState<TestResult[] | null>(null);
  const [rows, setRows] = useState<SqlResult | null>(null);
  const [failure, setFailure] = useState<string | null>(null);

  useEffect(() => {
    const current = new CodeRunner();
    runner.current = current;
    const ready = sql ? current.tables(sql).then(setTables) : null;
    if (!sql) current.warm(firstLanguage);
    ready?.catch((cause: Error) => {
      if (sql && runner.current === current) setFailure(cause.message);
    });
    return () => {
      runner.current = null;
      current.dispose();
    };
  }, [sql, firstLanguage]);

  useEffect(() => writeDraft(draftKey, draft), [draftKey, draft]);

  async function runCode() {
    setResults(null);
    setRows(null);
    setFailure(null);
    setStatus("running");
    try {
      runner.current ??= new CodeRunner();
      let passed: number;
      if (sql) {
        const next = await runner.current.query(code, sql, setStatus);
        setRows(next);
        passed = Number(next.passed);
      } else {
        const next = await runner.current.run(picked, code, spec as CodeSpec, setStatus);
        setResults(next);
        passed = next.filter((item) => item.passed).length;
      }
      if (best === null || passed >= best) onSave({ code, language, passed });
    } catch (cause) {
      setFailure(cause instanceof Error ? cause.message : String(cause));
    } finally {
      setStatus(null);
    }
  }

  return (
    <div className="grid items-start gap-6 lg:grid-cols-[1fr_1.35fr]">
      <div className="space-y-4">
        <DifficultyBadge value={question.difficulty} />
        <Rich text={question.prompt_md} className="leading-relaxed" />
        {sql ? (
          <TableView tables={tables} />
        ) : (
          (spec as CodeSpec).tests.slice(0, SHOWN).map(([args, expected], index) => (
            <pre key={index} className="whitespace-pre-wrap break-words rounded-lg bg-sunken px-3 py-2 font-mono text-[13px]">
              {`${formatCall(spec as CodeSpec, args)}\n→ ${JSON.stringify(expected)}`}
            </pre>
          ))
        )}
      </div>
      <section className="card min-w-0 overflow-hidden" aria-label="Your code">
        {sql ? null : (
          <div className="border-b border-line p-2">
            <Segmented
              label="Language"
              value={picked}
              options={languages.map((value) => ({ value, label: LANGUAGE_NAMES[value] }))}
              onChange={(value) => {
                if (status !== null) return;
                rememberLanguage(value);
                runner.current?.warm(value);
                setDraft({ ...draft, language: value });
              }}
            />
          </div>
        )}
        <CodeEditor
          key={language}
          language={language}
          value={code}
          onChange={(value) => setDraft((now) => ({ ...now, code: { ...now.code, [language]: value } }))}
        />
        {failure ? (
          <pre role="alert" className="whitespace-pre-wrap border-t border-line bg-bad-soft p-4 font-mono text-[13px] text-bad">
            {failure}
          </pre>
        ) : null}
        {results ? <Outcome spec={spec as CodeSpec} results={results} /> : null}
        {rows ? (
          <div className="border-t border-line">
            <p role="status" className={`px-4 py-3 font-medium ${rows.passed ? "text-good" : "text-bad"}`}>
              {rows.passed ? "Your result matches" : rows.problem}
            </p>
            {rows.rows.length ? <Rows columns={rows.columns} rows={rows.rows} /> : null}
          </div>
        ) : null}
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-line p-3">
          <p className="flex items-center gap-1.5 pl-1 text-sm text-muted">
            {best === null ? (
              "Run it to save it. Your best run counts."
            ) : (
              <>
                <CircleCheck className="h-4 w-4 text-good" aria-hidden="true" />
                Saved: {sql ? (best ? "correct" : "not matching yet") : `${best} of ${question.total} tests`}
              </>
            )}
          </p>
          <button type="button" className="btn btn-primary" disabled={status !== null || (sql !== null && !tables)} onClick={() => void runCode()}>
            <Play />
            {status ? runLabel(status, language) : "Run and save"}
          </button>
        </div>
      </section>
    </div>
  );
}
