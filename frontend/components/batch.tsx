"use client";

import { Copy, Download, Plus } from "lucide-react";
import { useState, type FormEvent } from "react";
import { toast } from "sonner";

import { AREAS } from "@/components/brand";
import { Badge, Dialog, Empty, ErrorNote, Field, PageHeader, PageState, Section, Segmented } from "@/components/ui";
import { api } from "@/lib/api";
import { download, toCsv } from "@/lib/csv";
import { parseDay, plural, shortDate } from "@/lib/format";
import type { CohortList, CohortMember, CohortPreview, CohortReport, OwnedCohort } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

const READY = 60;
const NEEDS_HELP = 40;
const QUIET_DAYS = 7;
const DAY_MS = 24 * 60 * 60 * 1000;
const prettyCode = (code: string) => `${code.slice(0, 4)}-${code.slice(4)}`;

/** Why someone may need a word, or null. Most urgent first. */
export function concern(row: CohortMember, now = Date.now()): string | null {
  if (row.score === null) return "Not started";
  if (!row.last_practice || now - parseDay(row.last_practice).getTime() > QUIET_DAYS * DAY_MS) return "Gone quiet";
  if (row.score < NEEDS_HELP) return "Low score";
  return null;
}

// Joining

function JoinDialog({ onDone, onClose }: { onDone: (list: CohortList) => void; onClose: () => void }) {
  const { busy, error, run } = useAction();
  const [code, setCode] = useState("");
  const [found, setFound] = useState<CohortPreview | null>(null);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const roll = String(new FormData(event.currentTarget).get("roll") ?? "").trim();
    void run(async () => {
      if (!found) {
        setFound(await api<CohortPreview>("/me/cohorts/preview", { method: "POST", body: { code } }));
        return;
      }
      onDone(await api<CohortList>("/me/cohorts/join", { method: "POST", body: { code, roll_number: roll } }));
    });
  }

  return (
    <Dialog title={found ? `Join ${found.name}?` : "Join a batch"} onClose={onClose}>
      <form onSubmit={submit} className="space-y-4">
        {found ? (
          <>
            <p>
              Run by <strong>{found.owner_name}</strong>
              {found.college ? `, ${found.college}` : ""}.
            </p>
            <div className="grid gap-4 rounded-xl bg-sunken p-4 text-sm sm:grid-cols-2">
              <div>
                <h3 className="font-sans text-sm font-medium tracking-normal">They will see</h3>
                <p className="mt-1 text-muted">
                  Your name and roll number, your score and its six areas, how much is proven, the
                  day you last practised, and how many mock tests you took.
                </p>
              </div>
              <div>
                <h3 className="font-sans text-sm font-medium tracking-normal">They won&apos;t see</h3>
                <p className="mt-1 text-muted">
                  Your email, your answers and code, interview answers, notes, resume, projects or
                  the companies you apply to.
                </p>
              </div>
            </div>
            <Field label="Roll number" hint="Optional. It helps them match you to their list.">
              <input name="roll" className="input" maxLength={40} />
            </Field>
            <p className="text-sm text-muted">You can leave at any time, and they stop seeing you at once.</p>
          </>
        ) : (
          <Field label="Batch code" hint="Your placement officer or teacher gives you this.">
            <input
              className="input font-mono uppercase tracking-widest"
              value={code}
              maxLength={12}
              minLength={4}
              required
              autoComplete="off"
              onChange={(event) => setCode(event.target.value)}
            />
          </Field>
        )}
        <ErrorNote message={error} />
        <div className="flex justify-end gap-2">
          <button type="button" className="btn btn-quiet" onClick={onClose}>
            Cancel
          </button>
          <button className="btn btn-primary" disabled={busy}>
            {found ? "Join and share this" : "Find it"}
          </button>
        </div>
      </form>
    </Dialog>
  );
}

function CreateDialog({ onDone, onClose }: { onDone: (batch: OwnedCohort) => void; onClose: () => void }) {
  const { busy, error, run } = useAction();
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    void run(async () => {
      onDone(
        await api<OwnedCohort>("/me/cohorts", {
          method: "POST",
          body: { name: String(form.get("name")).trim(), college: String(form.get("college")).trim() },
        }),
      );
    });
  }
  return (
    <Dialog title="Start a batch" onClose={onClose}>
      <form onSubmit={submit} className="space-y-4">
        <Field label="Batch name">
          <input name="name" className="input" required maxLength={120} placeholder="CSE 2027" />
        </Field>
        <Field label="College" hint="Students see this, and your name, before they join.">
          <input name="college" className="input" maxLength={160} />
        </Field>
        <ErrorNote message={error} />
        <div className="flex justify-end gap-2">
          <button type="button" className="btn btn-quiet" onClick={onClose}>
            Cancel
          </button>
          <button className="btn btn-primary" disabled={busy}>
            Create it
          </button>
        </div>
      </form>
    </Dialog>
  );
}

// For the person who runs it

type Show = "all" | "help";
type Order = "roll" | "score" | "last";

function average(values: (number | null | undefined)[]): number | null {
  const known = values.filter((value) => value !== null && value !== undefined);
  return known.length ? known.reduce((sum, value) => sum + value, 0) / known.length : null;
}

function sortRows(rows: CohortMember[], order: Order): CohortMember[] {
  if (order === "roll") return rows;
  return [...rows].sort((a, b) =>
    order === "score"
      ? (a.score ?? -1) - (b.score ?? -1)
      : (a.last_practice ?? "").localeCompare(b.last_practice ?? ""),
  );
}

function exportCsv(data: CohortReport) {
  const part = (value: number | null | undefined) =>
    value === null || value === undefined ? null : Math.round(value * 100);
  const head = ["Roll number", "Name", "Score", "Proven", ...AREAS.map((area) => area.name), "Mock tests", "Last practised", "Needs attention"];
  const rows = data.rows.map((row) => [
    row.roll_number,
    row.name,
    row.score,
    row.proven,
    ...AREAS.map((area) => part(row.areas[area.key])),
    row.tests,
    row.last_practice,
    concern(row),
  ]);
  download(`${data.name.replace(/[^\w-]+/g, "-")}.csv`, toCsv([head, ...rows]));
}

function BatchReport({ id, onGone }: { id: string; onGone: () => void }) {
  const { data, error, reload } = useData<CohortReport>(`/me/cohorts/${id}`);
  const [show, setShow] = useState<Show>("all");
  const [order, setOrder] = useState<Order>("roll");
  const act = useAction();
  if (!data) return <PageState error={error} onRetry={reload} />;

  const help = data.rows.filter((row) => concern(row) !== null);
  const mean = average(data.rows.map((row) => row.score));
  const weakest = AREAS.map((area) => ({ ...area, score: average(data.rows.map((row) => row.areas[area.key])) }));
  const ranked = weakest.filter((area) => area.score !== null).sort((a, b) => a.score! - b.score!);
  const rows = sortRows(show === "help" ? help : data.rows, order);
  const figures = [
    { label: "Students", value: data.members },
    { label: "Average score", value: mean === null ? "–" : Math.round(mean) },
    { label: `At ${READY} or more`, value: data.rows.filter((row) => (row.score ?? 0) >= READY).length },
    { label: "Need attention", value: help.length },
  ];

  function removeBatch() {
    if (!window.confirm(`Delete ${data!.name}? Students keep their accounts, but this list is gone for good.`)) return;
    void act.run(async () => {
      await api(`/me/cohorts/${id}`, { method: "DELETE" });
      onGone();
    });
  }
  function removeMember(row: CohortMember) {
    if (!window.confirm(`Remove ${row.name} from this batch?`)) return;
    void act.run(async () => {
      await api(`/me/cohorts/${id}/members/${row.id}`, { method: "DELETE" });
      await reload();
    });
  }

  return (
    <div className="space-y-8">
      <section className="night flex flex-wrap items-center justify-between gap-5 p-5 sm:p-6">
        <div>
          <p className="text-sm text-muted">Students join with this code</p>
          <p className="font-mono text-4xl font-medium tracking-wider">{prettyCode(data.join_code)}</p>
        </div>
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() =>
            void navigator.clipboard.writeText(prettyCode(data.join_code)).then(
              () => toast("Code copied"),
              () => toast("Could not copy. Select the code instead."),
            )
          }
        >
          <Copy /> Copy
        </button>
      </section>
      <ErrorNote message={act.error ?? error} />
      {data.rows.length === 0 ? (
        <p className="card p-6 text-muted">
          Nobody has joined yet. Share the code, and ask students to open Batches and choose Join.
        </p>
      ) : (
        <>
          <dl className="card grid grid-cols-2 gap-5 p-5 sm:grid-cols-4 sm:p-6">
            {figures.map((figure) => (
              <div key={figure.label}>
                <dt className="text-sm text-muted">{figure.label}</dt>
                <dd className="font-display text-4xl font-black tabular-nums">{figure.value}</dd>
              </div>
            ))}
          </dl>
          {ranked.length ? (
            <Section title="Where the batch stands" note="The average of everyone measured in each area, weakest first.">
              <ul className="card space-y-3 p-5 sm:p-6">
                {ranked.map((area) => (
                  <li key={area.key} data-area={area.key} className="grid grid-cols-[8rem_1fr_3rem] items-center gap-3 sm:grid-cols-[11rem_1fr_3rem]">
                    <span className="text-sm font-medium">{area.name}</span>
                    <span className="h-3 overflow-hidden rounded-full bg-sunken" aria-hidden="true">
                      <span className="block h-full rounded-full bg-tone" style={{ width: `${area.score! * 100}%` }} />
                    </span>
                    <span className="text-right font-mono text-sm tabular-nums">{Math.round(area.score! * 100)}%</span>
                  </li>
                ))}
              </ul>
            </Section>
          ) : null}
          <Section
            title="Students"
            action={
              <div className="flex flex-wrap items-center gap-2">
                <Segmented<Show>
                  label="Which students"
                  value={show}
                  options={[
                    { value: "all", label: "Everyone" },
                    { value: "help", label: `Need attention (${help.length})` },
                  ]}
                  onChange={setShow}
                />
                <select
                  className="input w-auto"
                  aria-label="Order"
                  value={order}
                  onChange={(event) => setOrder(event.target.value as Order)}
                >
                  <option value="roll">By roll number</option>
                  <option value="score">Lowest score first</option>
                  <option value="last">Quietest first</option>
                </select>
                <button type="button" className="btn btn-secondary" onClick={() => exportCsv(data)}>
                  <Download /> CSV
                </button>
              </div>
            }
          >
            <div className="card relative overflow-x-auto">
              <table className="w-full min-w-[52rem] text-sm">
                <thead className="border-b border-line text-left text-muted">
                  <tr>
                    <th scope="col" className="px-4 py-3 font-medium">Student</th>
                    <th scope="col" className="px-3 py-3 text-right font-medium">Score</th>
                    <th scope="col" className="px-3 py-3 text-right font-medium">Proven</th>
                    {AREAS.map((area) => (
                      <th key={area.key} scope="col" className="px-2 py-3 text-right font-medium">{area.name}</th>
                    ))}
                    <th scope="col" className="px-3 py-3 text-right font-medium">Tests</th>
                    <th scope="col" className="px-3 py-3 font-medium">Practised</th>
                    <th scope="col"><span className="sr-only">Remove</span></th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-line tabular-nums">
                  {rows.map((row) => {
                    const why = concern(row);
                    return (
                      <tr key={row.id}>
                        <th scope="row" className="px-4 py-3 text-left font-medium">
                          {row.name}
                          <span className="flex items-center gap-2 font-normal text-muted">
                            {row.roll_number}
                            {why ? <Badge tone={why === "Low score" ? "bad" : "warn"}>{why}</Badge> : null}
                          </span>
                        </th>
                        <td className="px-3 py-3 text-right font-display text-lg font-extrabold">
                          {row.score === null ? "–" : Math.round(row.score)}
                        </td>
                        <td className="px-3 py-3 text-right">{row.proven === null ? "–" : Math.round(row.proven)}</td>
                        {AREAS.map((area) => {
                          const value = row.areas[area.key];
                          return (
                            <td key={area.key} className="px-2 py-3 text-right text-muted">
                              {value === null || value === undefined ? "–" : Math.round(value * 100)}
                            </td>
                          );
                        })}
                        <td className="px-3 py-3 text-right">{row.tests}</td>
                        <td className="whitespace-nowrap px-3 py-3">{row.last_practice ? shortDate(row.last_practice) : "Never"}</td>
                        <td className="pr-3 text-right">
                          <button
                            type="button"
                            className="btn btn-quiet"
                            aria-label={`Remove ${row.name}`}
                            disabled={act.busy}
                            onClick={() => removeMember(row)}
                          >
                            Remove
                          </button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            <p className="mt-2 text-sm text-muted">
              Scores are weighted for each student&apos;s own target, and update on the days they open
              their dashboard. Use them to decide who to help, not to shortlist.
            </p>
          </Section>
        </>
      )}
      <button type="button" className="btn btn-danger" disabled={act.busy} onClick={removeBatch}>
        Delete this batch
      </button>
    </div>
  );
}

export function BatchView() {
  const { data, error, reload, setData } = useData<CohortList>("/me/cohorts");
  const [dialog, setDialog] = useState<"join" | "create" | null>(null);
  const [open, setOpen] = useState<string | null>(null);
  const act = useAction();
  if (!data) return <PageState error={error} onRetry={reload} />;
  const current = data.owned.find((batch) => batch.id === open) ?? data.owned[0];

  function leave(id: string, name: string) {
    if (!window.confirm(`Leave ${name}? They will stop seeing your progress.`)) return;
    void act.run(async () => {
      await api(`/me/cohorts/${id}/membership`, { method: "DELETE" });
      await reload();
    });
  }

  const buttons = (
    <div className="flex flex-wrap justify-center gap-2">
      <button type="button" className="btn btn-primary" onClick={() => setDialog("join")}>
        Join with a code
      </button>
      <button type="button" className="btn btn-secondary" onClick={() => setDialog("create")}>
        <Plus /> Start a batch
      </button>
    </div>
  );
  const none = !data.owned.length && !data.joined.length;

  return (
    <div className="space-y-10">
      <PageHeader title="Batches" action={none ? null : buttons}>
        Students share their progress with their college, and choose to. Placement officers see who is
        ready and who needs help.
      </PageHeader>
      <ErrorNote message={act.error ?? error} />
      {none ? (
        <Empty title="Prepare with your batch" action={buttons}>
          Got a code from your college? Join with it. Run placements or teach a class? Start a batch
          and share its code.
        </Empty>
      ) : null}
      {data.joined.length ? (
        <Section title="You share your progress with">
          <ul className="card divide-y divide-line">
            {data.joined.map((batch) => (
              <li key={batch.id} className="flex flex-wrap items-center justify-between gap-3 px-5 py-4">
                <span>
                  <span className="block font-medium">{batch.name}</span>
                  <span className="text-sm text-muted">
                    {[batch.college, `run by ${batch.owner_name}`, batch.roll_number].filter(Boolean).join(" · ")}
                  </span>
                </span>
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={act.busy}
                  onClick={() => leave(batch.id, batch.name)}
                >
                  Leave
                </button>
              </li>
            ))}
          </ul>
        </Section>
      ) : null}
      {current ? (
        <Section
          title={current.name}
          note={[current.college, plural(current.members, "student")].filter(Boolean).join(" · ")}
          action={
            data.owned.length > 1 ? (
              <select
                className="input w-auto"
                aria-label="Batch"
                value={current.id}
                onChange={(event) => setOpen(event.target.value)}
              >
                {data.owned.map((batch) => (
                  <option key={batch.id} value={batch.id}>
                    {batch.name}
                  </option>
                ))}
              </select>
            ) : null
          }
        >
          <BatchReport key={current.id} id={current.id} onGone={() => void reload()} />
        </Section>
      ) : null}
      {dialog === "join" ? (
        <JoinDialog
          onClose={() => setDialog(null)}
          onDone={(list) => {
            setData(list);
            setDialog(null);
          }}
        />
      ) : null}
      {dialog === "create" ? (
        <CreateDialog
          onClose={() => setDialog(null)}
          onDone={(batch) => {
            setData({ ...data, owned: [batch, ...data.owned] });
            setOpen(batch.id);
            setDialog(null);
          }}
        />
      ) : null}
    </div>
  );
}
