"use client";

import { motion } from "motion/react";
import Link from "next/link";
import { useState } from "react";

import { Roundel } from "@/components/brand";
import { areaHref, areaNote } from "@/lib/format";
import type { AreaLine } from "@/lib/types";

const SIZE = 340;
const MIDDLE = SIZE / 2;
const REACH = 112;
const FULL = [0.25, 0.5, 0.75, 1];

/** All six areas at once: your shape against the shape the target asks for. */
export function Radar({ lines }: { lines: AreaLine[] }) {
  const [active, setActive] = useState<string | null>(null);
  const spot = (index: number, share: number) => {
    const angle = (index / lines.length) * Math.PI * 2 - Math.PI / 2;
    return { x: MIDDLE + Math.cos(angle) * REACH * share, y: MIDDLE + Math.sin(angle) * REACH * share };
  };
  const shape = (share: (line: AreaLine) => number) =>
    `M${lines.map((line, index) => spot(index, share(line))).map(({ x, y }) => `${x.toFixed(1)} ${y.toFixed(1)}`).join("L")}Z`;
  const point = `M${lines.map(() => `${MIDDLE} ${MIDDLE}`).join("L")}Z`;
  const current = lines.find((line) => line.key === active);

  return (
    <div className="flex flex-1 flex-col">
      <div className="relative mx-auto w-full max-w-[23rem]">
        <svg viewBox={`0 0 ${SIZE} ${SIZE}`} className="block w-full overflow-visible" role="img" aria-label={lines.map((line) => `${line.name}: ${line.score === null ? "not measured" : Math.round(line.score * 100)}${line.target ? `, target ${Math.round(line.target * 100)}` : ""}`).join(". ")}>
          {FULL.map((share) => (
            <path key={share} d={shape(() => share)} fill="none" className="stroke-line" />
          ))}
          {lines.map((line, index) => {
            const end = spot(index, 1);
            return <path key={line.key} d={`M${MIDDLE} ${MIDDLE}L${end.x} ${end.y}`} className="stroke-line" />;
          })}
          <motion.path
            initial={{ d: point }}
            whileInView={{ d: shape((line) => line.target ?? 0) }}
            viewport={{ once: true }}
            transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
            fill="none"
            strokeWidth={2}
            strokeDasharray="5 5"
            strokeLinejoin="round"
            className="stroke-muted"
          />
          <motion.path
            initial={{ d: point }}
            whileInView={{ d: shape((line) => Math.max(0.02, line.score ?? 0)) }}
            viewport={{ once: true }}
            transition={{ type: "spring", stiffness: 60, damping: 11, delay: 0.25 }}
            strokeWidth={3}
            strokeLinejoin="round"
            className="fill-ink/10 stroke-ink"
          />
          {lines.map((line, index) => {
            const end = spot(index, Math.max(0.02, line.score ?? 0));
            return (
              <motion.circle
                key={line.key}
                data-area={line.key}
                initial={{ cx: MIDDLE, cy: MIDDLE }}
                whileInView={{ cx: end.x, cy: end.y }}
                viewport={{ once: true }}
                transition={{ type: "spring", stiffness: 60, damping: 11, delay: 0.25 }}
                r={active === line.key ? 9 : 6.5}
                strokeWidth={3}
                className="fill-tone stroke-surface"
              />
            );
          })}
        </svg>
        {lines.map((line, index) => {
          const place = spot(index, 1.3);
          return (
            <Link
              key={line.key}
              href={areaHref(line.key)}
              aria-label={`${line.name}. ${areaNote(line)}`}
              onMouseEnter={() => setActive(line.key)}
              onMouseLeave={() => setActive(null)}
              onFocus={() => setActive(line.key)}
              onBlur={() => setActive(null)}
              className="absolute -translate-x-1/2 -translate-y-1/2 rounded-full transition-transform duration-300 hover:scale-125"
              style={{ left: `${(place.x / SIZE) * 100}%`, top: `${(place.y / SIZE) * 100}%` }}
            >
              <Roundel area={line.key} />
            </Link>
          );
        })}
      </div>
      <p className="mt-3 flex min-h-10 items-center justify-center gap-5 text-center text-sm text-muted">
        {current ? (
          <span>
            <span className="font-medium text-ink">
              {current.name}: {current.score === null ? "–" : Math.round(current.score * 100)}
              {current.target ? ` of ${Math.round(current.target * 100)}` : ""}
            </span>
            . {areaNote(current)}
          </span>
        ) : (
          <>
            <span className="flex items-center gap-2">
              <span className="h-[3px] w-5 rounded bg-ink" /> You
            </span>
            <span className="flex items-center gap-2">
              <span className="w-5 border-t-2 border-dashed border-muted" /> Target
            </span>
          </>
        )}
      </p>
    </div>
  );
}
