"use client";

import { ArrowUpRight, CalendarPlus } from "lucide-react";
import { useEffect, useState } from "react";

import { Countdown } from "@/components/progress";
import { SiteMark } from "@/components/site-mark";
import { Empty, ErrorNote, PageHeader, PageState } from "@/components/ui";
import { duration } from "@/lib/format";
import { providerName } from "@/lib/providers";
import type { Contest } from "@/lib/types";
import { useData } from "@/lib/use-data";

const stamp = (date: Date) => date.toISOString().replace(/[-:]|\.\d{3}/g, "");

/** A calendar file, so the reminder lives in whatever calendar the learner already uses. */
export function calendarFile(contest: Contest): string {
  const start = new Date(contest.starts_at);
  const end = new Date(start.getTime() + contest.minutes * 60_000);
  const safe = (text: string) => text.replace(/[\\;,]/g, (char) => `\\${char}`).replace(/\r?\n/g, " ");
  return [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//SkillLens//Contests//EN",
    "BEGIN:VEVENT",
    `UID:${stamp(start)}-${contest.site}@skilllens`,
    `DTSTAMP:${stamp(new Date())}`,
    `DTSTART:${stamp(start)}`,
    `DTEND:${stamp(end)}`,
    `SUMMARY:${safe(contest.name)}`,
    `URL:${contest.url}`,
    "BEGIN:VALARM",
    "TRIGGER:-PT30M",
    "ACTION:DISPLAY",
    `DESCRIPTION:${safe(contest.name)}`,
    "END:VALARM",
    "END:VEVENT",
    "END:VCALENDAR",
  ].join("\r\n");
}

function save(contest: Contest) {
  const url = URL.createObjectURL(new Blob([calendarFile(contest)], { type: "text/calendar" }));
  const link = Object.assign(document.createElement("a"), { href: url, download: "contest.ics" });
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function startsIn(ms: number): string {
  if (ms <= 0) return "Running now";
  const minutes = Math.round(ms / 60_000);
  if (minutes < 60) return `Starts in ${minutes} min`;
  const hours = Math.round(minutes / 60);
  return hours < 48 ? `Starts in ${hours} hours` : `In ${Math.round(hours / 24)} days`;
}

export function ContestsView() {
  const { data, error, reload } = useData<{ items: Contest[]; unavailable: string[] }>("/contests", {
    optional: true,
  });
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 30_000);
    return () => clearInterval(timer);
  }, []);
  if (!data) return <PageState error={error} onRetry={reload} />;

  const items = data.items.filter((item) => Date.parse(item.starts_at) + item.minutes * 60_000 > now);
  const next = items.find((item) => Date.parse(item.starts_at) > now);
  const days = new Map<string, Contest[]>();
  for (const item of items) {
    const key = new Date(item.starts_at).toLocaleDateString("en-IN", { weekday: "long", day: "numeric", month: "long" });
    days.set(key, [...(days.get(key) ?? []), item]);
  }

  return (
    <div>
      <PageHeader title="Contests">
        Live from Codeforces, LeetCode and CodeChef, in your own time zone. A contest is the
        closest thing to a real online test.
      </PageHeader>
      {data.unavailable.length ? (
        <div className="mb-5">
          <ErrorNote
            message={`${data.unavailable.map(providerName).join(" and ")} did not answer, so its contests are missing.`}
            onRetry={reload}
          />
        </div>
      ) : null}
      {next ? (
        <section className="night mb-8 flex flex-wrap items-center justify-between gap-x-10 gap-y-6 p-6 sm:p-8">
          <div className="min-w-0 flex-1 basis-72">
            <p className="flex items-center gap-2 text-sm text-muted">
              <SiteMark provider={next.site} className="h-6 w-6 !rounded !text-[10px]" />
              Next on {providerName(next.site)}
            </p>
            <h2 className="mt-2 text-3xl leading-tight">{next.name}</h2>
            <button type="button" className="btn mt-4 bg-white text-[#11131a] hover:bg-white/85" onClick={() => save(next)}>
              <CalendarPlus /> Remind me
            </button>
          </div>
          <Countdown to={next.starts_at} className="text-4xl sm:text-6xl" />
        </section>
      ) : null}
      {items.length ? null : <Empty title="No contests listed">Check again tomorrow.</Empty>}
      <div className="stagger grid gap-x-6 gap-y-7 xl:grid-cols-2">
        {[...days.entries()].map(([day, contests]) => (
          <section key={day}>
            <h2 className="mb-2 text-lg">{day}</h2>
            <ul className="card divide-y divide-line">
              {contests.map((item) => (
                <li key={item.site + item.name} className="flex flex-wrap items-center gap-x-4 gap-y-2 px-4 py-3.5">
                  <span className="w-20 font-mono text-sm tabular-nums">
                    {new Date(item.starts_at).toLocaleTimeString("en-IN", { hour: "numeric", minute: "2-digit" })}
                  </span>
                  <SiteMark provider={item.site} />
                  <span className="min-w-0 flex-1 basis-44">
                    <a href={item.url} target="_blank" rel="noopener noreferrer" className="flex items-center gap-1 font-medium hover:underline">
                      <span className="truncate">{item.name}</span>
                      <ArrowUpRight className="h-3.5 w-3.5 shrink-0 text-muted" aria-hidden="true" />
                    </a>
                    <span className="text-sm text-muted">
                      {duration(item.minutes)}. {startsIn(Date.parse(item.starts_at) - now)}
                    </span>
                  </span>
                  <button type="button" className="btn btn-secondary min-h-9" onClick={() => save(item)}>
                    <CalendarPlus /> Add to calendar
                  </button>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </div>
  );
}
