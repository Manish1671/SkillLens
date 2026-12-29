"use client";

import { Check, Plus, Timer } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { toast } from "sonner";

import { Ring } from "@/components/progress";
import { Badge, ErrorNote, Meter, PageHeader, PageState, Segmented } from "@/components/ui";
import { api } from "@/lib/api";
import type { ApplicationFields, Company } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

function Detail({ company, onTracked }: { company: Company; onTracked: () => void }) {
  const { busy, error, run } = useAction();
  const skills = [...company.skills].sort(
    (a, b) => b.weight * (1 - (b.score ?? 0)) - a.weight * (1 - (a.score ?? 0)),
  );
  function track() {
    void run(async () => {
      await api("/me/applications", {
        method: "POST",
        body: {
          company: company.name,
          role: "Software Engineer",
          status: "wishlist",
          next_step: "",
          next_date: null,
          link: "",
          package: "",
          notes: "",
          rounds: [],
        } satisfies ApplicationFields,
      });
      onTracked();
      toast(`${company.name} is on your wishlist`);
    });
  }
  return (
    <article className="card animate-rise p-5 sm:p-7">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h2 className="text-3xl">{company.name}</h2>
          <p className="mt-1 max-w-lg text-muted">{company.summary}</p>
        </div>
        {company.tracked ? (
          <Link href="/applications" className="btn btn-secondary">
            <Check /> Tracking
          </Link>
        ) : (
          <button type="button" className="btn btn-primary" disabled={busy} onClick={track}>
            <Plus /> Track it
          </button>
        )}
      </div>
      <ErrorNote message={error} />

      <div className="mt-6 flex flex-wrap items-center gap-6 rounded-2xl bg-sunken p-5">
        <Ring value={company.fit} label={`Your preparation for ${company.name}`} />
        <div>
          <p className="font-display text-xl font-extrabold leading-tight">Your preparation for {company.name}</p>
          <p className="mt-1 text-sm text-muted">
            {company.measured} of {company.total} topics measured. Unmeasured ones count as zero.
          </p>
        </div>
      </div>

      <h3 className="mb-3 mt-8 text-lg">The rounds</h3>
      <ol className="stagger">
        {company.rounds.map((round, index) => (
          <li key={round.name} className="relative flex gap-4 pb-5 last:pb-0">
            {index < company.rounds.length - 1 ? (
              <span className="absolute bottom-0 left-[11px] top-5 w-[3px] bg-line" aria-hidden="true" />
            ) : null}
            <span className="relative mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full border-[3px] border-ink bg-surface font-mono text-[11px] font-medium">
              {index + 1}
            </span>
            <span>
              <span className="block font-medium">{round.name}</span>
              <span className="text-sm text-muted">{round.detail}</span>
            </span>
          </li>
        ))}
      </ol>

      <Link href={`/mocks?test=company-${company.slug}`} className="btn btn-secondary mt-6">
        <Timer /> Practise the online round
      </Link>

      <h3 className="mb-3 mt-8 text-lg">What to work on first</h3>
      <ul className="grid gap-x-8 gap-y-1 sm:grid-cols-2">
        {skills.map((skill) => (
          <li key={skill.key}>
            <Link href={skill.href} className="row-link -mx-2 block rounded-lg px-2 py-2">
              <span className="mb-1.5 flex items-center justify-between gap-3 text-sm">
                <span className="font-medium">
                  {skill.name}
                  {skill.weight >= 3 ? <span className="ml-2 text-xs font-normal text-muted">Asked most</span> : null}
                </span>
                <span className="font-mono tabular-nums text-muted">
                  {skill.score === null ? "–" : `${skill.estimated ? "~" : ""}${Math.round(skill.score * 100)}`}
                </span>
              </span>
              <Meter score={skill.score} label={skill.name} area={skill.area} estimated={skill.estimated} />
            </Link>
          </li>
        ))}
      </ul>

      <h3 className="mb-2 mt-8 text-lg">Worth knowing</h3>
      <ul className="list-disc space-y-1.5 pl-5">
        {company.tips.map((tip) => (
          <li key={tip}>{tip}</li>
        ))}
      </ul>
    </article>
  );
}

export function CompaniesView() {
  const { data, error, reload } = useData<{ note: string; items: Company[] }>("/me/companies");
  const [kind, setKind] = useState("All");
  const [open, setOpen] = useState<string | null>(null);
  if (!data) return <PageState error={error} onRetry={reload} />;
  const kinds = ["All", ...new Set(data.items.map((item) => item.kind))];
  const shown = data.items
    .filter((item) => kind === "All" || item.kind === kind)
    .sort((a, b) => b.fit - a.fit);
  const current = shown.find((item) => item.slug === open) ?? shown[0];

  function choose(slug: string) {
    setOpen(slug);
    // On a phone the detail sits below the list.
    if (window.innerWidth < 1024) {
      requestAnimationFrame(() => document.getElementById("company")?.scrollIntoView({ block: "start" }));
    }
  }

  return (
    <>
      <PageHeader
        title="Companies"
        action={
          <Segmented label="Kind of company" value={kind} options={kinds.map((value) => ({ value, label: value }))} onChange={setKind} />
        }
      >
        How each one hires, how ready you are for it, and what to work on first.
      </PageHeader>
      <ErrorNote message={error} onRetry={reload} />
      <div className="grid items-start gap-6 lg:grid-cols-[20rem_1fr]">
        <ul className="card divide-y divide-line overflow-hidden lg:sticky lg:top-6 lg:max-h-[calc(100dvh-3rem)] lg:overflow-y-auto">
          {shown.map((item) => (
            <li key={item.slug}>
              <button
                type="button"
                aria-current={item.slug === current.slug ? "true" : undefined}
                onClick={() => choose(item.slug)}
                className={`row-link flex w-full items-center gap-3 px-4 py-3 text-left ${item.slug === current.slug ? "bg-sunken" : ""}`}
              >
                <span className="min-w-0 flex-1">
                  <span className="flex items-center gap-2 font-medium">
                    {item.name}
                    {item.tracked ? <Badge tone="good">Tracking</Badge> : null}
                  </span>
                  <span className="text-sm text-muted">{item.kind}</span>
                </span>
                <span className="w-16">
                  <span className="block text-right font-mono text-sm tabular-nums">{item.fit}%</span>
                  <span className="mt-1 block h-1.5 overflow-hidden rounded-full bg-line">
                    <span className="block h-full rounded-full bg-ink" style={{ width: `${item.fit}%` }} />
                  </span>
                </span>
              </button>
            </li>
          ))}
        </ul>
        <div id="company" className="scroll-mt-16">
          <Detail key={current.slug} company={current} onTracked={() => void reload()} />
        </div>
      </div>
      <p className="mt-6 text-sm text-muted">{data.note}</p>
    </>
  );
}
