"use client";

import { SlidersHorizontal } from "lucide-react";
import { motion } from "motion/react";
import { useState, type FormEvent } from "react";
import { toast } from "sonner";

import { PlanTaskRow } from "@/components/plan-task";
import { Badge, Dialog, ErrorNote, Field, PageHeader, PageState, Section } from "@/components/ui";
import { api } from "@/lib/api";
import { duration, isoDay, parseDay, plural, shortDate } from "@/lib/format";
import type { Plan, PlanSettings, PlanTask } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

const WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const MINUTES = [30, 45, 60, 90, 120, 180, 240];

const inDays = (count: number) => {
  const now = new Date();
  return isoDay(new Date(now.getFullYear(), now.getMonth(), now.getDate() + count));
};

function PlanForm({ settings, onSaved }: { settings: PlanSettings | null; onSaved: (plan: Plan) => void }) {
  const [days, setDays] = useState(settings?.study_days ?? [0, 1, 2, 3, 4, 5]);
  const { busy, error, run } = useAction();

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    void run(async () =>
      onSaved(
        await api<Plan>("/me/plan", {
          method: "PUT",
          body: {
            target_date: String(form.get("target_date")),
            minutes_per_day: Number(form.get("minutes")),
            study_days: days,
          } satisfies PlanSettings,
        }),
      ),
    );
  }

  return (
    <form onSubmit={submit} className="space-y-5">
      <div className="grid gap-5 sm:grid-cols-2">
        <Field label="Placement season starts" hint="Your first test or interview, as best you know">
          <input
            name="target_date"
            type="date"
            required
            min={inDays(1)}
            className="input"
            defaultValue={settings?.target_date ?? inDays(90)}
          />
        </Field>
        <Field label="Time you can give on a study day">
          <select name="minutes" className="input" defaultValue={settings?.minutes_per_day ?? 90}>
            {[...new Set([...MINUTES, settings?.minutes_per_day ?? 90])]
              .sort((a, b) => a - b)
              .map((value) => (
                <option key={value} value={value}>
                  {duration(value)}
                </option>
              ))}
          </select>
        </Field>
      </div>
      <fieldset>
        <legend className="mb-2 text-sm font-medium">Study days</legend>
        <div className="flex flex-wrap gap-2">
          {WEEKDAYS.map((label, day) => {
            const on = days.includes(day);
            return (
              <button
                key={label}
                type="button"
                aria-pressed={on}
                onClick={() => setDays(on ? days.filter((item) => item !== day) : [...days, day].sort())}
                className={`btn min-h-10 px-3.5 ${on ? "btn-primary" : "btn-secondary"}`}
              >
                {label}
              </button>
            );
          })}
        </div>
      </fieldset>
      <ErrorNote message={error} />
      <button className="btn btn-primary" disabled={busy || !days.length}>
        {busy ? "Planning…" : settings ? "Save and rebuild" : "Build my plan"}
      </button>
    </form>
  );
}

function Phases({ plan }: { plan: Plan }) {
  const today = isoDay(new Date());
  const length = (start: string, end: string) =>
    Math.round((parseDay(end).getTime() - parseDay(start).getTime()) / 86_400_000) + 1;
  return (
    <ol className="card grid gap-5 p-5 sm:flex sm:gap-1 sm:p-6">
      {plan.phases.map((phase) => {
        const now = phase.start <= today && today <= phase.end;
        const past = phase.end < today;
        return (
          <li key={phase.key} className="min-w-0 sm:basis-0" style={{ flexGrow: Math.max(length(phase.start, phase.end), 8) }}>
            <div className="mb-2.5 flex items-center" aria-hidden="true">
              <span
                className={`h-4 w-4 shrink-0 rounded-full border-4 ${now || past ? "border-ink" : "border-line"} ${past ? "bg-ink" : "bg-surface"}`}
              />
              <span className="relative h-1.5 flex-1 bg-line">
                <motion.span
                  className="absolute inset-y-0 left-0 bg-ink"
                  initial={{ width: 0 }}
                  animate={{ width: `${past ? 100 : now ? (length(phase.start, today) / length(phase.start, phase.end)) * 100 : 0}%` }}
                  transition={{ duration: 1, delay: 0.3, ease: [0.16, 1, 0.3, 1] }}
                />
                {now ? (
                  <motion.span
                    className="absolute -top-2 h-5 w-9 -translate-x-1/2 rounded-md bg-ink ring-2 ring-surface"
                    initial={{ left: 0 }}
                    animate={{ left: `max(1.1rem, ${(length(phase.start, today) / length(phase.start, phase.end)) * 100}%)` }}
                    transition={{ duration: 1, delay: 0.3, ease: [0.16, 1, 0.3, 1] }}
                  >
                    <span className="absolute inset-x-1 top-1 h-1.5 rounded-[2px] bg-surface/70" />
                    <span className="line-train-wide absolute inset-x-0 bottom-0.5 h-1" />
                  </motion.span>
                ) : null}
              </span>
            </div>
            <p className="flex flex-wrap items-center gap-2 pr-3 font-display text-lg font-extrabold">
              {phase.name}
              {now ? <Badge tone="good">Now</Badge> : null}
            </p>
            <p className="pr-3 text-sm text-muted">
              {shortDate(phase.start)} to {shortDate(phase.end)}. {phase.goal}.
            </p>
          </li>
        );
      })}
    </ol>
  );
}

function LoadNote({ load }: { load: NonNullable<Plan["load"]> }) {
  const short = load.needed_hours > load.available_hours;
  return (
    <p className={`rounded-lg px-4 py-3 text-sm ${short ? "bg-warn-soft text-warn" : "bg-good-soft text-good"}`}>
      Closing your gaps needs about {plural(load.needed_hours, "hour")}. You have{" "}
      {plural(load.available_hours, "hour")} before the date.{" "}
      {short
        ? "The plan puts the highest-value work first. Adding a study day or 30 minutes helps most."
        : "That is enough, with room for revision and mocks."}
    </p>
  );
}

export function PlanView() {
  const { data, error, reload, setData } = useData<Plan>("/me/plan");
  const [editing, setEditing] = useState(false);
  if (!data) return <PageState error={error} onRetry={reload} />;

  if (!data.settings) {
    return (
      <div className="max-w-2xl">
        <PageHeader title="Study plan">
          Tell us when it starts and how much time you have. You get a daily list built from your
          own gaps: what to read, what to solve, and when to sit a mock.
        </PageHeader>
        <div className="card p-5 sm:p-7">
          <PlanForm settings={null} onSaved={setData} />
        </div>
      </div>
    );
  }

  const today = isoDay(new Date());
  const byDay = new Map<string, PlanTask[]>();
  for (const task of data.tasks) byDay.set(task.day, [...(byDay.get(task.day) ?? []), task]);
  const update = (next: PlanTask) =>
    setData({ ...data, tasks: data.tasks.map((task) => (task.id === next.id ? next : task)) });

  return (
    <div className="space-y-10">
      <PageHeader
        title={data.days_left ? `${plural(data.days_left, "day")} to go` : "The season is here"}
        action={
          <button type="button" className="btn btn-secondary" onClick={() => setEditing(true)}>
            <SlidersHorizontal /> Change plan
          </button>
        }
      >
        {data.settings.minutes_per_day} minutes a day, {plural(data.settings.study_days.length, "day")} a
        week.
        {data.planned_last_week
          ? ` You finished ${data.done_last_week} of ${plural(data.planned_last_week, "task")} in the last week.`
          : " The plan refills each day and adjusts as your scores change."}
      </PageHeader>
      <ErrorNote message={error} onRetry={reload} />
      <Phases plan={data} />
      {data.load ? <LoadNote load={data.load} /> : null}

      <Section title="The next seven days" note="Tick things off, or just do them: finished work is ticked for you.">
        <div className="stagger space-y-4">
          {[...byDay.entries()].map(([day, tasks]) => {
            const done = tasks.filter((task) => task.done_at).length;
            return (
              <section
                key={day}
                className={`card px-5 pb-2 pt-4 ${day === today ? "border-ink ring-1 ring-ink" : ""}`}
              >
                <div className="flex items-baseline justify-between gap-3">
                  <h3 className="text-xl">
                    {day === today
                      ? "Today"
                      : parseDay(day).toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "short" })}
                  </h3>
                  <span className="text-sm text-muted">
                    {done ? `${done} of ${tasks.length} done` : duration(tasks.reduce((sum, task) => sum + task.minutes, 0))}
                  </span>
                </div>
                <ul className="divide-y divide-line">
                  {tasks.map((task) => (
                    <PlanTaskRow key={task.id} task={task} onChange={update} />
                  ))}
                </ul>
              </section>
            );
          })}
          {byDay.size ? null : (
            <p className="card p-5 text-muted">
              Nothing left to schedule. Raise your target, or keep sharp with mocks and revision.
            </p>
          )}
        </div>
      </Section>

      {editing ? (
        <Dialog title="Change plan" onClose={() => setEditing(false)}>
          <p className="mb-5 text-sm text-muted">
            Finished tasks stay. The rest is planned again from today.
          </p>
          <PlanForm
            settings={data.settings}
            onSaved={(next) => {
              setData(next);
              setEditing(false);
              toast("Your plan is rebuilt");
            }}
          />
        </Dialog>
      ) : null}
    </div>
  );
}
