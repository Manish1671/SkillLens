"use client";

import { motion } from "motion/react";
import { useEffect, useState, type ReactNode } from "react";

import { Count, Flaps } from "@/components/motion";

const EASE = [0.16, 1, 0.3, 1] as const;

/** A share drawn as a ring that fills up, with the number inside. */
export function Ring({
  value,
  label,
  size = 132,
  children,
}: {
  /** 0 to 100. */
  value: number;
  label: string;
  size?: number;
  children?: ReactNode;
}) {
  return (
    <div className="relative shrink-0" style={{ width: size, height: size }} role="img" aria-label={`${label}: ${Math.round(value)}%`}>
      <svg viewBox="0 0 100 100" className="h-full w-full -rotate-90" fill="none" strokeWidth={9} strokeLinecap="round">
        <circle cx="50" cy="50" r="44" className="stroke-line" />
        {value > 0 ? (
          <motion.circle
            cx="50"
            cy="50"
            r="44"
            className="stroke-tone"
            initial={{ pathLength: 0 }}
            whileInView={{ pathLength: Math.min(1, value / 100) }}
            viewport={{ once: true }}
            transition={{ duration: 1.3, ease: EASE }}
          />
        ) : null}
      </svg>
      <span className="absolute inset-0 grid place-items-center text-center font-display font-black leading-none" style={{ fontSize: size * 0.28 }} aria-hidden="true">
        {children ?? (
          <span>
            <Count value={value} />
            <span className="text-[0.55em]">%</span>
          </span>
        )}
      </span>
    </div>
  );
}

/** Progress as a train on its way to the last stop. */
export function Journey({ share, stops = 10, label, area }: { share: number; stops?: number; label: string; area?: string }) {
  const at = Math.max(0, Math.min(1, share));
  return (
    <div className="relative h-9" data-area={area} role="img" aria-label={`${label}: ${Math.round(at * 100)}%`}>
      <span className="absolute inset-x-0 top-6 h-1.5 rounded-full bg-tone/25" />
      <motion.span
        className="absolute left-0 top-6 h-1.5 rounded-full bg-tone"
        initial={{ width: 0 }}
        whileInView={{ width: `${at * 100}%` }}
        viewport={{ once: true }}
        transition={{ duration: 1.5, ease: EASE }}
      />
      {Array.from({ length: stops + 1 }, (_, index) => (
        <span
          key={index}
          className={`absolute top-[1.3rem] h-3.5 w-3.5 -translate-x-1/2 rounded-full border-[3px] bg-surface ${index / stops <= at && at > 0 ? "border-tone" : "border-muted/40"}`}
          style={{ left: `calc(${(index / stops) * 100}% + ${7 - (index / stops) * 14}px)` }}
        />
      ))}
      <motion.span
        className="absolute top-0 flex -translate-x-1/2 gap-0.5"
        initial={{ left: "1.6rem" }}
        whileInView={{ left: `clamp(1.6rem, ${at * 100}%, calc(100% - 1.6rem))` }}
        viewport={{ once: true }}
        transition={{ duration: 1.5, ease: EASE }}
      >
        {[0, 1].map((car) => (
          <span key={car} className="relative block h-4 w-6 overflow-hidden rounded bg-ink">
            <span className="absolute inset-x-0 bottom-0 h-1 bg-tone" />
            <span className="absolute inset-x-1 top-1 h-1.5 rounded-[1px] bg-surface/70" />
          </span>
        ))}
      </motion.span>
    </div>
  );
}

/** Days, hours and minutes to a moment, on split flaps that turn as time passes. */
export function Countdown({ to, className = "text-2xl" }: { to: string; className?: string }) {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 10_000);
    return () => clearInterval(timer);
  }, []);
  const minutes = Math.max(0, Math.floor((Date.parse(to) - now) / 60_000));
  const parts = [
    { label: "days", value: Math.floor(minutes / 1440) },
    { label: "hours", value: Math.floor(minutes / 60) % 24 },
    { label: "min", value: minutes % 60 },
  ];
  return (
    <span className="flex gap-3 sm:gap-4">
      {parts.map((part, index) => (
        <span key={part.label} className="flex flex-col items-center">
          <Flaps text={String(part.value).padStart(2, "0")} start={index * 2} className={className} />
          <span className="mt-1 text-xs text-muted">{part.label}</span>
        </span>
      ))}
    </span>
  );
}
