"use client";

import { ArrowRight, Search } from "lucide-react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useMemo, useState } from "react";

import { Roundel } from "@/components/brand";
import { Count } from "@/components/motion";
import { Journey } from "@/components/progress";
import { Badge, DifficultyBadge, Empty, ErrorNote, PageHeader, PageState, Segmented, Stop } from "@/components/ui";
import { listAll } from "@/lib/api";
import { DIFFICULTY } from "@/lib/format";
import { mainSkill, places, suggest, type Suggestion } from "@/lib/suggest";
import type { Analysis, Difficulty, ProblemItem, ProblemList } from "@/lib/types";
import { useData } from "@/lib/use-data";

type Status = "any" | "todo" | "retry" | "solved";

const STATUS: Record<Status, (item: ProblemItem) => boolean> = {
  any: () => true,
  todo: (item) => !item.learner_state?.attempted,
  retry: (item) => Boolean(item.learner_state?.attempted && !item.learner_state.solved),
  solved: (item) => Boolean(item.learner_state?.solved),
};

export function groupByTopic(items: ProblemItem[]) {
  const groups = new Map<string, { slug: string; name: string; order: number; items: ProblemItem[] }>();
  for (const item of items) {
    const group = groups.get(item.topic.slug) ?? {
      slug: item.topic.slug,
      name: item.topic.name,
      order: item.topic.sort_order,
      items: [],
    };
    group.items.push(item);
    groups.set(item.topic.slug, group);
  }
  const rank: Record<Difficulty, number> = { easy: 0, medium: 1, hard: 2 };
  return [...groups.values()]
    .sort((a, b) => a.order - b.order)
    .map((group) => ({
      ...group,
      items: group.items.sort((a, b) => rank[a.difficulty] - rank[b.difficulty]),
    }));
}

const FIRST_ROWS = 12;

/** Long topics start short, so the page stays quick and easy to scan. */
export function LongList<T>({
  items,
  first = FIRST_ROWS,
  className,
  children,
}: {
  items: T[];
  /** How many to show before "Show all". */
  first?: number;
  className: string;
  children: (item: T) => React.ReactNode;
}) {
  const [all, setAll] = useState(false);
  return (
    <>
      <ul className={className}>{(all ? items : items.slice(0, first)).map(children)}</ul>
      {!all && items.length > first ? (
        <button type="button" className="btn btn-secondary mt-3" onClick={() => setAll(true)}>
          Show all {items.length}
        </button>
      ) : null}
    </>
  );
}

type Kind = "coding" | "sql" | "quiz";

const KINDS: Record<Kind, string> = {
  coding: "Solve in Python, Java, C++ or JavaScript and run your code against real test cases.",
  sql: "Write queries against a small database and check the rows you get back.",
  quiz: "Quick questions on SQL, operating systems, networks, OOP, complexity and aptitude.",
};
/** The next three to open, picked from this student's own scores. */
function UpNext({ picks, areaOf }: { picks: Suggestion[]; areaOf: (item: ProblemItem) => string }) {
  if (!picks.length) return null;
  return (
    <section className="mb-7">
      <h2 className="mb-3 text-2xl">Up next for you</h2>
      <ul className="stagger grid gap-4 md:grid-cols-3">
        {picks.map(({ item, why }, index) => (
          <li key={item.slug} data-area={areaOf(item)}>
            <Link
              href={`/practice/${item.slug}`}
              className={`lift group flex h-full flex-col rounded-2xl border p-5 ${
                index === 0 ? "border-transparent bg-tone text-tone-on" : "border-line bg-surface"
              }`}
            >
              <span className={`flex items-center gap-2 text-sm font-medium ${index === 0 ? "" : "text-muted"}`}>
                <Roundel area={areaOf(item)} size="sm" className={index === 0 ? "ring-2 ring-tone-on/60" : ""} />
                {why}
              </span>
              <span className="mb-5 mt-3 font-display text-xl font-extrabold leading-tight">{item.title}</span>
              <span className="mt-auto flex items-center gap-2 text-sm">
                {index === 0 ? DIFFICULTY[item.difficulty] : <DifficultyBadge value={item.difficulty} />}
                <span className={index === 0 ? "" : "text-muted"}>{item.estimated_minutes} min</span>
                <ArrowRight className="ml-auto h-5 w-5 transition-transform duration-300 group-hover:translate-x-1.5" aria-hidden="true" />
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}

/** Every topic with its progress. Choosing one narrows the list below it. */
function Topics({
  groups,
  chosen,
  areaOf,
  onChoose,
}: {
  groups: ReturnType<typeof groupByTopic>;
  chosen: string | null;
  areaOf: (item: ProblemItem) => string;
  onChoose: (slug: string | null) => void;
}) {
  return (
    <ul
      aria-label="Topics"
      className="-mx-4 mb-7 flex snap-x gap-2.5 overflow-x-auto px-4 pb-1 [scrollbar-width:none] sm:mx-0 sm:grid sm:grid-cols-3 sm:overflow-visible sm:p-0 lg:grid-cols-[repeat(auto-fit,minmax(10rem,1fr))]"
    >
      {groups.map((group) => {
        const solved = group.items.filter((item) => item.learner_state?.solved).length;
        const active = chosen === group.slug;
        return (
          <li key={group.slug} data-area={areaOf(group.items[0])} className="w-40 shrink-0 snap-start scroll-ml-4 sm:w-auto">
            <button
              type="button"
              aria-pressed={active}
              onClick={() => onChoose(active ? null : group.slug)}
              className={`flex h-full w-full flex-col justify-between gap-2.5 rounded-xl border p-3 text-left transition-colors duration-300 ${
                active ? "border-transparent bg-tone text-tone-on" : "border-line bg-surface hover:border-tone"
              }`}
            >
              <span className="text-sm font-medium leading-snug">{group.name}</span>
              <span className="flex items-center gap-2">
                <span className={`h-1.5 flex-1 overflow-hidden rounded-full ${active ? "bg-tone-on/30" : "bg-tone/20"}`} aria-hidden="true">
                  <span
                    className={`block h-full rounded-full ${active ? "bg-tone-on" : "bg-tone"}`}
                    style={{ width: `${(solved / group.items.length) * 100}%` }}
                  />
                </span>
                <span className="font-mono text-xs tabular-nums">
                  {solved}/{group.items.length}
                </span>
              </span>
            </button>
          </li>
        );
      })}
    </ul>
  );
}

const isSql = (item: ProblemItem) => item.topic.slug === "core-cs-dbms";

export function PracticeView() {
  const router = useRouter();
  const asked = useSearchParams().get("kind");
  const kind: Kind = asked === "quiz" || asked === "sql" ? asked : "coding";
  const { data, error, reload } = useData<ProblemList>(
    `/problems?activity_kind=${kind === "quiz" ? "quiz" : "coding"}&limit=2000`,
    { load: listAll },
  );
  const [query, setQuery] = useState("");
  const [difficulty, setDifficulty] = useState<Difficulty | "any">("any");
  const [status, setStatus] = useState<Status>("any");
  const [topic, setTopic] = useState<string | null>(null);
  const analysis = useData<Analysis>("/me/analysis");
  const skills = useMemo(() => places(analysis.data?.lines ?? []), [analysis.data]);
  const areaOf = (item: ProblemItem) =>
    skills.get(mainSkill(item)?.slug ?? "")?.area ?? (kind === "coding" ? "dsa" : "core_cs");

  const items = useMemo(
    () => (data?.items ?? []).filter((item) => kind === "quiz" || isSql(item) === (kind === "sql")),
    [data, kind],
  );
  const groups = useMemo(() => {
    const text = query.trim().toLowerCase();
    return groupByTopic(
      items.filter(
        (item) =>
          (!topic || item.topic.slug === topic) &&
          (difficulty === "any" || item.difficulty === difficulty) &&
          STATUS[status](item) &&
          (!text ||
            [item.title, item.topic.name, ...item.skills.map((skill) => skill.name)].some((value) =>
              value.toLowerCase().includes(text),
            )),
      ),
    );
  }, [items, query, difficulty, status, topic]);
  const topics = useMemo(() => groupByTopic(items), [items]);
  const picks = useMemo(() => suggest(items, skills), [items, skills]);
  const narrowed = Boolean(topic || query.trim() || difficulty !== "any" || status !== "any");

  const solved = items.filter((item) => item.learner_state?.solved).length;

  return (
    <>
      <PageHeader
        title="Practice"
        action={
          <Segmented
            label="Kind of practice"
            value={kind}
            options={[
              { value: "coding", label: "Coding" },
              { value: "sql", label: "SQL" },
              { value: "quiz", label: "Quizzes" },
            ]}
            onChange={(value) => {
              setTopic(null);
              router.replace(value === "coding" ? "/practice" : `/practice?kind=${value}`);
            }}
          />
        }
      >
        {KINDS[kind]}
      </PageHeader>

      {!data ? (
        <PageState error={error} onRetry={reload} />
      ) : (
        <>
          <ErrorNote message={error} onRetry={reload} />
          <div className="card mb-7 p-5" data-area={kind === "sql" ? "core_cs" : "dsa"}>
            <p className="mb-3 font-display text-3xl font-black leading-none">
              <Count value={solved} />
              <span className="text-lg text-muted"> of {items.length.toLocaleString("en-IN")} solved</span>
            </p>
            <Journey share={items.length ? solved / items.length : 0} label="Solved" />
          </div>
          {analysis.data || analysis.error ? (
            <UpNext picks={picks} areaOf={areaOf} />
          ) : (
            <div className="shimmer mb-7 h-52 rounded-2xl" />
          )}
          <h2 className="mb-3 text-2xl">By topic</h2>
          <Topics groups={topics} chosen={topic} areaOf={areaOf} onChoose={setTopic} />
          <div className="mb-6 grid grid-cols-2 gap-3 sm:grid-cols-[1fr_auto_auto]">
            <span className="relative col-span-2 block sm:col-span-1">
              <Search
                className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted"
                aria-hidden="true"
              />
              <input
              type="search"
              className="input pl-9"
              placeholder="Search by name, topic or skill"
              aria-label="Search"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              />
            </span>
            <select
              className="input"
              aria-label="Difficulty"
              value={difficulty}
              onChange={(event) => setDifficulty(event.target.value as Difficulty | "any")}
            >
              <option value="any">Any difficulty</option>
              <option value="easy">Easy</option>
              <option value="medium">Medium</option>
              <option value="hard">Hard</option>
            </select>
            <select
              className="input"
              aria-label="Status"
              value={status}
              onChange={(event) => setStatus(event.target.value as Status)}
            >
              <option value="any">Any status</option>
              <option value="todo">Not tried</option>
              <option value="retry">Tried, not solved</option>
              <option value="solved">Solved</option>
            </select>
          </div>
          {groups.length === 0 ? (
            <Empty
              title="Nothing matches"
              action={
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => {
                    setQuery("");
                    setDifficulty("any");
                    setStatus("any");
                    setTopic(null);
                  }}
                >
                  Clear filters
                </button>
              }
            >
              Try a different search or remove a filter.
            </Empty>
          ) : null}
          <div className="space-y-8">
            {groups.map((group) => (
              <section key={group.name} data-area={areaOf(group.items[0])}>
                <h2 className="mb-2 text-lg">{group.name}</h2>
                <LongList
                  key={String(narrowed)}
                  items={group.items}
                  first={narrowed ? FIRST_ROWS : 4}
                  className="card stagger divide-y divide-line overflow-hidden"
                >
                  {(item) => (
                    <li key={item.id}>
                      <Link
                        href={`/practice/${item.slug}`}
                        className="row-link group flex items-center gap-3 px-4 py-3.5"
                      >
                        <Stop
                          state={
                            item.learner_state?.solved
                              ? "done"
                              : item.learner_state?.attempted
                                ? "started"
                                : "open"
                          }
                        />
                        <span className="min-w-0 flex-1">
                          <span className="block font-medium transition-transform duration-300 group-hover:translate-x-1">{item.title}</span>
                          <span className="block text-sm text-muted">
                            {item.skills.map((skill) => skill.name).join(", ")}
                          </span>
                        </span>
                        {item.learner_state?.in_progress ? (
                          <span className="hidden sm:block">
                            <Badge tone="warn">In progress</Badge>
                          </span>
                        ) : null}
                        <DifficultyBadge value={item.difficulty} />
                        <span className="hidden w-14 text-right text-sm text-muted sm:block">
                          {item.estimated_minutes} min
                        </span>
                      </Link>
                    </li>
                  )}
                </LongList>
              </section>
            ))}
          </div>
        </>
      )}
    </>
  );
}
