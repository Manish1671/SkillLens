"use client";

import { motion } from "motion/react";
import { Fragment, useEffect, useId, useRef, type ReactNode } from "react";

import { Check, CircleAlert, X } from "lucide-react";
import { usePathname } from "next/navigation";

import { Landmark } from "@/components/landmarks";
import { TitleSkyline, TitleTrain } from "@/components/title-scene";
import { DIFFICULTY } from "@/lib/format";
import type { CheckOption, Difficulty } from "@/lib/types";

/** The top of a page: its title in front of the city. `area` colours the train on area pages. */
export function PageHeader({
  title,
  children,
  action,
  area,
}: {
  title: string;
  children?: ReactNode;
  action?: ReactNode;
  area?: string;
}) {
  const page = usePathname()?.split("/")[1] ?? "";
  return (
    <header
      data-action={action ? "" : undefined}
      className="title-band sky relative -mx-4 -mt-6 mb-8 overflow-hidden px-4 pb-14 pt-7 sm:-mx-6 sm:px-6 md:mx-0 md:mt-0 md:rounded-3xl md:border md:border-line md:p-8 md:pb-16"
    >
      <TitleSkyline />
      <div className="title-row">
        <div className="title-words">
          <h1 className="text-4xl leading-[1.02] sm:text-5xl lg:text-6xl">{title}</h1>
          {children ? <p className="mt-2.5 text-ink/75">{children}</p> : null}
        </div>
        <Landmark page={page} />
        {action ? <div className="title-action">{action}</div> : null}
      </div>
      <TitleTrain area={area} />
    </header>
  );
}

export function Section({
  title,
  note,
  action,
  children,
  className = "",
}: {
  title: string;
  note?: ReactNode;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section className={className}>
      <div className="mb-3 flex flex-wrap items-end justify-between gap-x-4 gap-y-1">
        <div>
          <h2 className="text-2xl">{title}</h2>
          {note ? <p className="text-sm text-muted">{note}</p> : null}
        </div>
        {action}
      </div>
      {children}
    </section>
  );
}

export function ErrorNote({ message, onRetry }: { message: string | null; onRetry?: () => void }) {
  if (!message) return null;
  return (
    <div
      role="alert"
      className="flex flex-wrap items-center justify-between gap-3 rounded-lg bg-bad-soft px-4 py-3 text-sm text-bad"
    >
      <span className="flex items-center gap-2">
        <CircleAlert className="h-4 w-4 shrink-0" aria-hidden="true" />
        {message}
      </span>
      {onRetry ? (
        <button type="button" className="font-medium underline" onClick={onRetry}>
          Try again
        </button>
      ) : null}
    </div>
  );
}

/** Placeholder blocks while a page loads, or the error if it could not. */
export function PageState({ error, onRetry }: { error: string | null; onRetry: () => void }) {
  if (error) return <ErrorNote message={error} onRetry={onRetry} />;
  return (
    <div role="status" className="space-y-4">
      <span className="sr-only">Loading</span>
      <div className="shimmer h-44 rounded-3xl" />
      <div className="grid gap-4 md:grid-cols-2">
        <div className="shimmer h-56 rounded-2xl" />
        <div className="shimmer h-56 rounded-2xl" />
      </div>
      <div className="shimmer h-32 rounded-2xl" />
    </div>
  );
}

export function Empty({
  title,
  children,
  action,
}: {
  title: string;
  children: ReactNode;
  action?: ReactNode;
}) {
  return (
    <div className="card px-6 py-10 text-center">
      <h2 className="text-xl">{title}</h2>
      <p className="mx-auto mb-5 mt-1.5 max-w-md text-sm text-muted">{children}</p>
      {action}
    </div>
  );
}

export function Field({
  label,
  hint,
  children,
}: {
  label: string;
  hint?: string;
  children: ReactNode;
}) {
  return (
    <label className="block text-sm">
      <span className="mb-1.5 block font-medium">{label}</span>
      {children}
      {hint ? <span className="mt-1 block text-muted">{hint}</span> : null}
    </label>
  );
}

const TONES = {
  neutral: "bg-sunken text-muted",
  good: "bg-good-soft text-good",
  warn: "bg-warn-soft text-warn",
  bad: "bg-bad-soft text-bad",
};

export function Badge({
  tone = "neutral",
  children,
}: {
  tone?: keyof typeof TONES;
  children: ReactNode;
}) {
  return (
    <span
      className={`inline-flex items-center gap-1 whitespace-nowrap rounded-md px-2 py-0.5 text-xs font-medium ${TONES[tone]}`}
    >
      {children}
    </span>
  );
}

export function DifficultyBadge({ value }: { value: Difficulty }) {
  const tone = value === "easy" ? "good" : value === "medium" ? "warn" : "bad";
  return <Badge tone={tone}>{DIFFICULTY[value]}</Badge>;
}

/** A 0–1 score with an optional target mark. No score is dashed, which is not the same as 0%. */
export function Meter({
  score,
  target,
  label,
  area,
  estimated,
}: {
  score: number | null;
  target?: number | null;
  label: string;
  area?: string;
  estimated?: boolean;
}) {
  const text = score === null ? "not measured" : `${Math.round(score * 100)}%`;
  const goal = target ? `, target ${Math.round(target * 100)}%` : "";
  return (
    <div
      className="relative"
      role="img"
      data-area={area}
      aria-label={`${label}: ${text}${estimated ? " (estimated)" : ""}${goal}`}
    >
      <div
        className={`h-2 overflow-hidden rounded-full ${score === null ? "unmeasured" : "bg-sunken"}`}
      >
        <motion.div
          className={`h-full rounded-full bg-tone ${estimated ? "estimated" : ""}`}
          initial={{ width: 0 }}
          whileInView={{ width: `${Math.max(0, Math.min(1, score ?? 0)) * 100}%` }}
          viewport={{ once: true }}
          transition={{ duration: 0.9, ease: [0.16, 1, 0.3, 1] }}
        />
      </div>
      {target ? (
        <span
          className="absolute -top-1 h-4 w-[3px] -translate-x-1/2 rounded-full bg-ink ring-2 ring-surface"
          style={{ left: `${target * 100}%` }}
        />
      ) : null}
    </div>
  );
}

/** A station: filled when done, half when started, hollow when still ahead. */
export function Stop({ state, area }: { state: "done" | "started" | "open"; area?: string }) {
  const label = { done: "Done", started: "Started", open: "Not started" }[state];
  return (
    <span
      data-area={area}
      className={`grid h-5 w-5 shrink-0 place-items-center rounded-full border-[3px] ${
        state === "open" ? "border-muted/50" : "border-tone"
      } ${state === "done" ? "bg-tone text-tone-on" : ""}`}
    >
      {state === "done" ? <Check className="h-3 w-3" strokeWidth={4} aria-hidden="true" /> : null}
      {state === "started" ? <span className="h-1.5 w-1.5 rounded-full bg-tone" /> : null}
      <span className="sr-only">{label}</span>
    </span>
  );
}

export function Checklist({
  options,
  selected,
  onChange,
}: {
  options: CheckOption[];
  selected: string[];
  onChange: (next: string[]) => void;
}) {
  return (
    <ul className="space-y-1">
      {options.map(({ key, label }) => (
        <li key={key}>
          <label className="flex cursor-pointer items-start gap-3 rounded-lg px-2 py-1.5 text-sm hover:bg-sunken">
            <input
              type="checkbox"
              className="mt-0.5 h-4 w-4 shrink-0 accent-[rgb(var(--ink))]"
              checked={selected.includes(key)}
              onChange={(event) =>
                onChange(
                  event.target.checked
                    ? [...selected, key]
                    : selected.filter((item) => item !== key),
                )
              }
            />
            {label}
          </label>
        </li>
      ))}
    </ul>
  );
}

export function Segmented<T extends string>({
  label,
  value,
  options,
  onChange,
}: {
  label: string;
  value: T;
  options: { value: T; label: string }[];
  onChange: (value: T) => void;
}) {
  const pill = useId();
  return (
    <div role="group" aria-label={label} className="inline-flex max-w-full overflow-x-auto rounded-lg bg-sunken p-1">
      {options.map((option) => (
        <button
          key={option.value}
          type="button"
          aria-pressed={option.value === value}
          onClick={() => onChange(option.value)}
          className={`relative min-h-8 shrink-0 whitespace-nowrap rounded-md px-3 text-sm font-medium transition-colors ${
            option.value === value ? "text-ink" : "text-muted hover:text-ink"
          }`}
        >
          {option.value === value ? (
            <motion.span
              layoutId={pill}
              transition={{ type: "spring", stiffness: 480, damping: 36 }}
              className="absolute inset-0 rounded-md bg-surface shadow-sm"
            />
          ) : null}
          <span className="relative">{option.label}</span>
        </button>
      ))}
    </div>
  );
}

export function Dialog({
  title,
  onClose,
  children,
}: {
  title: string;
  onClose: () => void;
  children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = ref.current;
    if (dialog && !dialog.open) dialog.showModal();
  }, []);
  return (
    <dialog
      ref={ref}
      aria-label={title}
      onCancel={(event) => {
        event.preventDefault();
        onClose();
      }}
      className="dialog-in m-auto w-[min(36rem,calc(100vw-2rem))] rounded-2xl border border-line bg-surface p-0 text-ink shadow-lift"
    >
      <div className="p-5 sm:p-6">
        <div className="mb-4 flex items-center justify-between gap-4">
          <h2 className="text-2xl">{title}</h2>
          <button
            type="button"
            className="btn btn-quiet -mr-2 px-2"
            onClick={onClose}
            aria-label="Close"
          >
            <X />
          </button>
        </div>
        {children}
      </div>
    </dialog>
  );
}

/** The small part of Markdown our content uses: `code`, **bold**, *emphasis*, paragraphs. */
export function Rich({ text, className = "" }: { text: string; className?: string }) {
  return (
    <div className={`space-y-3 ${className}`}>
      {text.split(/(```[\s\S]*?```)|\n{2,}/).filter((part) => part?.trim()).map((paragraph, index) =>
        paragraph.startsWith("```") ? (
          <pre key={index} className="overflow-x-auto rounded-lg bg-sunken px-4 py-3 font-mono text-[13px] font-normal leading-relaxed">
            {paragraph.slice(3, -3).trim()}
          </pre>
        ) : (
        <p key={index} className="whitespace-pre-line">
          {paragraph.split(/(`[^`]+`|\*\*[^*]+\*\*|\*[^*\s][^*]*\*)/).map((part, position) => {
            if (part.startsWith("`") && part.length > 2) {
              return (
                <code key={position} className="rounded bg-sunken px-1.5 py-0.5 font-mono text-[0.9em]">
                  {part.slice(1, -1)}
                </code>
              );
            }
            if (part.startsWith("**") && part.length > 4) {
              return <strong key={position}>{part.slice(2, -2)}</strong>;
            }
            if (/^\*[^*]+\*$/.test(part)) return <em key={position}>{part.slice(1, -1)}</em>;
            return <Fragment key={position}>{part}</Fragment>;
          })}
        </p>
        ),
      )}
    </div>
  );
}

/** Quiz choices, before and after the answer is known. */
export function Choices({
  name,
  options,
  selected,
  correct,
  disabled,
  onSelect,
}: {
  name: string;
  options: { id: string; label: string }[];
  selected: string | null;
  correct?: string | null;
  disabled?: boolean;
  onSelect?: (id: string) => void;
}) {
  return (
    <fieldset disabled={disabled} className="space-y-2">
      <legend className="sr-only">Choose one answer</legend>
      {options.map((option, index) => {
        const picked = option.id === selected;
        const right = Boolean(correct) && option.id === correct;
        const wrong = Boolean(correct) && picked && !right;
        const tone = right
          ? "border-good bg-good-soft"
          : wrong
            ? "border-bad bg-bad-soft"
            : picked
              ? "border-ink bg-sunken ring-1 ring-ink"
              : "border-line bg-surface";
        return (
          <label
            key={option.id}
            className={`flex items-start gap-3 rounded-xl border px-4 py-3.5 transition-[background-color,border-color,transform] duration-200 active:scale-[0.99] has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-2 has-[:focus-visible]:outline-ink ${tone} ${disabled ? "" : "cursor-pointer hover:border-ink"}`}
          >
            <input
              type="radio"
              className="sr-only"
              name={name}
              checked={picked}
              onChange={() => onSelect?.(option.id)}
            />
            <span aria-hidden="true" className="font-mono text-sm font-medium text-muted">
              {"ABCD"[index]}
            </span>
            <span className="flex-1">{option.label}</span>
            {right ? <Badge tone="good">Correct</Badge> : null}
            {wrong ? <Badge tone="bad">Your answer</Badge> : null}
          </label>
        );
      })}
    </fieldset>
  );
}
