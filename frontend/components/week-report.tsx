"use client";

import Link from "next/link";

import { Badge, Section } from "@/components/ui";
import { plural, shortDate } from "@/lib/format";
import type { WeeklyReport } from "@/lib/types";
import { useData } from "@/lib/use-data";

const VERDICTS = {
  likely: { text: "Likely clear", tone: "good" },
  close: { text: "Close", tone: "warn" },
  not_yet: { text: "Not yet", tone: "bad" },
} as const;

/** The last seven days, in the same words as the weekly email. */
export function WeekReport() {
  const { data } = useData<WeeklyReport>("/me/report");
  if (!data) return null;
  const change = data.change ?? 0;
  const figures = [
    {
      label: "Score",
      value: data.score === null ? "–" : Math.round(data.score),
      note: change ? `${change > 0 ? "Up" : "Down"} ${Math.abs(change)}` : "No change",
    },
    { label: "Days active", value: `${data.active_days}/7`, note: plural(data.solved, "question") + " done" },
    {
      label: "Plan",
      value: data.planned ? `${data.done}/${data.planned}` : "–",
      note: data.planned ? "tasks done" : "No tasks this week",
    },
    { label: "Interviews", value: data.interviews, note: "mock interviews" },
  ];
  return (
    <Section
      title="Your last seven days"
      note={`${shortDate(data.start)} to ${shortDate(data.end)}`}
      action={
        <Link href="/settings#emails" className="link text-sm">
          Get this by email
        </Link>
      }
    >
      <div className="card p-5 sm:p-6">
        <dl className="grid grid-cols-2 gap-5 sm:grid-cols-4">
          {figures.map((figure) => (
            <div key={figure.label}>
              <dt className="text-sm text-muted">{figure.label}</dt>
              <dd className="font-display text-4xl font-black tabular-nums">{figure.value}</dd>
              <dd className="text-sm text-muted">{figure.note}</dd>
            </div>
          ))}
        </dl>
        {data.tests.length ? (
          <ul className="mt-5 divide-y divide-line border-t border-line">
            {data.tests.map((test, index) => (
              <li key={index} className="flex items-center gap-3 py-2.5">
                <span className="flex-1">{test.title}</span>
                <span className="font-mono text-sm tabular-nums">{test.percent}%</span>
                {test.verdict ? (
                  <Badge tone={VERDICTS[test.verdict].tone}>{VERDICTS[test.verdict].text}</Badge>
                ) : null}
              </li>
            ))}
          </ul>
        ) : null}
      </div>
    </Section>
  );
}
