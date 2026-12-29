"use client";

import { ArrowRight, CircleCheck, CircleDashed, CircleX, Code, Timer } from "lucide-react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useRef, useState } from "react";

import { areaName, Roundel } from "@/components/brand";
import { celebrate } from "@/components/motion";
import { Ring } from "@/components/progress";
import { TestCode, type CodeAnswer } from "@/components/test-code";
import { Badge, Choices, ErrorNote, PageHeader, PageState, Rich, Section } from "@/components/ui";
import { api } from "@/lib/api";
import { clearDrafts } from "@/lib/draft";
import { clock, plural, QUIZ_AREAS, shortDate } from "@/lib/format";
import type {
  AreaKey,
  Assessment,
  AssessmentQuestion,
  AssessmentState,
  Mock,
  MockList,
  MockResult,
  Verdict,
} from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

type Start = { focus?: AreaKey; skill?: string; mock?: string };

const CHECKS: { focus: AreaKey | null; title: string; text: string }[] = [
  { focus: null, title: "Everything", text: "20 questions across DSA, core CS and aptitude" },
  { focus: "dsa", title: "DSA", text: "10 questions on patterns and complexity" },
  { focus: "core_cs", title: "Core CS", text: "10 on databases, OS, networks and OOP" },
  { focus: "aptitude", title: "Aptitude", text: "6 on numbers, reasoning and verbal" },
];

const VERDICTS: Record<Verdict, { title: string; short: string; tone: "good" | "warn" | "bad"; text: string }> = {
  likely: {
    title: "You'd likely clear this round",
    short: "Likely clear",
    tone: "good",
    text: "Every section is at or above our practice bar.",
  },
  close: {
    title: "Close, but not safe yet",
    short: "Close",
    tone: "warn",
    text: "One section is just under our practice bar, and most companies need you to pass them all.",
  },
  not_yet: {
    title: "Not there yet",
    short: "Not yet",
    tone: "bad",
    text: "The section furthest below the bar is the one to work on first.",
  },
};
const VERDICT_ICON = { good: CircleCheck, warn: CircleDashed, bad: CircleX };
const TEXT = { good: "text-good", warn: "text-warn", bad: "text-bad" };

const sectionName = (part: { kind: string; dimension: AreaKey }) =>
  part.kind === "coding" ? (part.dimension === "core_cs" ? "SQL query" : "Coding") : areaName(part.dimension);

const describe = (mock: Mock) =>
  mock.sections.map((part) => `${part.count} ${sectionName(part)}`).join(", ");

function Shape({ mock }: { mock: Mock }) {
  return (
    <span className="sweep flex h-3 gap-0.5 overflow-hidden rounded-full" aria-hidden="true">
      {mock.sections.map((part) => (
        <span
          key={part.kind + part.dimension}
          data-area={part.dimension}
          className={part.kind === "coding" ? "bg-ink" : "bg-tone"}
          // A coding problem takes about as long as ten questions.
          style={{ flexGrow: part.kind === "coding" ? part.count * 10 : part.count }}
        />
      ))}
    </span>
  );
}

type Best = { share: number; verdict: Verdict | null };
type TestProps = { mock: Mock; best?: Best; busy: boolean; onStart: () => void };

function BestLine({ best }: { best: Best }) {
  return (
    <span className="flex items-center gap-2 text-sm text-muted">
      Best {best.share}%
      {best.verdict ? <Badge tone={VERDICTS[best.verdict].tone}>{VERDICTS[best.verdict].short}</Badge> : null}
    </span>
  );
}

/** A timed test as a train ticket: what is in it above the tear line, how long below. */
function MockCard({ mock, best, busy, onStart }: TestProps) {
  return (
    <li className="ticket lift flex flex-col">
      <div className="flex-1 p-5 pb-4">
        <h3 className="text-2xl">{mock.name}</h3>
        <p className="mb-5 mt-1 text-sm text-muted">{mock.summary}</p>
        <Shape mock={mock} />
        <p className="mt-2 text-sm text-muted">{describe(mock)}</p>
      </div>
      <div className="ticket-stub flex items-center gap-4 p-5 pt-4">
        <span className="font-display text-4xl font-black leading-none tabular-nums">
          {mock.minutes}
          <span className="ml-1 text-sm font-bold text-muted">min</span>
        </span>
        <span className="flex-1">{best ? <BestLine best={best} /> : null}</span>
        <button type="button" className="btn btn-primary" disabled={busy} onClick={onStart}>
          Start<span className="sr-only"> {mock.name}</span>
        </button>
      </div>
    </li>
  );
}

function CompanyRow({ mock, best, busy, onStart, picked }: TestProps & { picked: boolean }) {
  return (
    <li>
      <button
        type="button"
        disabled={busy}
        onClick={onStart}
        className={`lift group flex h-full w-full flex-col rounded-2xl border px-5 py-4 text-left ${
          picked ? "border-ink bg-surface ring-1 ring-ink" : "border-line bg-surface"
        }`}
      >
        <span className="mb-3 flex w-full items-center gap-3">
          <span className="flex-1 font-medium">{mock.name}</span>
          {best ? <BestLine best={best} /> : null}
          <span className="text-sm text-muted">{mock.minutes} min</span>
          <ArrowRight className="h-4 w-4 text-muted transition-transform group-hover:translate-x-1" aria-hidden="true" />
        </span>
        <span className="mt-auto block w-full">
          <Shape mock={mock} />
          <span className="mt-1.5 block text-sm text-muted">{describe(mock)}</span>
        </span>
      </button>
    </li>
  );
}

const share = (item: MockResult) => Math.round((item.correct / Math.max(1, item.asked)) * 100);

function History({ items }: { items: MockResult[] }) {
  if (!items.length) return null;
  return (
    <Section title="Your results" note="Skipped questions count as zero here, as they would in the real test.">
      <div className="card overflow-x-auto" tabIndex={0} role="region" aria-label="Your results">
        <table className="w-full min-w-[38rem] text-sm">
          <thead className="text-left text-muted">
            <tr className="border-b border-line">
              <th className="px-4 py-2.5 font-medium">Test</th>
              <th className="px-4 py-2.5 font-medium">Date</th>
              {QUIZ_AREAS.map((key) => (
                <th key={key} className="px-4 py-2.5 font-medium">
                  {areaName(key)}
                </th>
              ))}
              <th className="px-4 py-2.5 font-medium">Verdict</th>
              <th className="px-4 py-2.5 text-right font-medium">Marks</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.id} className="border-b border-line last:border-0">
                <td className="px-4 py-3 font-medium">{item.title}</td>
                <td className="whitespace-nowrap px-4 py-3 text-muted">{shortDate(item.completed_at)}</td>
                {QUIZ_AREAS.map((key) => (
                  <td key={key} className="px-4 py-3 font-mono tabular-nums">
                    {item.areas[key] ? item.areas[key].join("/") : <span className="text-muted">–</span>}
                  </td>
                ))}
                <td className="px-4 py-3">
                  {item.verdict ? (
                    <Badge tone={VERDICTS[item.verdict].tone}>{VERDICTS[item.verdict].short}</Badge>
                  ) : null}
                </td>
                <td className="px-4 py-3 text-right">
                  <span className="font-display text-lg font-extrabold tabular-nums">{share(item)}%</span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Section>
  );
}

function Intro({ latest, onStart }: { latest: Assessment | null; onStart: (assessment: Assessment) => void }) {
  const params = useSearchParams();
  const skill = params.get("skill");
  const focus = params.get("focus") as AreaKey | null;
  const { data } = useData<MockList>("/me/mocks");
  const { busy, error, run } = useAction();

  function start(body: Start) {
    void run(async () => onStart(await api<Assessment>("/me/assessment", { method: "POST", body })));
  }

  const wanted = params.get("test");
  const best = new Map<string, Best>();
  for (const item of data?.history ?? []) {
    if (share(item) >= (best.get(item.kind)?.share ?? 0)) {
      best.set(item.kind, { share: share(item), verdict: item.verdict });
    }
  }
  const props = (mock: Mock) => ({
    mock,
    best: best.get(mock.key),
    busy,
    onStart: () => start({ mock: mock.key }),
  });
  const general = data?.mocks.filter((mock) => !mock.company) ?? [];
  const companies = (data?.mocks.filter((mock) => mock.company) ?? []).sort(
    (a, b) => Number(b.key === wanted) - Number(a.key === wanted),
  );

  return (
    <div className="space-y-10">
      <PageHeader
        title="Mock tests"
        action={
          latest?.completed_at ? (
            <Link href="/mocks?view=latest" className="btn btn-secondary">
              Last result
            </Link>
          ) : null
        }
      >
        Sit a test the way companies run them, or take an untimed check to fill in your map.
      </PageHeader>
      <ErrorNote message={error} />

      {skill ? (
        <section className="card flex flex-wrap items-center justify-between gap-4 p-5">
          <div>
            <h2 className="text-lg">Quick test on one topic</h2>
            <p className="text-sm text-muted">Up to 6 questions, no time limit. Two are enough for a score.</p>
          </div>
          <button type="button" className="btn btn-primary" disabled={busy} onClick={() => start({ skill })}>
            {busy ? "Choosing questions…" : "Start"}
          </button>
        </section>
      ) : null}

      {wanted && companies[0]?.key === wanted ? (
        <section className="card flex flex-wrap items-center justify-between gap-4 p-5">
          <div>
            <h2 className="text-lg">{companies[0].name}</h2>
            <p className="text-sm text-muted">
              {companies[0].minutes} minutes: {describe(companies[0])}. The clock starts when you do.
            </p>
          </div>
          <button type="button" className="btn btn-primary" disabled={busy} onClick={() => start({ mock: wanted })}>
            {busy ? "Choosing questions…" : "Start"}
          </button>
        </section>
      ) : null}

      <Section title="Timed" note="The clock keeps running if you leave the page. Dark parts of a bar are coding.">
        <ul className="stagger grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {data
            ? general.map((mock) => <MockCard key={mock.key} {...props(mock)} />)
            : [0, 1, 2].map((item) => <li key={item} className="shimmer h-64 rounded-2xl" />)}
        </ul>
      </Section>

      <Section
        title="Company style"
        note="Built from how each company usually tests. The questions are ours, not leaked papers."
      >
        {data ? null : <div className="shimmer h-[80rem] rounded-2xl md:h-[54rem]" />}
        <ul className="grid gap-3 md:grid-cols-2">
          {companies.map((mock) => (
            <CompanyRow key={mock.key} {...props(mock)} picked={mock.key === wanted} />
          ))}
        </ul>
      </Section>

      <Section
        title="No clock"
        note="Two questions on each skill we know least about. Skip what you don't know: only answers count."
      >
        <ul className="card divide-y divide-line overflow-hidden">
          {CHECKS.map((check) => (
            <li key={check.title}>
              <button
                type="button"
                disabled={busy}
                onClick={() => start(check.focus ? { focus: check.focus } : {})}
                className={`row-link group flex w-full items-center gap-4 px-5 py-3.5 text-left ${
                  focus && focus === check.focus ? "bg-sunken" : ""
                }`}
              >
                <Roundel area={check.focus ?? "all"} />
                <span className="flex-1">
                  <span className="block font-medium">{check.title}</span>
                  <span className="text-sm text-muted">{check.text}</span>
                </span>
                <ArrowRight
                  className="h-4 w-4 text-muted transition-transform group-hover:translate-x-1"
                  aria-hidden="true"
                />
              </button>
            </li>
          ))}
        </ul>
      </Section>

      <History items={data?.history ?? []} />
    </div>
  );
}

function Countdown({ endsAt, onEnd }: { endsAt: string; onEnd: () => void }) {
  const [left, setLeft] = useState(() => Math.max(0, Math.round((Date.parse(endsAt) - Date.now()) / 1000)));
  const ended = useRef(false);
  const finish = useRef(onEnd);
  finish.current = onEnd;
  useEffect(() => {
    const tick = () => {
      const seconds = Math.max(0, Math.round((Date.parse(endsAt) - Date.now()) / 1000));
      setLeft(seconds);
      if (!seconds && !ended.current) {
        ended.current = true;
        finish.current();
      }
    };
    tick();
    const timer = setInterval(tick, 1000);
    return () => clearInterval(timer);
  }, [endsAt]);
  return (
    <span
      role="timer"
      aria-label={`${plural(Math.ceil(left / 60), "minute")} left`}
      className={`flex items-center gap-2 rounded-lg px-3 py-1.5 font-mono text-lg font-medium tabular-nums ${
        left <= 60 ? "bg-bad-soft text-bad" : "bg-sunken"
      }`}
    >
      <Timer className="h-4 w-4" aria-hidden="true" />
      {clock(left)}
    </span>
  );
}

const answeredIn = (item: AssessmentQuestion) => item.selected !== null || item.code !== null;
const isRight = (item: AssessmentQuestion) =>
  item.kind === "coding" ? item.code !== null && item.passed === item.total : item.selected !== null && item.selected === item.correct;
const markOf = (item: AssessmentQuestion) =>
  item.kind === "coding" ? item.passed / Math.max(1, item.total) : Number(isRight(item));

function Runner({
  assessment,
  onFinish,
  onDiscard,
}: {
  assessment: Assessment;
  onFinish: (result: Assessment) => void;
  onDiscard: () => void;
}) {
  const { questions } = assessment;
  // A chosen option, or the tests passed by the best run of a coding problem.
  const [answers, setAnswers] = useState<Record<string, string | number>>(() =>
    Object.fromEntries(
      questions.filter(answeredIn).map((item) => [item.slug, item.selected ?? item.passed]),
    ),
  );
  const [index, setIndex] = useState(() => {
    const open = questions.findIndex((item) => !answeredIn(item));
    return open < 0 ? questions.length - 1 : open;
  });
  const { busy, error, run } = useAction();
  const shownAt = useRef(Date.now());
  const heading = useRef<HTMLHeadingElement>(null);
  const moved = useRef(false);

  useEffect(() => {
    shownAt.current = Date.now();
    if (moved.current) heading.current?.focus();
    moved.current = true;
  }, [index]);

  const question = questions[index];
  const coding = question.kind === "coding";
  const last = index === questions.length - 1;
  const answered = Object.keys(answers).length;
  const skipped = questions.length - answered;

  function finish() {
    void run(async () => {
      const result = await api<Assessment>("/me/assessment/finish", { method: "POST" });
      clearDrafts("test:");
      onFinish(result);
    });
  }

  function leave() {
    void run(async () => {
      await api("/me/assessment", { method: "DELETE" });
      clearDrafts("test:");
      onDiscard();
    });
  }

  function save(value: string | number, body: { option: string } | CodeAnswer) {
    const previous = answers[question.slug];
    setAnswers((current) => ({ ...current, [question.slug]: value }));
    const seconds = Math.min(7200, Math.round((Date.now() - shownAt.current) / 1000));
    void run(async () => {
      await api("/me/assessment/answer", {
        method: "PUT",
        body: { slug: question.slug, ...body, seconds },
      });
    }).then((saved) => {
      if (saved) return;
      setAnswers((current) => {
        const next = { ...current };
        if (previous !== undefined) next[question.slug] = previous;
        else delete next[question.slug];
        return next;
      });
    });
  }

  return (
    <div className={coding ? "" : "mx-auto max-w-2xl"}>
      <div className="mb-5 flex items-center justify-between gap-4">
        <h1 className="text-xl">{assessment.title}</h1>
        {assessment.ends_at ? (
          <Countdown endsAt={assessment.ends_at} onEnd={() => (answered ? finish() : leave())} />
        ) : null}
      </div>
      <div className="mb-6">
        <div className="mb-2 flex justify-between text-sm text-muted">
          <span className="flex items-center gap-2">
            <Roundel area={question.dimension} size="sm" />
            {question.skill_name}
          </span>
          <span className="tabular-nums">
            {index + 1} of {questions.length}
          </span>
        </div>
        <div className="flex gap-[3px]">
          {questions.map((item, position) => (
            <button
              key={item.slug}
              type="button"
              onClick={() => setIndex(position)}
              aria-label={`Question ${position + 1}, ${answers[item.slug] !== undefined ? "answered" : "not answered"}`}
              aria-current={position === index ? "step" : undefined}
              data-area={item.dimension}
              className="group min-w-0 py-2"
              style={{ flex: item.kind === "coding" ? 4 : 1 }}
            >
              <span
                className={`block h-1.5 rounded-full ${
                  position === index
                    ? "bg-tone"
                    : answers[item.slug] !== undefined
                      ? "bg-ink"
                      : "bg-line group-hover:bg-muted"
                }`}
              />
            </button>
          ))}
        </div>
      </div>
      <div key={question.slug} className="page-in">
        {coding ? (
          <>
            <h2 ref={heading} tabIndex={-1} className="mb-4 flex items-center gap-2 text-2xl outline-none">
              <Code className="h-5 w-5 text-muted" aria-hidden="true" />
              {question.title}
            </h2>
            <TestCode
              question={question}
              draftKey={`test:${assessment.id}:${question.slug}`}
              best={(answers[question.slug] as number | undefined) ?? null}
              onSave={(answer) => save(answer.passed, answer)}
            />
          </>
        ) : (
          <>
            <h2 ref={heading} tabIndex={-1} className="mb-5 font-sans text-xl font-medium tracking-normal outline-none">
              <Rich text={question.prompt_md} />
            </h2>
            <Choices
              name={question.slug}
              options={question.options}
              selected={(answers[question.slug] as string | undefined) ?? null}
              onSelect={(option) => save(option, { option })}
            />
          </>
        )}
      </div>
      <div className="mt-6 flex items-center justify-between gap-3">
        <button
          type="button"
          className="btn btn-secondary"
          disabled={index === 0}
          onClick={() => setIndex(index - 1)}
        >
          Back
        </button>
        {last ? (
          <button
            type="button"
            className="btn btn-primary"
            disabled={busy || answered === 0}
            onClick={finish}
          >
            {busy ? "Saving…" : skipped ? `Finish with ${skipped} skipped` : "Finish"}
          </button>
        ) : (
          <button type="button" className="btn btn-primary" onClick={() => setIndex(index + 1)}>
            {answers[question.slug] !== undefined ? "Next" : "Skip"}
          </button>
        )}
      </div>
      <div className="mt-4">
        <ErrorNote message={error} />
      </div>
      <button
        type="button"
        className="btn btn-quiet mt-8 text-sm"
        onClick={() => {
          if (window.confirm("Discard this test? Your answers will not be counted.")) leave();
        }}
      >
        Discard this test
      </button>
    </div>
  );
}

/** Marks in each section against the line needed to pass it. */
function Bars({ assessment, verdict }: { assessment: Assessment; verdict: Verdict }) {
  const { tone, text } = VERDICTS[verdict];
  const Icon = VERDICT_ICON[tone];
  return (
    <section className="card mb-5 p-5 sm:p-7" aria-label="Section results">
      <p className={`flex items-start gap-2 font-medium ${TEXT[tone]}`}>
        <Icon className="mt-0.5 h-5 w-5 shrink-0" aria-hidden="true" />
        {text}
      </p>
      <ul className="mt-5 space-y-4">
        {assessment.sections.map((part) => {
          const got = part.marks / Math.max(1, part.total);
          const pass = got >= part.cutoff;
          return (
            <li key={part.kind + part.dimension} data-area={part.dimension}>
              <div className="mb-1.5 flex justify-between gap-3 text-sm">
                <span className="font-medium">{sectionName(part)}</span>
                <span className="tabular-nums text-muted">
                  {Math.round(got * 100)}%, needs {Math.round(part.cutoff * 100)}%
                  <span className={`ml-2 font-medium ${pass ? "text-good" : "text-bad"}`}>
                    {pass ? "Pass" : "Below"}
                  </span>
                </span>
              </div>
              <div className="relative h-3 rounded-full bg-sunken">
                <div className="h-full rounded-full bg-tone" style={{ width: `${got * 100}%` }} />
                <span className="absolute -inset-y-1 w-0.5 bg-ink" style={{ left: `${part.cutoff * 100}%` }} aria-hidden="true" />
              </div>
            </li>
          );
        })}
      </ul>
      <p className="mt-5 text-sm text-muted">
        The bars are ours. Companies don&apos;t publish theirs, and they move with how many people apply.
      </p>
    </section>
  );
}

function Result({ assessment, fresh, onNew }: { assessment: Assessment; fresh: boolean; onNew: () => void }) {
  const [onlyWrong, setOnlyWrong] = useState(false);
  const party = useRef<HTMLDivElement>(null);
  const { questions, verdict } = assessment;
  const answered = questions.filter(answeredIn);
  const right = answered.filter(isRight).length;
  // A timed test counts what you skipped, and a check does not.
  const marked = verdict ? questions : answered;
  const percent = marked.length
    ? (marked.reduce((sum, item) => sum + markOf(item), 0) / marked.length) * 100
    : 0;
  const good = verdict ? verdict === "likely" : answered.length > 0 && percent >= 60;
  useEffect(() => {
    if (good && fresh) celebrate(party.current);
  }, [good, fresh]);
  const seconds = questions.reduce((sum, item) => sum + item.seconds, 0);
  const skipped = questions.length - answered.length;
  const shown = questions.filter((item) => !onlyWrong || !isRight(item));
  return (
    <div className="mx-auto max-w-3xl">
      <PageHeader
        title={verdict ? VERDICTS[verdict].title : `${right} of ${answered.length} correct`}
        action={
          <div className="flex gap-2">
            <Link href="/mocks" onClick={onNew} className="btn btn-secondary">
              All tests
            </Link>
            <Link href="/dashboard" className="btn btn-primary">
              See your score
            </Link>
          </div>
        }
      >
        {assessment.title}: {verdict ? `${right} of ${questions.length} fully correct, ` : ""}
        {clock(seconds)} spent answering{skipped ? `, ${skipped} skipped` : ""}. Your score is updated, and anything you got wrong
        comes back in <Link href="/revision" className="link">revision</Link> tomorrow.
      </PageHeader>
      {verdict ? <Bars assessment={assessment} verdict={verdict} /> : null}
      <div ref={party} className="card flex flex-wrap items-center gap-x-10 gap-y-6 p-5 sm:p-7">
        <Ring value={percent} label={verdict ? "Marks" : "Correct"} size={150} />
        <div className="grid min-w-0 flex-1 basis-72 gap-x-8 gap-y-6 sm:grid-cols-3">
        {QUIZ_AREAS.map((key) => {
          const skills = assessment.skills.filter((skill) => skill.dimension === key);
          if (!skills.length) return null;
          return (
            <div key={key}>
              <h2 className="flex items-center gap-2 text-base">
                <Roundel area={key} size="sm" />
                {areaName(key)}
              </h2>
              <ul className="mt-2 space-y-1.5 text-sm">
                {skills.map((skill) => (
                  <li key={skill.skill_slug} className="flex justify-between gap-3">
                    <Link href={`/skills/${skill.skill_slug}`} className="hover:underline">
                      {skill.skill_name}
                    </Link>
                    <span
                      className={`font-mono tabular-nums ${
                        skill.correct === skill.asked ? "text-good" : "text-bad"
                      }`}
                    >
                      {skill.correct}/{skill.asked}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          );
        })}
        </div>
      </div>
      <div className="mb-3 mt-8 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-xl">Review</h2>
        <label className="flex items-center gap-2 text-sm">
          <input
            type="checkbox"
            className="h-4 w-4 accent-[rgb(var(--ink))]"
            checked={onlyWrong}
            onChange={(event) => setOnlyWrong(event.target.checked)}
          />
          Only wrong or skipped
        </label>
      </div>
      <ol className="space-y-4">
        {shown.map((item) => (
          <li key={item.slug} className="card p-5">
            <p className="mb-1 text-sm text-muted">
              {item.skill_name}
              {answeredIn(item) ? "" : " · skipped"}
            </p>
            {item.kind === "coding" ? (
              <>
                <h3 className="flex flex-wrap items-center justify-between gap-2 text-lg">
                  <Link href={`/practice/${item.slug}`} className="hover:underline">
                    {item.title}
                  </Link>
                  <span className={`font-mono text-sm tabular-nums ${isRight(item) ? "text-good" : "text-bad"}`}>
                    {item.passed} of {plural(item.total, "test")}
                  </span>
                </h3>
                {item.code ? (
                  <pre className="mt-3 max-h-80 overflow-auto rounded-lg bg-sunken p-4 font-mono text-[13px]">{item.code}</pre>
                ) : (
                  <Rich text={item.prompt_md} className="mt-2" />
                )}
              </>
            ) : (
              <>
                <Rich text={item.prompt_md} className="mb-4 font-medium" />
                <Choices
                  name={`review-${item.slug}`}
                  options={item.options}
                  selected={item.selected}
                  correct={item.correct}
                  disabled
                />
              </>
            )}
            {item.explanation ? (
              <Rich text={item.explanation} className="mt-4 text-sm text-muted" />
            ) : null}
          </li>
        ))}
      </ol>
      {shown.length === 0 ? <p className="text-muted">Nothing wrong here. Well done.</p> : null}
    </div>
  );
}

export function MocksView() {
  const { data, error, reload, setData } = useData<AssessmentState>("/me/assessment", {
    fresh: true,
  });
  const params = useSearchParams();
  const [finished, setFinished] = useState(false);

  if (!data) return <PageState error={error} onRetry={reload} />;
  if (data.active) {
    return (
      <Runner
        key={data.active.id}
        assessment={data.active}
        onFinish={(result) => {
          setData({ active: null, latest: result });
          setFinished(true);
          window.scrollTo(0, 0);
        }}
        onDiscard={() => setData({ ...data, active: null })}
      />
    );
  }
  if (data.latest && (finished || params.get("view") === "latest")) {
    return <Result assessment={data.latest} fresh={finished} onNew={() => setFinished(false)} />;
  }
  return <Intro latest={data.latest} onStart={(active) => setData({ ...data, active })} />;
}
