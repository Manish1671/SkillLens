"use client";

import { Plus, X } from "lucide-react";
import { motion } from "motion/react";
import { useRef, useState, type FormEvent } from "react";

import { celebrate } from "@/components/motion";
import { Badge, Dialog, Empty, ErrorNote, Field, PageHeader, PageState } from "@/components/ui";
import { api } from "@/lib/api";
import { daysUntil, isoDay, shortDate } from "@/lib/format";
import type { Application, ApplicationFields, ApplicationStatus, Round, RoundResult } from "@/lib/types";
import { useAction, useData } from "@/lib/use-data";

/** `tone` borrows an area's colour, so a card changes colour as it moves along. */
export const STAGES: { key: ApplicationStatus; label: string; tone?: string }[] = [
  { key: "wishlist", label: "Wishlist" },
  { key: "applied", label: "Applied", tone: "dsa" },
  { key: "test", label: "Online test", tone: "aptitude" },
  { key: "interview", label: "Interview", tone: "interview" },
  { key: "offer", label: "Offer", tone: "projects" },
  { key: "rejected", label: "Rejected" },
];

const BLANK: ApplicationFields = {
  company: "",
  role: "",
  status: "wishlist",
  next_step: "",
  next_date: null,
  link: "",
  package: "",
  notes: "",
  rounds: [],
};

function StageOptions() {
  return STAGES.map((stage) => (
    <option key={stage.key} value={stage.key}>
      {stage.label}
    </option>
  ));
}

const RESULTS: { key: RoundResult; label: string }[] = [
  { key: "waiting", label: "Waiting" },
  { key: "cleared", label: "Cleared" },
  { key: "rejected", label: "Not cleared" },
];
const ROUND_NAMES = ["Online test", "Technical", "Coding", "HR", "Group discussion"];
const MAX_ROUNDS = 12;

/** What happened in each real round. Results show whether the score means anything. */
function Rounds({ rounds, onChange }: { rounds: Round[]; onChange: (next: Round[]) => void }) {
  const change = (id: string, part: Partial<Round>) =>
    onChange(rounds.map((round) => (round.id === id ? { ...round, ...part } : round)));
  return (
    <fieldset>
      <legend className="mb-1.5 text-sm font-medium">Rounds so far</legend>
      <datalist id="round-names">
        {ROUND_NAMES.map((name) => (
          <option key={name} value={name} />
        ))}
      </datalist>
      <ul className="space-y-2">
        {rounds.map((round, index) => (
          <li key={round.id} className="flex flex-wrap gap-2">
            <input
              className="input min-w-0 flex-1 basis-32"
              list="round-names"
              maxLength={60}
              placeholder="Round"
              aria-label={`Round ${index + 1}`}
              value={round.name}
              onChange={(event) => change(round.id, { name: event.target.value })}
            />
            <select
              className="input w-auto"
              aria-label={`Result of round ${index + 1}`}
              value={round.result}
              onChange={(event) => change(round.id, { result: event.target.value as RoundResult })}
            >
              {RESULTS.map((result) => (
                <option key={result.key} value={result.key}>
                  {result.label}
                </option>
              ))}
            </select>
            <button
              type="button"
              className="btn btn-quiet px-2"
              aria-label={`Remove round ${index + 1}`}
              onClick={() => onChange(rounds.filter((other) => other.id !== round.id))}
            >
              <X />
            </button>
          </li>
        ))}
      </ul>
      {rounds.length < MAX_ROUNDS ? (
        <button
          type="button"
          className="btn btn-secondary mt-2"
          onClick={() =>
            onChange([...rounds, { id: crypto.randomUUID(), name: "", result: "waiting", day: isoDay(new Date()) }])
          }
        >
          <Plus /> Add a round
        </button>
      ) : null}
      <p className="mt-2 text-sm text-muted">
        We keep your score from the day you add a round, to check that a higher score really does
        clear more rounds.
      </p>
    </fieldset>
  );
}

function RoundDots({ rounds }: { rounds: Round[] }) {
  if (!rounds.length) return null;
  const cleared = rounds.filter((round) => round.result === "cleared").length;
  return <span className="mt-1 block text-xs text-muted">{`${cleared} of ${rounds.length} rounds cleared`}</span>;
}

function ApplicationForm({
  item,
  onDone,
  onClose,
}: {
  item: Application | null;
  onDone: () => Promise<void>;
  onClose: () => void;
}) {
  const initial: ApplicationFields = item ?? BLANK;
  const { busy, error, run } = useAction();
  const [rounds, setRounds] = useState(initial.rounds);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const read = (name: string) => String(form.get(name) ?? "").trim();
    void run(async () => {
      await api(item ? `/me/applications/${item.id}` : "/me/applications", {
        method: item ? "PUT" : "POST",
        body: {
          company: read("company"),
          role: read("role"),
          status: read("status") as ApplicationStatus,
          next_step: read("next_step"),
          next_date: read("next_date") || null,
          link: read("link"),
          package: read("package"),
          notes: read("notes"),
          rounds: rounds.filter((round) => round.name.trim()),
        } satisfies ApplicationFields,
      });
      await onDone();
    });
  }

  function remove() {
    if (!item || !window.confirm(`Remove ${item.company}? This cannot be undone.`)) return;
    void run(async () => {
      await api(`/me/applications/${item.id}`, { method: "DELETE" });
      await onDone();
    });
  }

  return (
    <Dialog title={item ? "Edit application" : "Add an application"} onClose={onClose}>
      <form onSubmit={submit} className="space-y-4">
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Company">
            <input name="company" className="input" required maxLength={120} defaultValue={initial.company} />
          </Field>
          <Field label="Role">
            <input name="role" className="input" required maxLength={120} defaultValue={initial.role} />
          </Field>
          <Field label="Stage">
            <select name="status" className="input" defaultValue={initial.status}>
              <StageOptions />
            </select>
          </Field>
          <Field label="Package">
            <input name="package" className="input" maxLength={60} placeholder="12 LPA" defaultValue={initial.package} />
          </Field>
          <Field label="Next step">
            <input name="next_step" className="input" maxLength={160} placeholder="Online test" defaultValue={initial.next_step} />
          </Field>
          <Field label="Date">
            <input name="next_date" type="date" className="input" defaultValue={initial.next_date ?? ""} />
          </Field>
        </div>
        <Field label="Job link">
          <input name="link" type="url" className="input" placeholder="https://" defaultValue={initial.link} />
        </Field>
        <Field label="Notes">
          <textarea name="notes" className="input min-h-24" maxLength={4000} defaultValue={initial.notes} />
        </Field>
        <Rounds rounds={rounds} onChange={setRounds} />
        <ErrorNote message={error} />
        <div className="flex gap-2">
          {item ? (
            <button type="button" className="btn btn-danger" disabled={busy} onClick={remove}>
              Remove
            </button>
          ) : null}
          <button type="button" className="btn btn-quiet ml-auto" onClick={onClose}>
            Cancel
          </button>
          <button className="btn btn-primary" disabled={busy}>
            {busy ? "Saving…" : "Save"}
          </button>
        </div>
      </form>
    </Dialog>
  );
}

export function ApplicationsView() {
  const { data, error, reload, setData } = useData<Application[]>("/me/applications");
  const [editing, setEditing] = useState<Application | "new" | null>(null);
  const offers = useRef<HTMLElement>(null);
  const [over, setOver] = useState<ApplicationStatus | null>(null);
  const move = useAction();
  if (!data) return <PageState error={error} onRetry={reload} />;

  function changeStage(item: Application, status: ApplicationStatus) {
    if (item.status === status) return;
    const { id, updated_at: _updated, ...fields } = item;
    // Move the card at once, and put it back if the save fails.
    const before = data!;
    setData(before.map((other) => (other.id === id ? { ...item, status } : other)));
    if (status === "offer") requestAnimationFrame(() => celebrate(offers.current));
    void move.run(async () => {
      const saved = await api<Application>(`/me/applications/${id}`, {
        method: "PUT",
        body: { ...fields, status },
      });
      setData(before.map((other) => (other.id === id ? saved : other)));
    }).then((saved) => {
      if (!saved) setData(before);
    });
  }

  const add = (
    <button type="button" className="btn btn-primary" onClick={() => setEditing("new")}>
      <Plus />
      Add application
    </button>
  );

  return (
    <>
      <PageHeader title="Applications" action={data.length ? add : null}>
        Every company, its stage, and what happens next. Drag a card, or open it to change the stage.
      </PageHeader>
      <ErrorNote message={move.error ?? error} />
      {data.length === 0 ? (
        <Empty title="Start with three companies you want" action={add}>
          Put them on your wishlist now, and move them along as you apply.
        </Empty>
      ) : (
        <>
        <div className="stagger hidden gap-3 lg:grid lg:grid-cols-6">
          {STAGES.map((stage) => {
            const items = data.filter((item) => item.status === stage.key);
            return (
              <section
                key={stage.key}
                ref={stage.key === "offer" ? offers : undefined}
                data-area={stage.tone}
                aria-label={`${stage.label}, ${items.length}`}
                onDragOver={(event) => {
                  event.preventDefault();
                  setOver(stage.key);
                }}
                onDragLeave={() => setOver(null)}
                onDrop={(event) => {
                  event.preventDefault();
                  setOver(null);
                  const item = data.find((other) => other.id === event.dataTransfer.getData("text/plain"));
                  if (item) changeStage(item, stage.key);
                }}
                className={`min-h-96 rounded-2xl p-2 transition-[background-color,transform] duration-300 ${over === stage.key ? "scale-[1.03] bg-line" : "bg-sunken"}`}
              >
                <span className={`mb-2 block h-1.5 rounded-full ${stage.tone ? "bg-tone" : "bg-muted/40"}`} aria-hidden="true" />
                <h2 className="mb-3 flex items-center justify-between px-1.5 pt-1 text-base">
                  {stage.label}
                  <span className="grid h-6 min-w-6 place-items-center rounded-full bg-surface px-1.5 font-mono text-xs font-medium">{items.length}</span>
                </h2>
                <ul className="space-y-2">
                  {items.map((item) => (
                    <motion.li key={item.id} layoutId={item.id} transition={{ type: "spring", stiffness: 380, damping: 32 }}>
                      <button
                        type="button"
                        draggable
                        onDragStart={(event) => event.dataTransfer.setData("text/plain", item.id)}
                        onClick={() => setEditing(item)}
                        className="card lift w-full cursor-grab border-l-4 border-l-tone p-3 text-left text-sm active:cursor-grabbing"
                      >
                        <span className="block break-words font-medium">{item.company}</span>
                        <span className="block text-muted">{item.role}</span>
                        {item.package ? <span className="block text-muted">{item.package}</span> : null}
                        <RoundDots rounds={item.rounds} />
                        {item.next_step || item.next_date ? (
                          <span className="mt-2 block border-t border-line pt-2">
                            {item.next_step}
                            {item.next_date ? (
                              <span className="block text-warn">
                                {daysUntil(item.next_date)}, {shortDate(item.next_date)}
                              </span>
                            ) : null}
                          </span>
                        ) : null}
                      </button>
                    </motion.li>
                  ))}
                </ul>
              </section>
            );
          })}
        </div>
        <div className="space-y-7 lg:hidden">
          {STAGES.map((stage) => {
            const items = data.filter((item) => item.status === stage.key);
            if (!items.length) return null;
            return (
              <section key={stage.key}>
                <h2 className="mb-2 text-lg">
                  {stage.label} <span className="font-sans font-normal text-muted">{items.length}</span>
                </h2>
                <ul className="card divide-y divide-line">
                  {items.map((item) => (
                    <li
                      key={item.id}
                      className="grid gap-3 px-4 py-3 sm:grid-cols-[1.2fr_1fr_10rem] sm:items-center"
                    >
                      <button
                        type="button"
                        className="min-w-0 text-left"
                        onClick={() => setEditing(item)}
                      >
                        <span className="block truncate font-medium hover:underline">
                          {item.company}
                        </span>
                        <span className="block truncate text-sm text-muted">
                          {[item.role, item.package].filter(Boolean).join(" · ")}
                        </span>
                        <RoundDots rounds={item.rounds} />
                      </button>
                      <span className="flex flex-wrap items-center gap-2 text-sm">
                        {item.next_step || (item.next_date ? "" : <span className="text-muted">No next step</span>)}
                        {item.next_date ? (
                          <Badge tone="warn">
                            {daysUntil(item.next_date)}, {shortDate(item.next_date)}
                          </Badge>
                        ) : null}
                      </span>
                      <select
                        className="input"
                        aria-label={`Stage for ${item.company}`}
                        value={item.status}
                        disabled={move.busy}
                        onChange={(event) =>
                          changeStage(item, event.target.value as ApplicationStatus)
                        }
                      >
                        <StageOptions />
                      </select>
                    </li>
                  ))}
                </ul>
              </section>
            );
          })}
        </div>
        </>
      )}
      {editing ? (
        <ApplicationForm
          item={editing === "new" ? null : editing}
          onClose={() => setEditing(null)}
          onDone={async () => {
            await reload();
            setEditing(null);
          }}
        />
      ) : null}
    </>
  );
}
