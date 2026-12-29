"use client";

import { ArrowUpRight, X } from "lucide-react";
import { AnimatePresence, motion } from "motion/react";
import Link from "next/link";
import { useState } from "react";

import { SmartLink } from "@/components/plan-task";
import { DifficultyBadge, Empty, ErrorNote, PageHeader, PageState, Section } from "@/components/ui";
import { api } from "@/lib/api";
import { daysUntil, plural } from "@/lib/format";
import type { Review, ReviewList } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

const GRADES = [
  { value: "again", label: "Forgot it" },
  { value: "hard", label: "Hard" },
  { value: "good", label: "Good" },
  { value: "easy", label: "Easy" },
] as const;

function Card({ item, left, onGraded }: { item: Review; left: number; onGraded: (next: ReviewList) => void }) {
  const { busy, error, run } = useAction();
  return (
    <motion.article
      initial={{ opacity: 0, y: -22, scale: 0.94 }}
      animate={{ opacity: 1, y: 0, scale: 1, rotate: 0 }}
      exit={{ opacity: 0, x: 420, rotate: 14 }}
      transition={{ type: "spring", stiffness: 210, damping: 24 }}
      className="card relative p-6 shadow-lift sm:p-8"
    >
      <div className="flex items-center justify-between gap-3 text-sm text-muted">
        <span>{item.skill_name}</span>
        <span>{left === 1 ? "Last one" : `${left} left`}</span>
      </div>
      <h2 className="mt-3 text-2xl sm:text-3xl">{item.title}</h2>
      <div className="mt-3 flex flex-wrap items-center gap-2 text-sm text-muted">
        <DifficultyBadge value={item.difficulty} />
        {item.lapses ? `Forgotten ${plural(item.lapses, "time")}` : null}
      </div>
      <p className="mt-5">
        Say the approach and its time complexity out loud before you open it. Then grade how well
        you remembered.
      </p>
      <SmartLink href={item.href} className="btn btn-secondary mt-4">
        Open the {item.kind === "quiz" ? "question" : "problem"} <ArrowUpRight />
      </SmartLink>
      <div className="mt-7 grid grid-cols-2 gap-2 border-t border-line pt-5 sm:grid-cols-4">
        {GRADES.map((grade) => (
          <button
            key={grade.value}
            type="button"
            disabled={busy}
            className={`btn min-h-12 ${grade.value === "good" ? "btn-primary" : "btn-secondary"}`}
            onClick={() =>
              void run(async () =>
                onGraded(
                  await api<ReviewList>(`/me/reviews/${item.id}`, {
                    method: "POST",
                    body: { grade: grade.value },
                  }),
                ),
              )
            }
          >
            {grade.label}
          </button>
        ))}
      </div>
      <div className="mt-3">
        <ErrorNote message={error} />
      </div>
    </motion.article>
  );
}

export function RevisionView() {
  const { data, error, reload, setData } = useData<ReviewList>("/me/reviews");
  const [done, setDone] = useState(0);
  const drop = useAction();
  if (!data) return <PageState error={error} onRetry={reload} />;
  const [current] = data.due;

  return (
    <div className="space-y-10">
      <PageHeader title="Revision">
        Problems you solved and questions you missed come back just before you would forget them.
        The better you remember, the longer the gap.
      </PageHeader>
      <ErrorNote message={drop.error ?? error} />
      {current ? (
        <div className="relative mx-auto max-w-2xl pt-7">
          {/* The cards still waiting. */}
          {data.due.length > 2 ? <span className="card absolute inset-x-10 bottom-6 top-0 opacity-50" aria-hidden="true" /> : null}
          {data.due.length > 1 ? <span className="card absolute inset-x-5 bottom-3 top-3.5 opacity-80" aria-hidden="true" /> : null}
          <AnimatePresence mode="popLayout" initial={false}>
            <Card
              key={current.id}
              item={current}
              left={data.due.length}
              onGraded={(next) => {
                setData(next);
                setDone(done + 1);
              }}
            />
          </AnimatePresence>
        </div>
      ) : (
        <Empty
          title={done ? `Done. You revised ${plural(done, "item")}` : data.later.length ? "Nothing due today" : "Nothing to revise yet"}
          action={
            <Link href={data.later.length ? "/practice" : "/sheet"} className="btn btn-primary">
              {data.later.length ? "Practise something new" : "Open the problem sheet"}
            </Link>
          }
        >
          {data.later.length
            ? `The next one comes up ${daysUntil(data.later[0].due_on).toLowerCase()}.`
            : "Solve a problem here, miss a question in a test, or mark one Revise on the sheet, and it appears here the next day."}
        </Empty>
      )}
      {data.later.length ? (
        <Section title="Coming back later">
          <ul className="card divide-y divide-line overflow-hidden">
            {data.later.map((item) => (
              <li key={item.id} className="flex items-center gap-3 py-1.5 pl-4 pr-2 text-sm">
                <span className="min-w-0 flex-1">
                  <SmartLink href={item.href} className="block truncate font-medium hover:underline">
                    {item.title}
                  </SmartLink>
                  <span className="text-muted">{item.skill_name}</span>
                </span>
                <span className="shrink-0 text-muted">{daysUntil(item.due_on)}</span>
                <button
                  type="button"
                  className="btn btn-quiet px-2"
                  aria-label={`Stop revising ${item.title}`}
                  onClick={() =>
                    void drop.run(async () => {
                      await api(`/me/reviews/${item.id}`, { method: "DELETE" });
                      setData({ ...data, later: data.later.filter((other) => other.id !== item.id) });
                    })
                  }
                >
                  <X />
                </button>
              </li>
            ))}
          </ul>
        </Section>
      ) : null}
    </div>
  );
}
