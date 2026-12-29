"use client";

import { ArrowLeft, ArrowRight, ArrowUpRight, BookOpen, ChevronDown, Copy, TriangleAlert } from "lucide-react";
import dynamic from "next/dynamic";
import Link from "next/link";
import { toast } from "sonner";

import { Roundel } from "@/components/brand";
import { LessonContents } from "@/components/lesson-contents";
import { LineRoute } from "@/components/line-route";
import { LongList } from "@/components/practice";
import {
  Badge,
  DifficultyBadge,
  ErrorNote,
  Meter,
  PageHeader,
  PageState,
  Rich,
  Section,
  Stop,
} from "@/components/ui";
import { plural, shortDate } from "@/lib/format";
import { highlight } from "@/lib/highlight";
import type { Analysis, Difficulty, Lesson, MasteryDetail, SheetRow, Skill, SkillDetail } from "@/lib/types";
import { useData } from "@/lib/use-data";

const ScoreChart = dynamic(() => import("@/components/charts").then((m) => m.ScoreChart), { ssr: false });

const LEVELS: Difficulty[] = ["easy", "medium", "hard"];
const TAUGHT = ["dsa", "core_cs", "aptitude"];

export function SkillsView() {
  const { data, error, reload } = useData<Analysis>("/me/analysis");
  if (!data) return <PageState error={error} onRetry={reload} />;
  const lines = data.lines.filter((line) => TAUGHT.includes(line.key));
  const total = lines.reduce((sum, line) => sum + line.total, 0);
  const done = lines.reduce((sum, line) => sum + line.done, 0);
  return (
    <div className="space-y-6">
      <PageHeader title="Learn">
        A lesson for each topic: the idea, code to remember, a worked example, the usual mistakes
        and what interviewers ask. {done} of {total} done.
      </PageHeader>
      {lines.map((line) => {
        const next = line.stations.find((station) => station.state !== "done");
        return (
          <section key={line.key} data-area={line.key} className="card p-5 sm:p-7">
            <div className="mb-6 flex flex-wrap items-center gap-x-3 gap-y-4 lg:mb-2">
              <Roundel area={line.key} size="lg" />
              <div className="flex-1">
                <h2 className="text-2xl leading-tight">{line.name}</h2>
                <p className="text-sm text-muted">
                  {line.done} of {line.total} done
                </p>
              </div>
              {next ? (
                <Link href={next.href} className="btn btn-secondary max-sm:w-full">
                  Next: {next.name} <ArrowRight />
                </Link>
              ) : null}
            </div>
            <LineRoute line={line} />
          </section>
        );
      })}
      <p className="text-sm text-muted">
        The number on a stop is your score there. ~ means it is estimated from your coding profiles.
      </p>
    </div>
  );
}

const CODE_COLOURS = {
  comment: "text-[#8e93a6] italic",
  string: "text-[#a5d6a0]",
  keyword: "text-[#8fb4ff]",
  number: "text-[#f5b566]",
  call: "text-[#d9b3ff]",
};

function CodeBlock({ code, language }: { code: string; language: string }) {
  return (
    <pre
      tabIndex={0}
      className="overflow-x-auto rounded-xl bg-[#17181c] p-5 font-mono text-[13px] leading-relaxed text-[#e8e9ee]"
    >
      {highlight(code, language).map((token, index) =>
        token.kind ? (
          <span key={index} className={CODE_COLOURS[token.kind]}>
            {token.text}
          </span>
        ) : (
          token.text
        ),
      )}
    </pre>
  );
}

function LessonBody({ lesson }: { lesson: Lesson }) {
  return (
    <article className="space-y-8 [&_[data-stop]]:scroll-mt-20">
      <Rich text={lesson.idea} className="text-lg leading-relaxed" />

      <section data-stop="When to use it">
        <h2 className="mb-2.5 text-xl">Reach for it when</h2>
        <ul className="space-y-2">
          {lesson.when.map((line) => (
            <li key={line} className="flex gap-3">
              <span className="mt-2 h-2 w-2 shrink-0 rounded-full bg-tone" aria-hidden="true" />
              <Rich text={line} />
            </li>
          ))}
        </ul>
      </section>

      <section data-stop="The code">
        <div className="mb-2.5 flex items-center justify-between gap-3">
          <h2 className="text-xl">
            {lesson.language === "python" || lesson.language === "sql" ? "Code to remember" : "Work it through"}
          </h2>
          <button
            type="button"
            className="btn btn-quiet min-h-8"
            onClick={() =>
              void navigator.clipboard.writeText(lesson.code).then(
                () => toast("Copied"),
                () => toast.error("Your browser blocked copying."),
              )
            }
          >
            <Copy /> Copy
          </button>
        </div>
        <CodeBlock code={lesson.code} language={lesson.language} />
        {lesson.cost ? (
          <div className="mt-2 text-sm text-muted">
            <Rich text={lesson.cost} />
          </div>
        ) : null}
      </section>

      {lesson.parts.map((part) => (
        <section key={part.title} data-stop={part.title}>
          <h2 className="mb-2.5 text-xl">{part.title}</h2>
          <Rich text={part.text} className="leading-relaxed" />
          {part.code ? (
            <div className="mt-3">
              <CodeBlock code={part.code} language={lesson.language} />
            </div>
          ) : null}
        </section>
      ))}

      <section data-stop="Worked example">
        <h2 className="mb-2.5 text-xl">Worked example</h2>
        <div className="card p-5">
          <Rich text={lesson.example.ask} className="font-medium" />
          <ol className="mt-4 space-y-3">
            {lesson.example.steps.map((step, index) => (
              <li key={step} className="flex gap-3">
                <span
                  className="grid h-6 w-6 shrink-0 place-items-center rounded-full border-2 border-tone text-xs font-bold tabular-nums"
                  aria-hidden="true"
                >
                  {index + 1}
                </span>
                <Rich text={step} />
              </li>
            ))}
          </ol>
          <div className="mt-4 border-t border-line pt-4">
            <p className="text-sm text-muted">Answer</p>
            <Rich text={lesson.example.answer} className="font-medium" />
          </div>
        </div>
      </section>

      <section data-stop="Common mistakes">
        <h2 className="mb-2.5 text-xl">Where people slip</h2>
        <ul className="space-y-2.5">
          {lesson.pitfalls.map((line) => (
            <li key={line} className="flex gap-3">
              <TriangleAlert className="mt-1 h-4 w-4 shrink-0 text-warn" aria-hidden="true" />
              <Rich text={line} />
            </li>
          ))}
        </ul>
      </section>

      <section data-stop="Check yourself">
        <h2 className="mb-1 text-xl">Check yourself</h2>
        <p className="mb-2.5 text-sm text-muted">Say your answer first, then open it.</p>
        <div className="card divide-y divide-line">
          {lesson.check.map((item) => (
            <details key={item.question} className="group px-4 py-3">
              <summary className="flex cursor-pointer list-none items-start justify-between gap-3 font-medium [&::-webkit-details-marker]:hidden">
                <Rich text={item.question} />
                <ChevronDown
                  className="mt-1 h-4 w-4 shrink-0 text-muted transition-transform group-open:rotate-180"
                  aria-hidden="true"
                />
              </summary>
              <Rich text={item.answer} className="mt-2" />
            </details>
          ))}
        </div>
      </section>

      <section data-stop="Interview questions">
        <h2 className="mb-2.5 text-xl">What interviewers ask</h2>
        <ul className="card divide-y divide-line">
          {lesson.asked.map((line) => (
            <li key={line} className="px-4 py-3">
              <Rich text={line} />
            </li>
          ))}
        </ul>
      </section>

      {lesson.link ? (
        <a href={lesson.link.url} target="_blank" rel="noopener noreferrer" className="link inline-flex items-center gap-1">
          Go deeper: {lesson.link.label}
          <ArrowUpRight className="h-4 w-4" aria-hidden="true" />
        </a>
      ) : null}
    </article>
  );
}

function SkillLinks({ title, items }: { title: string; items: Skill[] }) {
  if (!items.length) return null;
  return (
    <div>
      <h2 className="mb-2 text-base">{title}</h2>
      <ul className="flex flex-wrap gap-2">
        {items.map((skill) => (
          <li key={skill.slug}>
            <Link href={`/skills/${skill.slug}`} className="btn btn-secondary min-h-8 px-3">
              {skill.name}
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}

const POLARITY = {
  positive: { tone: "good", label: "Right" },
  negative: { tone: "bad", label: "Wrong" },
  neutral: { tone: "neutral", label: "Mixed" },
} as const;

export function SkillView({ slug }: { slug: string }) {
  const skill = useData<SkillDetail>(`/skills/${slug}`);
  const mine = useData<MasteryDetail>(`/me/skills/${slug}`);
  const lesson = useData<Lesson>(`/lessons/${slug}`, { optional: true });
  const analysis = useData<Analysis>("/me/analysis");
  const sheet = useData<{ items: SheetRow[] }>("/me/sheet");
  if (!skill.data || !mine.data) {
    return (
      <PageState
        error={skill.error ?? mine.error}
        onRetry={() => void Promise.all([skill.reload(), mine.reload()])}
      />
    );
  }
  const line = analysis.data?.lines.find((item) => item.stations.some((stop) => stop.key === slug));
  const station = line?.stations.find((stop) => stop.key === slug);
  const score = station?.score ?? (mine.data.score === null ? null : Number(mine.data.score));
  const onSheet = (sheet.data?.items ?? []).filter((row) => row.skill_slug === slug);
  const listed = new Set(onSheet.map((row) => row.practice_slug));
  const practice = skill.data.linked_problems
    .filter((problem) => !listed.has(problem.slug))
    .sort((a, b) => LEVELS.indexOf(a.difficulty) - LEVELS.indexOf(b.difficulty));
  // The chart shows one point per day, so keep the last result of each.
  const history = [
    ...new Map(
      [...mine.data.snapshots]
        .sort((a, b) => a.computed_at.localeCompare(b.computed_at))
        .map((item) => [item.computed_at.slice(0, 10), Number(item.score) * 100]),
    ),
  ].map(([day, value]) => ({ day, score: value }));

  return (
    <div data-area={line?.key}>
      <Link href="/skills" className="inline-flex items-center gap-1.5 text-sm text-muted hover:text-ink">
        <ArrowLeft className="h-4 w-4" aria-hidden="true" />
        All topics
      </Link>
      <div className="mt-9 md:mt-3">
        <PageHeader title={skill.data.name} area={line?.key}>
          {skill.data.description}
        </PageHeader>
      </div>

      <div className="grid gap-10 lg:grid-cols-[1fr_20rem]">
        <div className="min-w-0 space-y-10">
          {lesson.data ? (
            <>
              <p className="-mb-6 flex items-center gap-2 text-sm text-muted">
                <BookOpen className="h-4 w-4" aria-hidden="true" />
                {lesson.data.minutes} minute read
              </p>
              <LessonBody lesson={lesson.data} />
            </>
          ) : null}
          <Section title="Practise it here">
            <LongList items={practice} className="card divide-y divide-line overflow-hidden">
              {(problem) => (
                <li key={problem.slug}>
                  <Link
                    href={`/practice/${problem.slug}`}
                    className="row-link flex items-center justify-between gap-3 px-4 py-3"
                  >
                    <span className="flex-1 font-medium">{problem.title}</span>
                    <span className="text-sm text-muted">
                      {problem.activity_kind === "quiz" ? "Quiz" : line?.key === "core_cs" ? "Query" : "Code"}
                    </span>
                    <DifficultyBadge value={problem.difficulty} />
                  </Link>
                </li>
              )}
            </LongList>
          </Section>
          {onSheet.length ? (
            <Section title="From the problem sheet" note="The questions companies ask most. Solve them here.">
              <ul className="card divide-y divide-line overflow-hidden">
                {onSheet.map((row) => (
                  <li key={row.slug}>
                    <Link
                      href={`/practice/${row.practice_slug}`}
                      className="row-link flex items-center gap-3 px-4 py-3"
                    >
                      <Stop state={row.status === "todo" ? "open" : row.status === "solved" ? "done" : "started"} />
                      <span className="flex-1 font-medium">{row.title}</span>
                      <DifficultyBadge value={row.difficulty} />
                    </Link>
                  </li>
                ))}
              </ul>
            </Section>
          ) : null}
        </div>

        <aside aria-label="Your progress" className="space-y-6">
          <section className="card p-5">
            <p className="text-sm text-muted">Your score</p>
            <p className="mb-3 font-display text-5xl font-black tabular-nums">
              {score === null ? "–" : Math.round(score * 100)}
            </p>
            <Meter score={score} label={skill.data.name} estimated={station?.estimated} />
            <p className="mt-3 text-sm text-muted">
              {station?.estimated
                ? `Estimated from ${plural(station.solved ?? 0, "problem")} you solved elsewhere. Answer two questions here to measure it.`
                : score === null
                  ? mine.data.evidence_count
                    ? "One more result will give you a score."
                    : "Answer two questions to get a score."
                  : `From ${plural(mine.data.evidence_count, "result")} here.`}
            </p>
            {station?.guide ? (
              <p className="mt-1 text-sm text-muted">
                {plural(station.solved ?? 0, "problem")} solved across your profiles. About {station.guide} is a good base.
              </p>
            ) : null}
            {TAUGHT.includes(line?.key ?? "") ? (
              <Link href={`/mocks?skill=${slug}`} className="btn btn-primary mt-4 w-full">
                Quick test
              </Link>
            ) : null}
            {history.length > 1 ? (
              <div className="mt-5">
                <ScoreChart points={history} area={line?.key} />
              </div>
            ) : null}
          </section>
          <SkillLinks title="Learn first" items={skill.data.prerequisites} />
          <SkillLinks title="Leads to" items={skill.data.dependents} />
          {mine.data.evidence_timeline.length ? (
            <section>
              <h2 className="mb-2 text-base">Recent results</h2>
              <ul className="space-y-2.5 text-sm">
                {mine.data.evidence_timeline.slice(0, 4).map((item) => (
                  <li key={item.id} className="flex items-start gap-2.5">
                    <Badge tone={POLARITY[item.polarity].tone}>{POLARITY[item.polarity].label}</Badge>
                    <span className="flex-1">{item.summary_text}</span>
                    <span className="shrink-0 text-muted">{shortDate(item.created_at)}</span>
                  </li>
                ))}
              </ul>
            </section>
          ) : null}
          <ErrorNote message={skill.error ?? mine.error} />
          {lesson.data ? <LessonContents key={slug} /> : null}
        </aside>
      </div>
    </div>
  );
}
