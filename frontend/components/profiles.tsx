"use client";

import { ArrowUpRight, RefreshCw } from "lucide-react";
import { motion } from "motion/react";
import dynamic from "next/dynamic";
import { useEffect, useState, type FormEvent, type ReactNode } from "react";
import { toast } from "sonner";

import { Count } from "@/components/motion";
import { SiteMark } from "@/components/site-mark";
import { Skyline } from "@/components/skyline";
import { Badge, ErrorNote, Field, PageHeader, PageState, Section } from "@/components/ui";
import { api } from "@/lib/api";
import { plural, shortDate } from "@/lib/format";
import { headline, PROVIDERS } from "@/lib/providers";
import type { Account, Dashboard, Skill } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

const RatingChart = dynamic(() => import("@/components/charts").then((m) => m.RatingChart), { ssr: false });
const DifficultyBar = dynamic(() => import("@/components/charts").then((m) => m.DifficultyBar), { ssr: false });

type Site = (typeof PROVIDERS)[number];

function Bars({ title, rows, total }: { title: string; rows: [string, number][]; total?: number }) {
  if (!rows.length) return null;
  const most = Math.max(...rows.map(([, value]) => value));
  return (
    <div>
      <h3 className="mb-2.5 text-base">{title}</h3>
      <ul className="space-y-2 text-sm">
        {rows.map(([name, value]) => (
          <li key={name} className="grid grid-cols-[10rem_1fr_2.5rem] items-center gap-3">
            <span className="truncate">{name}</span>
            <motion.span
              className="h-2.5 rounded-full bg-ink"
              initial={{ width: 0 }}
              whileInView={{ width: `${Math.max(2, (value / most) * 100)}%` }}
              viewport={{ once: true }}
              transition={{ duration: 0.9, ease: [0.16, 1, 0.3, 1] }}
              aria-hidden="true"
            />
            <span className="text-right font-mono tabular-nums text-muted">
              {total ? `${Math.round((value / total) * 100)}%` : value}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function ConnectForm({ site, account, onDone }: { site: Site; account?: Account; onDone: () => Promise<void> }) {
  const { busy, error, run } = useAction();
  const [typed, setTyped] = useState(false);
  const path = `/me/accounts/${site.key}`;

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const number = (name: string) => {
      const value = String(form.get(name) ?? "");
      return value ? Number(value) : null;
    };
    void run(async () => {
      await api(path, {
        method: "PUT",
        body: { handle: String(form.get("handle")).trim(), rating: number("rating"), solved: number("solved") },
      });
      await onDone();
      toast(`${site.name} is connected`);
    });
  }

  return (
    <form onSubmit={submit} className="space-y-3">
      <div className="flex flex-wrap items-end gap-2">
        <div className="min-w-0 flex-1 basis-44">
          <Field label="Username or profile link">
            <input
              name="handle"
              className="input"
              required
              maxLength={200}
              autoCapitalize="none"
              spellCheck={false}
              placeholder={site.placeholder}
              defaultValue={account?.handle}
            />
          </Field>
        </div>
        {typed ? (
          <>
            <div className="w-24">
              <Field label="Rating">
                <input name="rating" type="number" min={0} max={5000} className="input" />
              </Field>
            </div>
            <div className="w-24">
              <Field label="Solved">
                <input name="solved" type="number" min={0} max={20000} className="input" />
              </Field>
            </div>
          </>
        ) : null}
        <button className="btn btn-primary" disabled={busy}>
          {busy ? "Checking…" : account ? "Save" : "Connect"}
        </button>
      </div>
      <ErrorNote message={error} />
      {error && !typed && site.key !== "github" ? (
        <button type="button" className="link text-sm" onClick={() => setTyped(true)}>
          Enter the numbers yourself instead
        </button>
      ) : null}
    </form>
  );
}

function Fact({ value, label }: { value: ReactNode; label: string }) {
  return (
    <div>
      <p className="font-display text-3xl font-black tabular-nums leading-tight">{typeof value === "number" ? <Count value={value} /> : value}</p>
      <p className="text-sm text-muted">{label}</p>
    </div>
  );
}

function SiteCard({ site, account, guide, skills, onChange }: { site: Site; account: Account; guide?: number | null; skills: Map<string, string>; onChange: () => Promise<void> }) {
  const [editing, setEditing] = useState(false);
  const { busy, error, run } = useAction();
  const { stats } = account;
  const path = `/me/accounts/${site.key}`;
  const info = headline(account);
  const facts: [ReactNode, string][] = [[info.value, info.unit]];
  if (stats.rating && stats.solved !== undefined) facts.push([stats.solved.toLocaleString("en-IN"), "solved"]);
  if (stats.max_rating && stats.max_rating !== stats.rating) facts.push([stats.max_rating, "best rating"]);
  if (stats.contests) facts.push([stats.contests, "contests"]);
  if (stats.top_percent) facts.push([`${stats.top_percent}%`, "top of all users"]);
  if (stats.stars) facts.push([stats.stars.toLocaleString("en-IN"), "stars"]);
  if (stats.followers) facts.push([stats.followers.toLocaleString("en-IN"), "followers"]);
  if (stats.active_repos_90d !== undefined) facts.push([stats.active_repos_90d, "active repos, 90 days"]);
  if (stats.coding_score) facts.push([stats.coding_score, "coding score"]);
  if (stats.institute_rank) facts.push([stats.institute_rank, "institute rank"]);
  if (stats.streak) facts.push([stats.streak, "day streak"]);

  const topics = Object.entries(stats.topics ?? {})
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map(([slug, value]): [string, number] => [skills.get(slug) ?? slug, value]);
  const languages = Object.entries(stats.language_counts ?? {});
  const badges = (stats.badges ?? []).filter((badge) => typeof badge !== "string");

  return (
    <article id={site.key} className="card scroll-mt-20 p-5 sm:p-6">
      <header className="flex flex-wrap items-center gap-3">
        <SiteMark provider={site.key} className="h-11 w-11 !text-base" />
        <div className="min-w-0 flex-1">
          <h2 className="text-xl">{site.name}</h2>
          <p className="flex flex-wrap items-center gap-x-2 text-sm text-muted">
            <a href={account.url} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-0.5 hover:text-ink hover:underline">
              {account.handle}
              <ArrowUpRight className="h-3.5 w-3.5" aria-hidden="true" />
            </a>
            {stats.rank ? <Badge>{stats.rank}</Badge> : null}
            {account.synced_at ? `Updated ${shortDate(account.synced_at)}` : null}
            {stats.manual ? <Badge tone="warn">Typed in</Badge> : null}
          </p>
        </div>
        <button
          type="button"
          className="btn btn-quiet"
          disabled={busy}
          aria-label={`Refresh ${site.name}`}
          onClick={() =>
            void run(async () => {
              await api(`${path}/refresh`, { method: "POST" });
              await onChange();
            })
          }
        >
          <RefreshCw className={busy ? "animate-spin" : ""} />
        </button>
        <button type="button" className="btn btn-quiet" aria-expanded={editing} onClick={() => setEditing(!editing)}>
          {editing ? "Cancel" : "Edit"}
          <span className="sr-only"> {site.name}</span>
        </button>
      </header>
      {editing ? (
        <div className="mt-4 rounded-lg bg-sunken p-4">
          <ConnectForm
            site={site}
            account={account}
            onDone={async () => {
              await onChange();
              setEditing(false);
            }}
          />
          <button
            type="button"
            className="btn btn-danger mt-3"
            disabled={busy}
            onClick={() =>
              void run(async () => {
                await api(path, { method: "DELETE" });
                await onChange();
              })
            }
          >
            Disconnect
          </button>
        </div>
      ) : null}
      {error ? (
        <div className="mt-3">
          <ErrorNote message={error} />
        </div>
      ) : null}

      <div className="mt-5 flex flex-wrap gap-x-9 gap-y-3">
        {facts.map(([value, label]) => (
          <Fact key={label} value={value} label={label} />
        ))}
      </div>

      <div className="-mb-7 mt-6 gap-10 lg:columns-2 [&>div]:mb-7 [&>div]:break-inside-avoid">
        {(stats.rating_history?.length ?? 0) > 1 ? (
          <div className="min-w-0">
            <h3 className="mb-1 text-base">Rating</h3>
            <RatingChart points={stats.rating_history!} guide={guide} />
          </div>
        ) : null}
        {stats.easy !== undefined ? (
          <div>
            <h3 className="mb-3 text-base">By difficulty</h3>
            <DifficultyBar easy={stats.easy} medium={stats.medium ?? 0} hard={stats.hard ?? 0} />
          </div>
        ) : null}
        <Bars title="By topic" rows={topics} />
        <Bars title="Languages" rows={languages} total={languages.reduce((sum, [, value]) => sum + value, 0)} />
        {badges.length ? (
          <div>
            <h3 className="mb-2.5 text-base">Badges</h3>
            <ul className="flex flex-wrap gap-2">
              {badges.slice(0, 10).map((badge) => (
                <li key={badge.name} className="rounded-lg bg-sunken px-3 py-1.5 text-sm">
                  {badge.name} <span className="text-muted">{plural(badge.stars, "star")}</span>
                </li>
              ))}
            </ul>
          </div>
        ) : null}
        {stats.recent?.length ? (
          <div className="min-w-0">
            <h3 className="mb-2 text-base">Last solved</h3>
            <ul className="text-sm">
              {stats.recent.slice(0, 6).map((item) => (
                <li key={`${item.title}-${item.day}`} className="flex justify-between gap-3 border-b border-line py-1.5 last:border-0">
                  <a href={item.url} target="_blank" rel="noopener noreferrer" className="truncate hover:underline">
                    {item.title}
                  </a>
                  {item.day ? <span className="shrink-0 text-muted">{shortDate(item.day)}</span> : null}
                </li>
              ))}
            </ul>
          </div>
        ) : null}
        {stats.top_repos?.length ? (
          <div className="min-w-0">
            <h3 className="mb-2 text-base">Top repositories</h3>
            <ul className="text-sm">
              {stats.top_repos.slice(0, 5).map((repo) => (
                <li key={repo.url} className="border-b border-line py-1.5 last:border-0">
                  <a href={repo.url} target="_blank" rel="noopener noreferrer" className="font-medium hover:underline">
                    {repo.name}
                  </a>
                  <span className="ml-2 text-muted">{repo.language}</span>
                </li>
              ))}
            </ul>
          </div>
        ) : null}
      </div>
    </article>
  );
}

export function ProfilesView() {
  const { data, error, reload } = useData<Dashboard>("/me/dashboard");
  const skills = useData<Skill[]>("/skills", { optional: true });
  const all = useAction();
  const ready = Boolean(data);
  // The cards load after the page, so a link such as /profiles#github needs a second look.
  useEffect(() => {
    if (ready && window.location.hash) {
      document.getElementById(window.location.hash.slice(1))?.scrollIntoView();
    }
  }, [ready]);
  if (!data) return <PageState error={error} onRetry={reload} />;

  const names = new Map(skills.data?.map((skill) => [skill.slug, skill.name]));
  const connected = PROVIDERS.flatMap((site) => {
    const account = data.accounts.find((item) => item.provider === site.key);
    return account ? [{ site, account }] : [];
  });
  const missing = PROVIDERS.filter((site) => !data.accounts.some((item) => item.provider === site.key));

  return (
    <div className="space-y-10">
      <PageHeader
        title="Coding profiles"
        action={
          connected.length ? (
            <button
              type="button"
              className="btn btn-secondary"
              disabled={all.busy}
              onClick={() =>
                void all.run(async () => {
                  const results = await Promise.allSettled(
                    connected.map(({ site }) => api(`/me/accounts/${site.key}/refresh`, { method: "POST" })),
                  );
                  await reload();
                  const failed = connected.filter((_, index) => results[index].status === "rejected");
                  if (failed.length) toast.error(`${failed.map(({ site }) => site.name).join(", ")} did not answer`);
                  else toast("Everything is up to date");
                })
              }
            >
              <RefreshCw className={all.busy ? "animate-spin" : ""} /> Refresh all
            </button>
          ) : null
        }
      >
        All six sites on one page. Only public numbers are read, and you never give a password.
      </PageHeader>
      <ErrorNote message={error} onRetry={reload} />

      {connected.length ? (
        <section className="night p-5 sm:p-7">
          <h2 className="text-2xl">Everything you did, everywhere</h2>
          <Skyline activity={data.activity} weeks={40} />
        </section>
      ) : null}

      <div className="space-y-5">
        {connected.map(({ site, account }) => (
          <SiteCard
            key={site.key}
            site={site}
            account={account}
            guide={data.ratings.find((line) => line.provider === site.key)?.guide}
            skills={names}
            onChange={reload}
          />
        ))}
      </div>

      {missing.length ? (
        <Section title={connected.length ? "Add another" : "Connect your first profile"}>
          <ul className="grid gap-4 md:grid-cols-2">
            {missing.map((site) => (
              <li key={site.key} id={site.key} className="card scroll-mt-20 p-5 target:border-ink target:ring-1 target:ring-ink">
                <div className="mb-4 flex items-center gap-3">
                  <SiteMark provider={site.key} />
                  <div>
                    <h3 className="text-lg leading-tight">{site.name}</h3>
                    <p className="text-sm text-muted">{site.gives}</p>
                  </div>
                </div>
                <ConnectForm site={site} onDone={reload} />
              </li>
            ))}
          </ul>
        </Section>
      ) : null}
    </div>
  );
}
