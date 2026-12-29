"use client";

import { Check, ChevronDown } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { AREAS, Roundel } from "@/components/brand";
import { Count } from "@/components/motion";
import { WeekReport } from "@/components/week-report";
import { GapCard } from "@/components/gaps";
import { Badge, Empty, Meter, PageHeader, PageState, Section, Segmented, Stop } from "@/components/ui";
import { areaHref, areaNote, plural } from "@/lib/format";
import type { Analysis, AreaLine } from "@/lib/types";
import { useData } from "@/lib/use-data";

/** One bar: points you have, points a target would add, and what is beyond it. */
function PointsBar({ lines }: { lines: AreaLine[] }) {
  return (
    <div>
      <div className="sweep flex h-12 gap-0.5 overflow-hidden rounded-xl" aria-hidden="true">
        {lines
          .filter((line) => line.weight > 0)
          .map((line) => {
            const total = line.weight * 100;
            const rest = Math.max(0, total - line.points - line.points_open);
            return (
              <div key={line.key} data-area={line.key} className="flex min-w-0" style={{ flexGrow: total, flexBasis: 0 }}>
                <span className="bg-tone" style={{ flexGrow: line.points, flexBasis: 0 }} />
                <span className="bg-tone/30" style={{ flexGrow: line.points_open, flexBasis: 0 }} />
                <span className="bg-sunken" style={{ flexGrow: rest, flexBasis: 0 }} />
              </div>
            );
          })}
      </div>
      <p className="mt-2 text-sm text-muted">
        Each block is as wide as the area&apos;s share of your score. Solid is what you have, light
        is what reaching the target adds.
      </p>
    </div>
  );
}

/** Projects and Profile are checklists, so nothing here can prove them. */
const PROVABLE: string[] = ["dsa", "core_cs", "aptitude", "interview"];

/** How much of the score rests on something other than the learner's word. */
function Proof({ score, proven, lines }: { score: number; proven: number; lines: AreaLine[] }) {
  const claimed = Math.max(0, score - proven);
  const most = lines
    .filter((line) => PROVABLE.includes(line.key) && line.points - line.proven >= 1)
    .sort((a, b) => b.points - b.proven - (a.points - a.proven))[0];
  if (!score) return null;
  return (
    <div className="mt-5 border-t border-line pt-5">
      <h2 className="text-lg">How much of it is proven</h2>
      <div className="mt-2 flex h-3 gap-0.5 overflow-hidden rounded-full" aria-hidden="true">
        <span className="bg-ink" style={{ flexGrow: proven, flexBasis: 0 }} />
        <span className="estimated bg-ink/40" style={{ flexGrow: claimed, flexBasis: 0 }} />
      </div>
      <p className="mt-2 text-sm">
        <strong>{Math.round(proven)} points</strong> come from answers marked here, timed tests and
        AI-scored interviews. <strong>{Math.round(claimed)} points</strong> are estimates or your
        own word: ratings, checklists and other sites.
      </p>
      <p className="mt-1 text-sm text-muted">
        {most ? (
          <>
            You can prove {Math.round(most.points - most.proven)} more in {most.name}.{" "}
            <Link href={areaHref(most.key)} className="link">
              Prove them
            </Link>{" "}
          </>
        ) : null}
        Projects and Profile are checklists, so those always rest on your word.
      </p>
    </div>
  );
}

function AreaDetail({ line }: { line: AreaLine }) {
  const [open, setOpen] = useState(false);
  return (
    <li data-area={line.key} className="card overflow-hidden">
      <button
        type="button"
        aria-expanded={open}
        onClick={() => setOpen(!open)}
        className="row-link grid w-full grid-cols-[auto_1fr_auto] items-center gap-x-4 gap-y-3 p-5 text-left sm:grid-cols-[auto_11rem_1fr_6.5rem_auto]"
      >
        <Roundel area={line.key} size="lg" />
        <span>
          <span className="block font-display text-lg font-extrabold leading-tight">{line.name}</span>
          <span className="text-sm text-muted">{areaNote(line)}</span>
        </span>
        <span className="col-span-3 row-start-2 sm:col-span-1 sm:row-start-auto">
          <Meter
            score={line.score}
            target={line.target}
            label={line.name}
            estimated={line.estimated_count > 0 && line.estimated_count === line.stations.filter((s) => s.score !== null).length}
          />
        </span>
        <span className="hidden text-right text-sm sm:block">
          <span className="block font-display text-lg font-extrabold tabular-nums leading-tight">
            {Math.round(line.points)} of {Math.round(line.weight * 100)}
          </span>
          <span className="text-muted">points</span>
        </span>
        <ChevronDown
          className={`h-5 w-5 text-muted transition-transform ${open ? "rotate-180" : ""}`}
          aria-hidden="true"
        />
      </button>
      {open ? (
        <ul className="grid gap-x-8 border-t border-line p-3 sm:grid-cols-2 sm:p-4">
          {line.stations.map((station) => (
            <li key={station.key}>
              <Link
                href={station.href}
                className="row-link flex items-center gap-3 rounded-lg px-2 py-2 text-sm"
              >
                <Stop state={station.state} />
                <span className="flex-1 font-medium">{station.name}</span>
                {station.guide && station.solved !== null ? (
                  <span className="text-xs tabular-nums text-muted">
                    {station.solved}/{station.guide} solved
                  </span>
                ) : null}
                <span className="w-14 text-right font-mono tabular-nums">
                  {station.score === null ? "–" : `${station.estimated ? "~" : ""}${Math.round(station.score * 100)}`}
                </span>
              </Link>
            </li>
          ))}
        </ul>
      ) : null}
    </li>
  );
}

export function AnalysisView() {
  const { data, error, reload } = useData<Analysis>("/me/analysis");
  const [area, setArea] = useState("all");
  if (!data) return <PageState error={error} onRetry={reload} />;
  if (!data.target) {
    return (
      <>
        <PageHeader title="Gap analysis" />
        <Empty title="Choose a target first" action={<Link href="/dashboard" className="btn btn-primary">Choose a target</Link>}>
          What you lack depends on the companies you want.
        </Empty>
      </>
    );
  }
  const shown = data.gaps.filter((gap) => area === "all" || gap.area === area);
  const present = AREAS.filter((item) => data.gaps.some((gap) => gap.area === item.key));

  return (
    <div className="space-y-10">
      <PageHeader title="Gap analysis">
        Everything measured so far, against what {data.target.name} roles ask for. The biggest
        gains come first.
      </PageHeader>

      <section className="card p-5 sm:p-6">
        <div className="mb-4 flex flex-wrap gap-x-12 gap-y-4">
          {[
            ["You have", Math.round(data.score ?? 0)],
            ["Reaching targets adds", Math.round(data.potential), "+"],
            ["That would be", Math.round((data.score ?? 0) + data.potential)],
          ].map(([label, value, plus]) => (
            <div key={String(label)}>
              <p className="text-sm text-muted">{label}</p>
              <p className="font-display text-5xl font-black">
                {plus}
                <Count value={Number(value)} />
              </p>
            </div>
          ))}
        </div>
        <PointsBar lines={data.lines} />
        <Proof score={data.score ?? 0} proven={data.proven} lines={data.lines} />
      </section>

      <WeekReport />

      <Section
        title="What to fix, in order"
        action={
          present.length > 1 ? (
            <Segmented
              label="Area"
              value={area}
              options={[{ value: "all", label: "All" }, ...present.map((item) => ({ value: item.key as string, label: item.name }))]}
              onChange={setArea}
            />
          ) : null
        }
      >
        {shown.length ? (
          <ol key={area} className="card stagger divide-y divide-line overflow-hidden">
            {shown.map((gap, index) => (
              <GapCard key={gap.key} gap={gap} rank={index + 1} detailed />
            ))}
          </ol>
        ) : (
          <p className="card p-5 text-muted">No gaps found here.</p>
        )}
      </Section>

      <Section title="Area by area" note="Open one to see every skill in it. A ~ means estimated from other sites.">
        <ul className="stagger space-y-3">
          {data.lines.map((line) => (
            <AreaDetail key={line.key} line={line} />
          ))}
        </ul>
      </Section>

      {data.strengths.length ? (
        <Section title="What is already working">
          <ul className="grid gap-3 sm:grid-cols-2">
            {data.strengths.map((item) => (
              <li key={item.title} className="card flex gap-3 p-4">
                <Check className="mt-0.5 h-5 w-5 shrink-0 text-good" aria-hidden="true" />
                <span>
                  <span className="block font-medium">{item.title}</span>
                  <span className="text-sm text-muted">{item.detail}</span>
                </span>
              </li>
            ))}
          </ul>
        </Section>
      ) : null}

      {data.connected ? null : (
        <p className="text-sm text-muted">
          <Badge>Tip</Badge> <Link href="/profiles" className="link">Connect a coding profile</Link>{" "}
          and the {plural(data.lines[0]?.total ?? 0, "DSA skill")} get a first estimate from what you
          already solved.
        </p>
      )}
    </div>
  );
}
