"use client";

import { animate, useInView, useReducedMotion } from "motion/react";
import { useEffect, useMemo, useRef, useState } from "react";

import { isoDay, plural, shortDate } from "@/lib/format";
import { providerName } from "@/lib/providers";

type Day = { day: string; total: number; week: number; weekday: number };

/** The last `weeks` weeks as days, starting on a Monday and ending today. */
export function lastWeeks(activity: Record<string, Record<string, number>>, weeks: number, today = new Date()): Day[] {
  const back = ((today.getDay() + 6) % 7) + (weeks - 1) * 7;
  return Array.from({ length: back + 1 }, (_, index) => {
    const day = isoDay(new Date(today.getFullYear(), today.getMonth(), today.getDate() - back + index));
    return {
      day,
      week: Math.floor(index / 7),
      weekday: index % 7,
      total: Object.values(activity).reduce((sum, site) => sum + (site[day] ?? 0), 0),
    };
  });
}

// One step along the weeks, and one step along the weekdays, in drawing units.
const ACROSS = { x: 21, y: -4.2 };
const DEEP = { x: 9.5, y: 8 };
const SIZE = 0.8;
// Roof, front and side for quiet to busy days: a dark block, then warmer and warmer light.
const SHADES = [
  ["#2a3040", "#1e2330", "#191d28"],
  ["#8a6a3c", "#5f4a2c", "#4a3a24"],
  ["#c8923f", "#8f6730", "#6d4f27"],
  ["#f2b450", "#b57f33", "#8b6129"],
  ["#ffd98a", "#dea04a", "#ab7636"],
];
const level = (total: number) => (total === 0 ? 0 : total < 3 ? 1 : total < 6 ? 2 : total < 12 ? 3 : 4);
const path = (points: [number, number][]) => `M${points.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join("L")}Z`;

/** Six months of practice on every site, as a street at night. Busier days are taller and brighter. */
export function Skyline({ activity, weeks = 26 }: { activity: Record<string, Record<string, number>>; weeks?: number }) {
  const frame = useRef<HTMLElement>(null);
  const seen = useInView(frame, { once: true, amount: 0.35 });
  const still = useReducedMotion();
  const [grown, setGrown] = useState(0);
  const [active, setActive] = useState<Day | null>(null);
  const days = useMemo(() => lastWeeks(activity, weeks), [activity, weeks]);
  const drawn = useMemo(() => [...days].sort((a, b) => b.week - a.week || a.weekday - b.weekday), [days]);
  const total = days.reduce((sum, day) => sum + day.total, 0);
  const months = useMemo(
    () =>
      days
        .filter((day) => day.weekday === 6 && Number(day.day.slice(8)) <= 7)
        .map((day) => ({ week: day.week, label: new Date(`${day.day}T12:00`).toLocaleDateString("en-IN", { month: "short" }) })),
    [days],
  );

  useEffect(() => {
    if (still) {
      setGrown(1);
      return;
    }
    if (!seen) return;
    const controls = animate(0, 1, { duration: 1.7, ease: "linear", onUpdate: setGrown });
    return () => controls.stop();
  }, [seen, still]);

  const base = { x: 10, y: 60 + weeks * -ACROSS.y };
  const width = base.x + weeks * ACROSS.x + 7 * DEEP.x + 8;
  const height = base.y + 7 * DEEP.y + 22;
  const parts = active ? Object.entries(activity).filter(([, site]) => site[active.day]) : [];

  return (
    <figure ref={frame}>
      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="block w-full"
        role="img"
        aria-label={`${plural(total, "activity", "activities")} on ${plural(days.filter((day) => day.total).length, "day")} in the last ${weeks} weeks`}
        onMouseLeave={() => setActive(null)}
      >
        {drawn.map((day) => {
          const x = base.x + day.week * ACROSS.x + day.weekday * DEEP.x;
          const y = base.y + day.week * ACROSS.y + day.weekday * DEEP.y;
          // Buildings rise in a wave from the oldest week to today.
          const wave = Math.max(0, Math.min(1, grown * 2 - day.week / weeks));
          const rise = 1 - (1 - wave) ** 3;
          const tall = 2.5 + Math.min(52, Math.sqrt(day.total) * 11) * rise;
          const shade = SHADES[level(day.total)];
          const [ax, ay] = [ACROSS.x * SIZE, ACROSS.y * SIZE];
          const [dx, dy] = [DEEP.x * SIZE, DEEP.y * SIZE];
          const here = active?.day === day.day;
          return (
            <g key={day.day} onMouseEnter={() => setActive(day)}>
              <path d={path([[x, y - tall], [x + dx, y + dy - tall], [x + dx, y + dy], [x, y]])} fill={shade[2]} />
              <path d={path([[x + dx, y + dy - tall], [x + dx + ax, y + dy + ay - tall], [x + dx + ax, y + dy + ay], [x + dx, y + dy]])} fill={shade[1]} />
              <path
                d={path([[x, y - tall], [x + ax, y + ay - tall], [x + ax + dx, y + ay + dy - tall], [x + dx, y + dy - tall]])}
                fill={here ? "#ffffff" : shade[0]}
              />
            </g>
          );
        })}
        {months.map((month) => (
          <text
            key={month.label}
            x={base.x + month.week * ACROSS.x + 7 * DEEP.x}
            y={base.y + month.week * ACROSS.y + 7 * DEEP.y + 14}
            fontSize="12"
            fill="#a0a6b6"
          >
            {month.label}
          </text>
        ))}
      </svg>
      <figcaption className="mt-2 flex min-h-5 flex-wrap items-center justify-between gap-x-4 gap-y-1 text-sm text-muted">
        <span>
          {active
            ? `${shortDate(active.day)}: ${
                parts.length
                  ? parts.map(([site, map]) => `${map[active.day]} on ${site === "skilllens" ? "SkillLens" : providerName(site)}`).join(", ")
                  : "nothing"
              }`
            : `${plural(total, "submission or commit", "submissions and commits")} in ${weeks} weeks`}
        </span>
        <span className="flex shrink-0 items-center gap-1 text-xs" aria-hidden="true">
          Less
          {SHADES.map(([roof]) => (
            <span key={roof} className="h-2.5 w-2.5 rounded-[2px]" style={{ background: roof }} />
          ))}
          More
        </span>
      </figcaption>
    </figure>
  );
}
