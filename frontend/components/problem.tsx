"use client";

import { ArrowLeft, Check, Lightbulb, Play, X } from "lucide-react";
import dynamic from "next/dynamic";
import Link from "next/link";
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";

import { SqlWorkspace } from "@/components/sql-workspace";
import { celebrate } from "@/components/motion";
import { Badge, Choices, DifficultyBadge, ErrorNote, Meter, PageState, Rich, Segmented } from "@/components/ui";
import { api } from "@/lib/api";
import { clock } from "@/lib/format";
import { readDraft, rememberLanguage, writeDraft, type Draft } from "@/lib/draft";
import {
  CodeRunner,
  formatCall,
  languagesFor,
  LANGUAGE_NAMES,
  runLabel,
  starterCode,
  type RunStatus,
  type TestResult,
} from "@/lib/runner";
import type { Attempt, AttemptDetail, CodeSpec, Problem, SubmitResult } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

const CodeEditor = dynamic(() => import("@/components/code-editor"), {
  ssr: false,
  loading: () => <div className="h-80 animate-pulse bg-sunken" />,
});

const MISTAKES = [
  ["unknown", "I'm not sure"],
  ["wrong_data_structure", "Picked the wrong approach"],
  ["logic_error", "Right idea, bug in the logic"],
  ["missed_edge_case", "Missed an edge case"],
  ["off_by_one", "Off by one"],
  ["incorrect_complexity", "Too slow"],
] as const;

type Outcome = { result: SubmitResult; review: AttemptDetail["review"] };

/** Counts only while the tab is visible, and carries on after a reload. */
function useWorkTimer(running: boolean, start: number) {
  const [seconds, setSeconds] = useState(start);
  useEffect(() => {
    if (!running) return;
    const timer = setInterval(() => {
      if (!document.hidden) setSeconds((value) => value + 1);
    }, 1000);
    return () => clearInterval(timer);
  }, [running]);
  return [seconds, setSeconds] as const;
}

function useAttempt(problem: Problem) {
  const [detail, setDetail] = useState<AttemptDetail | null>(null);
  const pending = useRef<Promise<AttemptDetail> | null>(null);

  /** Starting twice returns the same open attempt, so this is safe to repeat. */
  const ensure = useCallback((): Promise<AttemptDetail> => {
    pending.current ??= api<Attempt>("/attempts", {
      method: "POST",
      body: { problem_id: problem.id, client_attempt_id: crypto.randomUUID() },
    })
      .then((attempt) => api<AttemptDetail>(`/attempts/${attempt.id}`))
      .then((loaded) => {
        setDetail(loaded);
        return loaded;
      })
      .catch((cause) => {
        pending.current = null;
        throw cause;
      });
    return pending.current;
  }, [problem.id]);

  const refresh = useCallback(async (id: string) => {
    const loaded = await api<AttemptDetail>(`/attempts/${id}`);
    setDetail(loaded);
    return loaded;
  }, []);

  const clear = useCallback(() => {
    pending.current = null;
    setDetail(null);
  }, []);

  return { detail, ensure, refresh, clear };
}

function Hints({
  count,
  detail,
  onReveal,
}: {
  count: number;
  detail: AttemptDetail | null;
  onReveal: () => Promise<unknown>;
}) {
  const { busy, error, run } = useAction();
  const shown = (detail?.events ?? []).flatMap((event) =>
    event.hint_body_md ? [event.hint_body_md] : [],
  );
  if (!count) return null;
  return (
    <section className="space-y-3">
      <h2 className="text-lg">Hints</h2>
      <ol className="space-y-2">
        {shown.map((hint) => (
          <li key={hint} className="rounded-lg bg-warn-soft px-4 py-3 text-sm">
            <Rich text={hint} />
          </li>
        ))}
      </ol>
      {shown.length < count ? (
        <button
          type="button"
          className="btn btn-secondary"
          disabled={busy}
          onClick={() => run(async () => void (await onReveal()))}
        >
          <Lightbulb />
          Show hint {shown.length + 1} of {count}
        </button>
      ) : null}
      <p className="text-sm text-muted">A solve with hints counts for a little less.</p>
      <ErrorNote message={error} />
    </section>
  );
}

function TestResults({ spec, results }: { spec: CodeSpec; results: TestResult[] }) {
  const passed = results.filter((result) => result.passed).length;
  const [open, setOpen] = useState(() => {
    const failed = results.findIndex((result) => !result.passed);
    return failed < 0 ? 0 : failed;
  });
  const result = results[open];
  const [args, expected] = spec.tests[open];
  const rows: [string, string][] = [
    ["Input", formatCall(spec, args)],
    ["Expected", JSON.stringify(expected)],
    result.error ? ["Error", result.error] : ["Your output", result.actual ?? ""],
  ];
  if (result.output) rows.push(["Printed", result.output.trimEnd()]);
  return (
    <div className="border-t border-line p-4">
      <p role="status" className={`font-medium ${passed === results.length ? "text-good" : "text-bad"}`}>
        {passed === results.length
          ? `All ${results.length} tests pass`
          : `${passed} of ${results.length} tests pass`}
      </p>
      <div className="my-3 flex flex-wrap gap-1.5">
        {results.map((item, index) => (
          <button
            key={index}
            type="button"
            aria-pressed={index === open}
            onClick={() => setOpen(index)}
            className={`inline-flex items-center gap-1 rounded-md border px-2 py-1 text-xs font-medium ${
              index === open ? "border-ink" : "border-line"
            } ${item.passed ? "text-good" : "text-bad"}`}
          >
            {item.passed ? <Check className="h-3.5 w-3.5" /> : <X className="h-3.5 w-3.5" />}
            Test {index + 1}
            <span className="sr-only">{item.passed ? "passed" : "failed"}</span>
          </button>
        ))}
      </div>
      <dl className="space-y-2 text-sm">
        {rows.map(([label, value]) => (
          <div key={label}>
            <dt className="text-muted">{label}</dt>
            <dd className="mt-0.5 max-h-40 overflow-auto whitespace-pre-wrap break-words rounded-md bg-sunken px-3 py-2 font-mono text-[13px]">
              {value}
            </dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

function OutcomePanel({
  outcome,
  isQuiz,
  onRetry,
}: {
  outcome: Outcome;
  isQuiz: boolean;
  onRetry: () => void;
}) {
  const { result, review } = outcome;
  const next = result.assessment?.recommendation?.recommendation?.problem;
  const deltas = result.assessment?.mastery_deltas ?? [];
  const text = isQuiz ? review?.explanation : review?.solution_md;
  return (
    <section className="card p-5" aria-live="polite">
      <h2 className={`text-2xl ${result.is_correct ? "text-good" : "text-bad"}`}>
        {result.is_correct
          ? isQuiz
            ? "Correct"
            : "Solved"
          : isQuiz
            ? "Not quite"
            : "Saved as not solved yet"}
      </h2>
      {text ? (
        <div className="mt-3">
          {isQuiz ? null : <h3 className="mb-1">The approach</h3>}
          <Rich text={text} />
        </div>
      ) : null}
      {deltas.length ? (
        <div className="mt-5 space-y-3">
          <h3 className="">Skills</h3>
          {deltas.map((delta) => {
            const score = delta.new_score === null ? null : Number(delta.new_score);
            const before = delta.previous_score === null ? null : Number(delta.previous_score);
            const change = score !== null && before !== null ? Math.round((score - before) * 100) : 0;
            return (
              <div key={delta.skill_slug}>
                <div className="mb-1.5 flex justify-between text-sm">
                  <Link href={`/skills/${delta.skill_slug}`} className="hover:underline">
                    {delta.skill_name}
                  </Link>
                  <span className="font-mono text-muted">
                    {score === null
                      ? "One more result needed"
                      : `${Math.round(score * 100)}${change ? ` (${change > 0 ? "+" : ""}${change})` : ""}`}
                  </span>
                </div>
                <Meter score={score} label={delta.skill_name} />
              </div>
            );
          })}
        </div>
      ) : null}
      <div className="mt-5 flex flex-wrap gap-2">
        {next ? (
          <Link href={`/practice/${next.slug}`} className="btn btn-primary">
            Next: {next.title}
          </Link>
        ) : null}
        <button type="button" className="btn btn-secondary" onClick={onRetry}>
          Try again
        </button>
        {deltas[0] ? (
          <Link href={`/skills/${deltas[0].skill_slug}`} className="btn btn-quiet">
            Read the {deltas[0].skill_name} notes
          </Link>
        ) : null}
      </div>
    </section>
  );
}

function CodingWorkspace({
  spec,
  draft,
  busy,
  onDraft,
  onRun,
  onSubmit,
}: {
  spec: CodeSpec;
  draft: Draft;
  busy: boolean;
  onDraft: (draft: Draft) => void;
  onRun: () => void;
  onSubmit: (input: { is_correct: boolean; code_text?: string; mistake_type?: string }) => void;
}) {
  const languages = languagesFor(spec);
  const language = languages.includes(draft.language) ? draft.language : "python";
  const code = draft.code[language] ?? starterCode(spec, language);
  const runner = useRef<CodeRunner | null>(null);
  const [status, setStatus] = useState<RunStatus | null>(null);
  const [results, setResults] = useState<TestResult[] | null>(null);
  const editor = useRef<HTMLElement>(null);
  const [failure, setFailure] = useState<string | null>(null);
  const [mistake, setMistake] = useState<string>("unknown");
  useEffect(() => () => runner.current?.dispose(), []);

  const allPass = Boolean(results?.length && results.every((result) => result.passed));

  function change(next: Draft) {
    setResults(null);
    setFailure(null);
    onDraft(next);
  }

  async function runTests() {
    setResults(null);
    setFailure(null);
    setStatus("running");
    onRun();
    runner.current ??= new CodeRunner();
    try {
      const next = await runner.current.run(language, code, spec, setStatus);
      setResults(next);
      if (next.length && next.every((result) => result.passed)) celebrate(editor.current);
    } catch (cause) {
      setFailure(cause instanceof Error ? cause.message : String(cause));
    } finally {
      setStatus(null);
    }
  }

  return (
    <div className="space-y-4">
      <section
        ref={editor}
        className="card overflow-hidden lg:[--editor-min:max(22rem,calc(100dvh-16.5rem))]"
        aria-label="Solution"
      >
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-line p-2">
          <Segmented
            label="Language"
            value={language}
            options={languages.map((value) => ({ value, label: LANGUAGE_NAMES[value] }))}
            onChange={(value) => {
              if (status !== null) return;
              rememberLanguage(value);
              change({ ...draft, language: value });
            }}
          />
          <button
            type="button"
            className="btn btn-quiet"
            disabled={status !== null}
            onClick={() => {
              if (window.confirm("Replace your code with the starting code?")) {
                change({ ...draft, code: { ...draft.code, [language]: undefined } });
              }
            }}
          >
            Reset
          </button>
        </div>
        <CodeEditor
          key={language}
          language={language}
          value={code}
          onChange={(value) => change({ ...draft, code: { ...draft.code, [language]: value } })}
        />
        {failure ? (
          <pre role="alert" className="whitespace-pre-wrap border-t border-line bg-bad-soft p-4 font-mono text-[13px] text-bad">
            {failure}
          </pre>
        ) : null}
        {results ? <TestResults spec={spec} results={results} /> : null}
        <div className="flex flex-wrap items-center justify-end gap-2 border-t border-line p-3">
          <button
            type="button"
            className={`btn ${allPass ? "btn-secondary" : "btn-primary"}`}
            disabled={status !== null || busy}
            onClick={runTests}
          >
            <Play />
            {runLabel(status, language)}
          </button>
          {allPass ? (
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

      <details className="card p-4 text-sm">
        <summary className="cursor-pointer font-medium">Stuck, or solved it elsewhere?</summary>
        <div className="mt-4 space-y-5">
          <div>
            <label className="block">
              <span className="mb-1.5 block">What got in the way?</span>
              <select
                className="input"
                value={mistake}
                onChange={(event) => setMistake(event.target.value)}
              >
                {MISTAKES.map(([value, label]) => (
                  <option key={value} value={value}>
                    {label}
                  </option>
                ))}
              </select>
            </label>
            <button
              type="button"
              className="btn btn-secondary mt-2"
              disabled={busy}
              onClick={() => onSubmit({ is_correct: false, code_text: code, mistake_type: mistake })}
            >
              Stop here and see the approach
            </button>
          </div>
          <div className="border-t border-line pt-4">
            <p className="mb-2 text-muted">
              Only count it if you solved it yourself. Your score is only useful if it is true.
            </p>
            <button
              type="button"
              className="btn btn-secondary"
              disabled={busy}
              onClick={() => onSubmit({ is_correct: true })}
            >
              I solved this elsewhere
            </button>
          </div>
        </div>
      </details>
    </div>
  );
}

function Workspace({ problem, onSolved }: { problem: Problem; onSolved: () => void }) {
  const isQuiz = problem.activity_kind === "quiz";
  const { detail, ensure, refresh, clear } = useAttempt(problem);
  const { busy, error, run } = useAction();
  const [draft, setDraft] = useState<Draft>(() => readDraft(problem.slug));
  const [selected, setSelected] = useState<string | null>(null);
  const [outcome, setOutcome] = useState<Outcome | null>(null);
  const [seconds, setSeconds] = useWorkTimer(!outcome, draft.seconds);
  const inProgress = Boolean(problem.learner_state?.in_progress);

  // Bring back hints that were already shown in an unfinished attempt.
  useEffect(() => {
    if (inProgress) ensure().catch(() => undefined);
  }, [inProgress, ensure]);

  useEffect(() => {
    if (!outcome) writeDraft(problem.slug, { ...draft, seconds });
  }, [problem.slug, draft, seconds, outcome]);

  function submit(input: Record<string, unknown>) {
    void run(async () => {
      const { attempt } = await ensure();
      const result = await api<SubmitResult>(`/attempts/${attempt.id}/submit`, {
        method: "POST",
        body: { ...input, time_spent_seconds: seconds },
      });
      const { review } = await refresh(attempt.id);
      setOutcome({ result, review });
      writeDraft(problem.slug, { ...draft, seconds: 0 });
      onSolved();
    });
  }

  function retry() {
    setOutcome(null);
    setSelected(null);
    setSeconds(0);
    clear();
  }

  async function revealHint() {
    const current = await ensure();
    const seen = new Set(current.events.map((event) => event.payload.hint_id));
    const latest = detail ?? current;
    latest.events.forEach((event) => seen.add(event.payload.hint_id));
    const hint = latest.available_hints.find((item) => !seen.has(item.id));
    if (hint) {
      await api(`/attempts/${current.attempt.id}/events`, {
        method: "POST",
        body: { event_type: "hint_revealed", payload: { hint_id: hint.id } },
      });
    }
    await refresh(current.attempt.id);
  }

  const tests = problem.code_spec && "fn" in problem.code_spec ? problem.code_spec : null;
  let work: ReactNode;
  if (isQuiz) {
    work = (
      <div className="space-y-4">
        <Choices
          name={problem.slug}
          options={problem.options ?? []}
          selected={outcome?.review?.selected_option ?? selected}
          correct={outcome?.review?.correct_option}
          disabled={busy || Boolean(outcome)}
          onSelect={setSelected}
        />
        {outcome ? null : (
          <button
            type="button"
            className="btn btn-primary"
            disabled={!selected || busy}
            onClick={() => submit({ selected_option: selected })}
          >
            {busy ? "Checking…" : "Check answer"}
          </button>
        )}
      </div>
    );
  } else if (!outcome && problem.code_spec && "language" in problem.code_spec) {
    work = (
      <SqlWorkspace
        spec={problem.code_spec}
        draft={draft}
        busy={busy}
        onDraft={setDraft}
        onRun={() => void ensure().catch(() => undefined)}
        onSubmit={submit}
      />
    );
  } else if (!outcome && tests) {
    work = (
      <CodingWorkspace
        spec={tests}
        draft={draft}
        busy={busy}
        onDraft={setDraft}
        onRun={() => void ensure().catch(() => undefined)}
        onSubmit={submit}
      />
    );
  }

  const hints = outcome ? null : (
    <Hints count={problem.hint_count} detail={detail} onReveal={revealHint} />
  );
  const result = outcome ? (
    <OutcomePanel outcome={outcome} isQuiz={isQuiz} onRetry={retry} />
  ) : null;

  return (
    <div className={isQuiz ? "max-w-2xl space-y-6" : "grid gap-8 lg:grid-cols-[1fr_1.35fr]"}>
      <div className="space-y-6">
        <header>
          <Link
            href={isQuiz ? "/practice?kind=quiz" : "/practice"}
            className="inline-flex items-center gap-1.5 text-sm text-muted hover:text-ink"
          >
            <ArrowLeft className="h-4 w-4" aria-hidden="true" />
            {problem.topic.name}
          </Link>
          <h1 className="mt-1 text-2xl sm:text-3xl">{problem.title}</h1>
          <div className="mt-3 flex flex-wrap items-center gap-2 text-sm text-muted">
            <DifficultyBadge value={problem.difficulty} />
            {problem.skills.map((skill) => (
              <Link key={skill.slug} href={`/skills/${skill.slug}`} className="hover:underline">
                <Badge>{skill.name}</Badge>
              </Link>
            ))}
            <span className="font-mono tabular-nums" aria-label="Time spent">
              {clock(seconds)}
            </span>
          </div>
        </header>
        <Rich text={problem.prompt_md} className="leading-relaxed" />
        {tests ? (
          <section>
            <h2 className="mb-2 text-lg">Examples</h2>
            <div className="space-y-2">
              {tests.tests.slice(0, 2).map(([args, expected], index) => (
                <pre
                  key={index}
                  className="whitespace-pre-wrap break-words rounded-lg bg-sunken px-3 py-2 font-mono text-[13px]"
                >
                  {formatCall(tests, args)}
                  {"\n→ "}
                  {JSON.stringify(expected)}
                </pre>
              ))}
            </div>
          </section>
        ) : null}
        {isQuiz ? null : hints}
      </div>
      <div className="min-w-0 space-y-4">
        <ErrorNote message={error} />
        {isQuiz ? work : null}
        {result}
        {isQuiz ? hints : work}
      </div>
    </div>
  );
}

export function ProblemView({ slug }: { slug: string }) {
  const { data, error, reload } = useData<Problem>(`/problems/${slug}`);
  if (!data) return <PageState error={error} onRetry={reload} />;
  return <Workspace problem={data} onSolved={() => void reload()} />;
}
