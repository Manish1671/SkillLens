"use client";

import { ArrowUpRight, ChevronDown, NotebookPen, Search } from "lucide-react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useMemo, useState } from "react";
import { toast } from "sonner";

import { celebrate, Count } from "@/components/motion";
import { Journey } from "@/components/progress";
import { DifficultyBadge, Empty, ErrorNote, Meter, PageHeader, PageState, Stop } from "@/components/ui";
import { api } from "@/lib/api";
import type { Difficulty, SheetRow, SheetStatus } from "@/lib/types";
import { useData } from "@/lib/use-data";

const NEXT: { value: SheetStatus; label: string }[] = [
  { value: "todo", label: "To do" },
  { value: "solved", label: "Solved" },
  { value: "revise", label: "Revise" },
];

function Row({ row, onSave }: { row: SheetRow; onSave: (row: SheetRow) => void }) {
  const [open, setOpen] = useState(false);
  const [note, setNote] = useState(row.note);
  return (
    <li className="px-4 py-2.5 sm:px-5">
      <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
        <button
          type="button"
          aria-label={row.status === "todo" ? `Mark ${row.title} solved` : `Mark ${row.title} not done`}
          onClick={(event) => {
            if (row.status === "todo") celebrate(event.currentTarget);
            onSave({ ...row, status: row.status === "todo" ? "solved" : "todo" });
          }}
          className="-m-2 rounded-full p-2 transition-transform hover:bg-sunken active:scale-75"
        >
          <Stop state={row.status === "todo" ? "open" : row.status === "solved" ? "done" : "started"} />
        </button>
        <Link
          href={`/practice/${row.practice_slug}`}
          className="min-w-0 flex-1 basis-48 truncate font-medium hover:underline"
        >
          {row.title}
        </Link>
        <span className="ml-9 flex items-center gap-2 sm:ml-0">
          <a
            href={row.url}
            target="_blank"
            rel="noopener noreferrer"
            aria-label={`${row.title} on LeetCode`}
            title="Also on LeetCode"
            className="btn min-h-9 px-2 text-muted hover:bg-sunken"
          >
            <ArrowUpRight />
          </a>
          <DifficultyBadge value={row.difficulty} />
          <select
            aria-label={`Status of ${row.title}`}
            className="input min-h-9 w-28 py-1"
            value={row.status}
            onChange={(event) => onSave({ ...row, status: event.target.value as SheetStatus })}
          >
            {NEXT.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
          <button
            type="button"
            aria-expanded={open}
            aria-label={`Notes on ${row.title}`}
            onClick={() => setOpen(!open)}
            className={`btn min-h-9 px-2.5 ${row.note ? "text-ink" : "text-muted"} hover:bg-sunken`}
          >
            <NotebookPen fill={row.note ? "currentColor" : "none"} fillOpacity={0.15} />
          </button>
        </span>
      </div>
      {open ? (
        <form
          className="mt-2 pb-2 pl-8"
          onSubmit={(event) => {
            event.preventDefault();
            onSave({ ...row, note });
            setOpen(false);
          }}
        >
          <textarea
            className="input min-h-20"
            maxLength={4000}
            autoFocus
            aria-label={`Notes on ${row.title}`}
            placeholder="The trick, in one line you will understand in two months"
            value={note}
            onChange={(event) => setNote(event.target.value)}
          />
          <button className="btn btn-secondary mt-2 min-h-9">Save note</button>
        </form>
      ) : row.note ? (
        <p className="whitespace-pre-line pb-1 pl-8 text-sm text-muted">{row.note}</p>
      ) : null}
    </li>
  );
}

export function SheetView() {
  const { data, error, reload, setData } = useData<{ items: SheetRow[] }>("/me/sheet");
  const asked = useSearchParams().get("difficulty");
  const [query, setQuery] = useState("");
  const [difficulty, setDifficulty] = useState<Difficulty | "any">(
    asked === "easy" || asked === "medium" || asked === "hard" ? asked : "any",
  );
  const [status, setStatus] = useState<SheetStatus | "any">("any");
  const [closed, setClosed] = useState<Set<string>>(new Set());

  const groups = useMemo(() => {
    const text = query.trim().toLowerCase();
    const map = new Map<string, { name: string; all: SheetRow[]; shown: SheetRow[] }>();
    for (const row of data?.items ?? []) {
      const group = map.get(row.skill_slug) ?? { name: row.skill_name, all: [], shown: [] };
      group.all.push(row);
      if (
        (difficulty === "any" || row.difficulty === difficulty) &&
        (status === "any" || row.status === status) &&
        (!text || `${row.title} ${row.skill_name} ${row.note}`.toLowerCase().includes(text))
      ) {
        group.shown.push(row);
      }
      map.set(row.skill_slug, group);
    }
    return [...map.entries()].filter(([, group]) => group.shown.length);
  }, [data, query, difficulty, status]);

  if (!data) return <PageState error={error} onRetry={reload} />;
  const done = data.items.filter((row) => row.status !== "todo").length;

  function save(next: SheetRow) {
    const before = data!;
    // Show the change at once, and put it back if the save fails.
    setData({ items: before.items.map((row) => (row.slug === next.slug ? next : row)) });
    api<SheetRow>(`/me/sheet/${next.slug}`, {
      method: "PUT",
      body: { status: next.status, note: next.note },
    }).then(
      () => {
        if (next.status === "revise") toast("It will come up in revision tomorrow");
      },
      (cause: Error) => {
        void reload();
        toast.error(cause.message);
      },
    );
  }

  return (
    <>
      <PageHeader title="Problem sheet" area="dsa">
        {data.items.length} well-known problems that cover the patterns companies ask, in learning
        order. Solve them here and they tick themselves. If you connect LeetCode, your recent solves
        there count too.
      </PageHeader>
      <div className="card mb-6 p-5">
        <div className="mb-3 flex items-baseline justify-between">
          <span className="font-display text-4xl font-black leading-none">
            <Count value={done} /> <span className="text-xl text-muted">of {data.items.length}</span>
          </span>
          <span className="text-sm text-muted">{Math.round((done / data.items.length) * 100)}% done</span>
        </div>
        <Journey share={done / data.items.length} label="Problem sheet" area="dsa" />
      </div>
      <ErrorNote message={error} onRetry={reload} />
      <div className="mb-6 grid grid-cols-2 gap-3 sm:grid-cols-[1fr_auto_auto]">
        <span className="relative col-span-2 block sm:col-span-1">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" aria-hidden="true" />
          <input
            type="search"
            className="input pl-9"
            placeholder="Search problems, topics and your notes"
            aria-label="Search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
        </span>
        <select className="input" aria-label="Difficulty" value={difficulty} onChange={(event) => setDifficulty(event.target.value as Difficulty | "any")}>
          <option value="any">Any difficulty</option>
          <option value="easy">Easy</option>
          <option value="medium">Medium</option>
          <option value="hard">Hard</option>
        </select>
        <select className="input" aria-label="Status" value={status} onChange={(event) => setStatus(event.target.value as SheetStatus | "any")}>
          <option value="any">Any status</option>
          {NEXT.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      </div>

      {groups.length ? null : <Empty title="Nothing matches">Try a different search or remove a filter.</Empty>}
      <div className="stagger space-y-4">
        {groups.map(([slug, group]) => {
          const solved = group.all.filter((row) => row.status !== "todo").length;
          const open = !closed.has(slug);
          return (
            <section key={slug} data-area="dsa" className="card overflow-hidden">
              <div className="flex items-center gap-4 px-4 py-3 sm:px-5">
                <button
                  type="button"
                  aria-expanded={open}
                  onClick={() => {
                    const next = new Set(closed);
                    if (open) next.add(slug);
                    else next.delete(slug);
                    setClosed(next);
                  }}
                  className="flex flex-1 items-center gap-3 text-left"
                >
                  <ChevronDown className={`h-5 w-5 text-muted transition-transform ${open ? "" : "-rotate-90"}`} aria-hidden="true" />
                  <h2 className="text-base">{group.name}</h2>
                </button>
                <span className="hidden w-32 sm:block">
                  <Meter score={solved / group.all.length} label={group.name} />
                </span>
                <span className="w-12 text-right font-mono text-sm tabular-nums text-muted">
                  {solved}/{group.all.length}
                </span>
                <Link href={`/skills/${slug}`} className="btn btn-quiet min-h-8 text-sm">
                  Lesson
                </Link>
              </div>
              {open ? (
                <ul className="divide-y divide-line border-t border-line">
                  {group.shown.map((row) => (
                    <Row key={row.slug} row={row} onSave={save} />
                  ))}
                </ul>
              ) : null}
            </section>
          );
        })}
      </div>
    </>
  );
}
