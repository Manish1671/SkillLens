"use client";

import { motion } from "motion/react";
import Link from "next/link";
import { toast } from "sonner";

import { Roundel } from "@/components/brand";
import { celebrate } from "@/components/motion";
import { api } from "@/lib/api";
import { duration } from "@/lib/format";
import type { PlanTask } from "@/lib/types";

const isExternal = (href: string) => href.startsWith("http");

/** Opens our own pages in place and other sites in a new tab. */
export function SmartLink({
  href,
  className,
  area,
  children,
}: {
  href: string;
  className?: string;
  area?: string;
  children: React.ReactNode;
}) {
  return isExternal(href) ? (
    <a href={href} target="_blank" rel="noopener noreferrer" className={className} data-area={area}>
      {children}
    </a>
  ) : (
    <Link href={href} className={className} data-area={area}>
      {children}
    </Link>
  );
}

/** Ticks a task at once, celebrates it, and puts it back if the save fails. */
export function useToggleTask(task: PlanTask, onChange: (task: PlanTask) => void) {
  const done = Boolean(task.done_at);
  return async (from: Element) => {
    onChange({ ...task, done_at: done ? null : new Date().toISOString() });
    if (!done) celebrate(from);
    try {
      onChange(
        await api<PlanTask>(`/me/plan/tasks/${task.id}`, { method: "PUT", body: { done: !done } }),
      );
    } catch (cause) {
      onChange(task);
      toast.error(cause instanceof Error ? cause.message : "That did not save.");
    }
  };
}

/** The round tick box of a task, in the colour of its area. */
export function TaskCheck({ task, onChange }: { task: PlanTask; onChange: (task: PlanTask) => void }) {
  const done = Boolean(task.done_at);
  const toggle = useToggleTask(task, onChange);
  return (
    <button
      type="button"
      role="checkbox"
      aria-checked={done}
      aria-label={task.title}
      onClick={(event) => void toggle(event.currentTarget)}
      className={`grid h-7 w-7 shrink-0 place-items-center rounded-full border-[3px] transition-[background-color,transform] duration-200 active:scale-75 ${
        done ? "border-tone bg-tone text-tone-on" : "border-tone/70 hover:bg-tone/25"
      }`}
    >
      {done ? (
        <svg viewBox="0 0 16 16" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <motion.path d="M3 8.5l3.4 3.4L13 4.8" initial={{ pathLength: 0 }} animate={{ pathLength: 1 }} transition={{ duration: 0.3 }} />
        </svg>
      ) : null}
    </button>
  );
}

export function PlanTaskRow({
  task,
  onChange,
}: {
  task: PlanTask;
  onChange: (task: PlanTask) => void;
}) {
  const done = Boolean(task.done_at);

  return (
    <li data-area={task.area} className="flex items-start gap-3 py-3">
      <TaskCheck task={task} onChange={onChange} />
      <SmartLink href={task.href} className="group min-w-0 flex-1">
        <span
          className={`block font-medium group-hover:underline ${done ? "text-muted line-through decoration-muted/50" : ""}`}
        >
          {task.title}
        </span>
        <span className="block text-sm text-muted">
          {done && task.auto_done ? "Ticked for you: you already did this" : task.detail}
        </span>
      </SmartLink>
      <span className="flex shrink-0 items-center gap-2 pt-0.5 text-sm tabular-nums text-muted">
        {duration(task.minutes)}
        <Roundel area={task.area} size="sm" className="hidden sm:grid" />
      </span>
    </li>
  );
}
