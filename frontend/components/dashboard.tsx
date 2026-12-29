"use client";

import { ArrowRight, CalendarClock, RefreshCcw } from "lucide-react";
import { motion } from "motion/react";
import dynamic from "next/dynamic";
import Link from "next/link";
import { useEffect, useState, type ReactNode } from "react";

import { Roundel } from "@/components/brand";
import { CityHero } from "@/components/city/city-hero";
import { GapCard } from "@/components/gaps";
import { Count, Flaps, Reveal } from "@/components/motion";
import { SmartLink, TaskCheck } from "@/components/plan-task";
import { Countdown } from "@/components/progress";
import { Radar } from "@/components/radar";
import { lastWeeks, Skyline } from "@/components/skyline";
import { SiteMark } from "@/components/site-mark";
import { TargetPicker } from "@/components/target-picker";
import { TrackLines } from "@/components/track-lines";
import { Badge, ErrorNote, PageState } from "@/components/ui";
import { api } from "@/lib/api";
import { actionHref, daysUntil, duration, plural } from "@/lib/format";
import { headline, PROVIDERS, providerName } from "@/lib/providers";
import type { Account, Contest, Dashboard, PlanTask } from "@/lib/types";
import { useData } from "@/lib/use-data";

const loading = () => <div className="h-52 animate-pulse rounded-lg bg-sunken" />;
const ScoreChart = dynamic(() => import("@/components/charts").then((m) => m.ScoreChart), { ssr: false, loading });
const RatingChart = dynamic(() => import("@/components/charts").then((m) => m.RatingChart), { ssr: false });

const STALE_MS = 12 * 60 * 60 * 1000;
const tried = new Set<string>();

/** Bring old site numbers up to date quietly, once per visit. */
function useFreshAccounts(accounts: Account[] | undefined, onDone: () => Promise<void>) {
  const [syncing, setSyncing] = useState(false);
  useEffect(() => {
    const stale = (accounts ?? []).filter(
      (account) =>
        !tried.has(account.provider) &&
        (!account.synced_at || Date.now() - Date.parse(account.synced_at) > STALE_MS),
    );
    if (!stale.length) return;
    stale.forEach((account) => tried.add(account.provider));
    setSyncing(true);
    void Promise.allSettled(
      stale.map((account) => api(`/me/accounts/${account.provider}/refresh`, { method: "POST" })),
    )
      .then(onDone)
      .finally(() => setSyncing(false));
  }, [accounts, onDone]);
  return syncing;
}

function Panel({
  title,
  link,
  children,
  className = "",
}: {
  title: string;
  link?: { href: string; label: string };
  children: ReactNode;
  className?: string;
}) {
  return (
    <section className={`card flex flex-col p-5 sm:p-6 ${className}`}>
      <div className="mb-3 flex items-baseline justify-between gap-3">
        <h2 className="text-xl">{title}</h2>
        {link ? (
          <Link href={link.href} className="shrink-0 text-sm text-muted hover:text-ink hover:underline">
            {link.label}
          </Link>
        ) : null}
      </div>
      {children}
    </section>
  );
}

/** The week so far: a lamp for each day, lit on the days something was solved. */
function WeekLamps({ data }: { data: Dashboard }) {
  const days = lastWeeks(data.activity, 1);
  const lit = days.filter((day) => day.total > 0).length;
  return (
    <div className="mb-5 mt-auto flex flex-wrap items-end justify-between gap-4 border-t border-line pt-5">
      <div className="flex gap-2 sm:gap-2.5" role="img" aria-label={`Active on ${plural(lit, "day")} this week`}>
        {["M", "T", "W", "T", "F", "S", "S"].map((name, index) => {
          const on = (days[index]?.total ?? 0) > 0;
          return (
            <span key={index} className="flex flex-col items-center gap-1.5 text-xs text-muted">
              <span
                className={`h-8 w-6 rounded-md sm:w-7 ${on ? "bg-[#ffd98a] shadow-[0_0_14px_rgb(255_200_100/0.45)]" : "bg-sunken"} ${
                  index === days.length - 1 ? "outline outline-2 outline-offset-2 outline-white/60" : ""
                }`}
              />
              {name}
            </span>
          );
        })}
      </div>
      <p className="text-sm text-muted">
        <span className="font-display text-2xl font-black text-white">
          {data.week_count}
          <span className="text-base text-muted">/{data.weekly_goal}</span>
        </span>{" "}
        done this week
      </p>
    </div>
  );
}

/** Today's tasks as a departure board: minutes on split flaps, then what and where. */
function Today({ data, onChange }: { data: Dashboard; onChange: (next: Dashboard) => void }) {
  const left = data.today.filter((task) => !task.done_at);
  const minutes = left.reduce((sum, task) => sum + task.minutes, 0);
  const done = data.today.length - left.length;
  const finished = data.today.length > 0 && !left.length;
  const notices = [
    data.active_assessment
      ? { href: "/mocks", icon: RefreshCcw, text: "You have a test in progress. Finish it" }
      : null,
    data.reviews_due
      ? { href: "/revision", icon: CalendarClock, text: `${plural(data.reviews_due, "item")} due for revision` }
      : null,
  ].filter((notice) => notice !== null);

  return (
    <section className="night flex flex-col p-5 sm:p-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-2xl">
          {data.has_plan ? (finished ? "Today is done" : "Today") : "Do these next"}
        </h2>
        {data.has_plan && data.today.length ? (
          <p className="flex items-center gap-2 text-sm text-muted">
            <Flaps text={String(minutes).padStart(3, "0")} className="text-lg" />
            min left
          </p>
        ) : null}
      </div>
      {data.today.length ? (
        <div className="mt-4 flex gap-1" role="img" aria-label={`${done} of ${data.today.length} done`}>
          {data.today.map((task) => (
            <span key={task.id} data-area={task.area} className="h-1.5 flex-1 overflow-hidden rounded-full bg-tone/25">
              <span
                className={`block h-full origin-left rounded-full bg-tone transition-transform duration-500 ${task.done_at ? "" : "scale-x-0"}`}
              />
            </span>
          ))}
        </div>
      ) : null}
      <div className="mt-3 flex flex-1 flex-col">
        {notices.map(({ href, icon: Icon, text }) => (
          <Link
            key={href}
            href={href}
            className="group mb-1 flex items-center gap-3 rounded-lg bg-[#ffcf6b] px-3 py-2.5 text-sm font-medium text-[#2a1d00] hover:bg-[#ffdc92]"
          >
            <Icon className="h-4 w-4" aria-hidden="true" />
            {text}
            <ArrowRight className="ml-auto h-4 w-4 transition-transform group-hover:translate-x-1" aria-hidden="true" />
          </Link>
        ))}
        {data.today.length ? (
          <ul className="divide-y divide-line">
            {data.today.map((task, index) => (
              <BoardRow
                key={task.id}
                task={task}
                order={index}
                onChange={(next) =>
                  onChange({
                    ...data,
                    today: data.today.map((item) => (item.id === next.id ? next : item)),
                  })
                }
              />
            ))}
          </ul>
        ) : (
          <>
            {data.has_plan ? (
              <p className="pb-1 text-sm text-muted">Rest day. If you want to get ahead:</p>
            ) : null}
            <NextActions data={data} count={4} />
          </>
        )}
        <WeekLamps data={data} />
        <Link href="/plan" className="btn self-start bg-white text-[#11131a] hover:bg-white/85">
          {data.has_plan ? "Open the full plan" : "Turn this into a daily plan"}
        </Link>
      </div>
    </section>
  );
}

function BoardRow({ task, order, onChange }: { task: PlanTask; order: number; onChange: (task: PlanTask) => void }) {
  const done = Boolean(task.done_at);
  return (
    <motion.li
      data-area={task.area}
      className="flex items-center gap-4 py-3.5"
      initial={{ opacity: 0, rotateX: -70 }}
      whileInView={{ opacity: 1, rotateX: 0 }}
      viewport={{ once: true }}
      transition={{ delay: 0.1 + order * 0.09, type: "spring", stiffness: 140, damping: 16 }}
      style={{ transformPerspective: 700, transformOrigin: "50% 0%" }}
    >
      <span className="flex shrink-0 flex-col items-center">
        <Flaps text={done ? "OK" : String(task.minutes).padStart(2, "0")} start={order * 2} className="text-xl" />
        <span className="mt-1 text-xs text-muted">{done ? "done" : "min"}</span>
      </span>
      <SmartLink href={task.href} className="group min-w-0 flex-1">
        <span className={`block font-medium leading-snug transition-colors group-hover:underline ${done ? "text-muted" : ""}`}>
          {task.title}
        </span>
        <span className="mt-0.5 line-clamp-2 text-sm text-muted">
          {done && task.auto_done ? "Ticked for you: you already did this" : task.detail}
        </span>
      </SmartLink>
      <Roundel area={task.area} size="sm" className="hidden sm:grid" />
      <TaskCheck task={task} onChange={onChange} />
    </motion.li>
  );
}

function NextActions({ data, count }: { data: Dashboard; count: number }) {
  return (
    <ul className="divide-y divide-line">
      {data.actions.slice(0, count).map((action) => (
        <li key={`${action.kind}-${action.title}`}>
          <Link href={actionHref(action)} className="group flex items-start gap-3 py-3.5">
            <Roundel area={action.dimension} className="transition-transform duration-300 group-hover:-rotate-12 group-hover:scale-110" />
            <span className="min-w-0 flex-1">
              <span className="block font-medium group-hover:underline">{action.title}</span>
              <span className="block text-sm text-muted">{action.why}</span>
            </span>
            <span className="shrink-0 text-sm text-muted">{duration(action.minutes)}</span>
          </Link>
        </li>
      ))}
    </ul>
  );
}

function PracticePanel({ data, syncing }: { data: Dashboard; syncing: boolean }) {
  const { totals } = data;
  const mix = [
    { label: "Easy", value: totals.easy, colour: "#8a6a3c" },
    { label: "Medium", value: totals.medium, colour: "#f2b450" },
    { label: "Hard", value: totals.hard, colour: "#ffe3a8" },
  ];
  const most = Math.max(1, ...mix.map((item) => item.value));
  return (
    <section className="night grid gap-x-10 gap-y-6 overflow-hidden p-5 sm:p-6 lg:grid-cols-[15rem_1fr] lg:items-end">
      <div>
        <h2 className="text-2xl">Practice on every site</h2>
        <p className="mt-5 font-display text-6xl font-black leading-none">
          <Count value={totals.solved} locale />
        </p>
        <p className="mt-1 text-sm text-muted">
          problems solved{syncing
            ? ", updating…"
            : totals.solved < totals.guide
              ? `, aim for ${totals.guide}`
              : `. You are past the ${totals.guide} we suggest`}
        </p>
        <ul className="mt-5 space-y-2.5">
          {mix.map((item, index) => (
            <li key={item.label} className="grid grid-cols-[3.6rem_1fr_2.4rem] items-center gap-2 text-sm">
              <span className="text-muted">{item.label}</span>
              <span className="h-2 overflow-hidden rounded-full bg-sunken" aria-hidden="true">
                <motion.span
                  className="block h-full rounded-full"
                  style={{ background: item.colour }}
                  initial={{ width: 0 }}
                  whileInView={{ width: `${(item.value / most) * 100}%` }}
                  viewport={{ once: true }}
                  transition={{ duration: 1, delay: 0.2 + index * 0.12, ease: [0.16, 1, 0.3, 1] }}
                />
              </span>
              <span className="text-right font-mono tabular-nums">{item.value}</span>
            </li>
          ))}
        </ul>
        <Link href="/sheet" className="group mt-5 inline-flex items-center gap-1.5 text-sm font-medium hover:underline">
          Open the problem sheet
          <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" aria-hidden="true" />
        </Link>
      </div>
      <div className="min-w-0">
        <Skyline activity={data.activity} />
        <p className="mt-1 text-sm text-muted">
          Active on {plural(totals.active_days_30, "day")} of the last 30. Longest streak{" "}
          {plural(totals.longest_streak, "day")}.
        </p>
      </div>
    </section>
  );
}

/** The gaps worth the most points. The first one gets the room it deserves. */
function HoldingBack({ data }: { data: Dashboard }) {
  const [first, ...rest] = data.gaps;
  if (!first) {
    return (
      <section className="card p-5 sm:p-6">
        <h2 className="text-2xl">What&apos;s holding you back</h2>
        <p className="mt-3 text-muted">Nothing stands out. You are at target.</p>
      </section>
    );
  }
  return (
    <section className="card flex flex-col overflow-hidden">
      <div className="flex items-baseline justify-between gap-3 px-5 pb-4 pt-5 sm:px-6 sm:pt-6">
        <h2 className="text-2xl">What&apos;s holding you back</h2>
        <Link href="/analysis" className="shrink-0 text-sm text-muted hover:text-ink hover:underline">
          {data.gaps.length > 4 ? `All ${data.gaps.length}` : "Details"}
        </Link>
      </div>
      <SmartLink
        href={first.href}
        className="group relative mx-3 block overflow-hidden rounded-xl bg-tone p-5 text-tone-on sm:mx-4"
        area={first.area}
      >
        <TrackLines />
        <span className="relative flex items-start gap-4">
          <span className="min-w-0 flex-1">
            <span className="block font-display text-xl font-extrabold leading-tight">{first.title}</span>
            <span className="mt-1 block text-sm">{first.why}</span>
          </span>
          {first.points >= 0.5 ? (
            <span className="shrink-0 text-right font-display text-4xl font-black leading-none">
              +<Count value={first.points} />
              <span className="mt-1 block font-sans text-xs font-medium">points</span>
            </span>
          ) : null}
        </span>
        <span className="relative mt-4 flex items-center gap-1.5 text-sm font-medium">
          {first.fix}
          <ArrowRight className="h-4 w-4 transition-transform duration-300 group-hover:translate-x-1.5" aria-hidden="true" />
        </span>
      </SmartLink>
      <ul className="mt-1 divide-y divide-line">
        {rest.slice(0, 3).map((gap) => (
          <GapCard key={gap.key} gap={gap} detailed />
        ))}
      </ul>
    </section>
  );
}

function Sites({ data }: { data: Dashboard }) {
  const connected = new Set(data.accounts.map((account) => account.provider));
  const missing = PROVIDERS.filter((provider) => !connected.has(provider.key));
  return (
    <Panel title="Your profiles" link={{ href: "/profiles", label: "Details" }}>
      <ul className="-mx-2 flex flex-1 flex-col justify-between">
        {data.accounts.map((account) => {
          const info = headline(account);
          const rating = data.ratings.find((line) => line.provider === account.provider);
          return (
            <li key={account.provider}>
              <Link
                href={`/profiles#${account.provider}`}
                className="row-link grid grid-cols-[auto_1fr_5rem_auto] items-center gap-3 rounded-lg px-2 py-2"
              >
                <SiteMark provider={account.provider} />
                <span className="min-w-0">
                  <span className="block text-sm font-medium">{providerName(account.provider)}</span>
                  <span className="block truncate text-xs text-muted">{info.detail || account.handle}</span>
                </span>
                <span aria-hidden="true">
                  {rating && rating.points.length > 1 ? (
                    <RatingChart points={rating.points.slice(-24)} height={34} bare />
                  ) : null}
                </span>
                <span className="text-right">
                  <span className="block font-display text-xl font-extrabold tabular-nums leading-none">
                    {info.value}
                  </span>
                  <span className="text-xs text-muted">{info.unit}</span>
                </span>
              </Link>
            </li>
          );
        })}
      </ul>
      {missing.length ? (
        <div className={data.accounts.length ? "mt-3 border-t border-line pt-4" : ""}>
          <p className="mb-2.5 text-sm text-muted">
            {data.accounts.length
              ? "Add the rest to complete the picture"
              : "Add a username and your solved problems count here. No password needed."}
          </p>
          <div className="flex flex-wrap gap-2">
            {missing.map((provider) => (
              <Link
                key={provider.key}
                href={`/profiles#${provider.key}`}
                className="btn btn-secondary min-h-9 px-2.5"
              >
                <SiteMark provider={provider.key} className="h-5 w-5 !rounded !text-[9px]" />
                {provider.name}
              </Link>
            ))}
          </div>
        </div>
      ) : null}
    </Panel>
  );
}

function ComingUp({ data }: { data: Dashboard }) {
  const contests = useData<{ items: Contest[] }>("/contests", { optional: true });
  const rows = [
    ...data.upcoming.map((item) => ({
      key: item.id,
      at: item.next_date!,
      title: `${item.company}: ${item.next_step || item.role}`,
      href: "/applications",
      kind: "Application",
    })),
    ...(contests.data?.items ?? []).slice(0, 5).map((item) => ({
      key: item.url + item.starts_at,
      at: item.starts_at,
      title: item.name,
      href: "/contests",
      kind: providerName(item.site),
    })),
  ].sort((a, b) => Date.parse(a.at) - Date.parse(b.at));
  // Applications only have a day, so the clock counts to the next thing with a time.
  const next = rows.find((row) => row.at.length > 10 && Date.parse(row.at) > Date.now());
  const rest = rows.filter((row) => row !== next).slice(0, 4);
  return (
    <Panel title="Coming up" link={{ href: "/contests", label: "Calendar" }}>
      {next ? (
        <Link href={next.href} className="night group mb-2 flex flex-wrap items-center justify-between gap-4 p-4">
          <span className="min-w-0 flex-1 basis-40">
            <span className="block text-sm text-muted">Next on {next.kind}</span>
            <span className="line-clamp-2 font-medium leading-snug group-hover:underline">{next.title}</span>
          </span>
          <Countdown to={next.at} />
        </Link>
      ) : null}
      {rows.length ? (
        <ul className="divide-y divide-line">
          {rest.map((row) => (
            <li key={row.key}>
              <Link href={row.href} className="group flex items-center gap-3 py-2.5 text-sm">
                <span className="min-w-0 flex-1">
                  <span className="block truncate font-medium group-hover:underline">{row.title}</span>
                  <span className="text-muted">{row.kind}</span>
                </span>
                <Badge tone={row.kind === "Application" ? "warn" : "neutral"}>
                  {daysUntil(row.at.length === 10 ? row.at : localDay(row.at))}
                </Badge>
              </Link>
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-sm text-muted">
          {contests.data ? "Nothing in the next few days." : "Looking up contests…"}
        </p>
      )}
    </Panel>
  );
}

const localDay = (value: string) => {
  const date = new Date(value);
  return [date.getFullYear(), date.getMonth() + 1, date.getDate()]
    .map((part) => String(part).padStart(2, "0"))
    .join("-");
};

/** Without a target there are no gaps to show, only ways to start filling the map. */
function FirstSteps({ connected }: { connected: boolean }) {
  const steps = [
    {
      area: "profile",
      title: connected ? "Connect another profile" : "Connect LeetCode, GitHub or another site",
      text: "What you already solved there becomes your first estimate, topic by topic.",
      href: "/profiles",
    },
    {
      area: "all",
      title: "Answer 20 questions",
      text: "No clock. It measures DSA, core CS and aptitude, and explains every answer.",
      href: "/mocks",
    },
  ];
  return (
    <section className="card mt-5 p-5">
      <h2 className="text-lg">Two ways to fill in your map</h2>
      <ul className="mt-2 divide-y divide-line">
        {steps.map((step) => (
          <li key={step.href}>
            <Link href={step.href} className="group flex items-center gap-4 py-3.5">
              <Roundel area={step.area} />
              <span className="min-w-0 flex-1">
                <span className="block font-medium group-hover:underline">{step.title}</span>
                <span className="block text-sm text-muted">{step.text}</span>
              </span>
              <ArrowRight className="h-4 w-4 text-muted" aria-hidden="true" />
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}

export function DashboardView() {
  const { data, error, reload, setData } = useData<Dashboard>("/me/dashboard");
  const syncing = useFreshAccounts(data?.accounts, reload);
  if (!data) return <PageState error={error} onRetry={reload} />;

  return (
    <>
      <ErrorNote message={error} onRetry={reload} />
      <CityHero data={data} />

      {data.target ? null : (
        <section className="mt-6">
          <h2 className="mb-3 text-xl">What are you aiming for?</h2>
          <TargetPicker current={null} onChange={reload} />
        </section>
      )}

      {data.target ? (
        <div className="mt-5 grid gap-5 lg:grid-cols-2">
          <Today data={data} onChange={setData} />
          <HoldingBack data={data} />
        </div>
      ) : (
        <FirstSteps connected={data.accounts.length > 0} />
      )}

      <Reveal className="mt-5">
        <PracticePanel data={data} syncing={syncing} />
      </Reveal>
      <div className="mt-5 grid gap-5 lg:grid-cols-[1fr_1.35fr]">
        <Reveal className="grid">
          <Panel title="You against the target" link={{ href: "/companies", label: "By company" }}>
            <Radar lines={data.lines} />
          </Panel>
        </Reveal>
        <Reveal className="grid" delay={0.08}>
          <Panel title="Your score over time">
            <div className="relative min-h-[18rem] flex-1">
              <div className="absolute inset-0">
                <ScoreChart points={data.history} height="100%" />
              </div>
            </div>
          </Panel>
        </Reveal>
      </div>
      <div className="mt-5 grid gap-5 lg:grid-cols-[1.35fr_1fr]">
        <Reveal className="grid">
          <Sites data={data} />
        </Reveal>
        <Reveal className="grid" delay={0.08}>
          <ComingUp data={data} />
        </Reveal>
      </div>
    </>
  );
}
