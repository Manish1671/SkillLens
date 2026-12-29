"use client";

import { Check } from "lucide-react";
import { motion } from "motion/react";
import Link from "next/link";
import type { CSSProperties } from "react";

import type { AreaLine, Station } from "@/lib/types";

const COLUMNS = 5;
const EASE = [0.16, 1, 0.3, 1] as const;
const STATES = { done: "Done", started: "Started", open: "Not started" };

function Train() {
  return (
    <span className="flex gap-0.5" aria-hidden="true">
      {[0, 1].map((car) => (
        <span key={car} className="relative block h-4 w-6 overflow-hidden rounded bg-ink">
          <span className="absolute inset-x-0 bottom-0 h-1 bg-tone" />
          <span className="absolute inset-x-1 top-1 h-1.5 rounded-[1px] bg-surface/70" />
        </span>
      ))}
    </span>
  );
}

/** The score inside a stop, with a ring that closes as the score grows. */
function Dial({ station }: { station: Station }) {
  const share = Math.round((station.score ?? 0) * 100);
  const done = station.state === "done";
  return (
    <span
      className="relative grid h-11 w-11 shrink-0 place-items-center rounded-full ring-4 ring-surface transition-transform duration-300 group-hover:scale-110"
      style={{ background: `conic-gradient(rgb(var(--tone)) ${done ? 100 : share}%, rgb(var(--line)) 0)` }}
    >
      <span
        className={`grid h-[2.1rem] w-[2.1rem] place-items-center rounded-full font-display text-sm font-extrabold tabular-nums ${
          done ? "bg-tone text-tone-on" : station.score === null ? "bg-surface text-muted" : "bg-surface"
        }`}
      >
        {station.score === null ? "–" : `${station.estimated ? "~" : ""}${share}`}
      </span>
      {done ? (
        <span className="absolute -right-1 -top-1 grid h-[1.15rem] w-[1.15rem] place-items-center rounded-full bg-ink text-ink-on ring-2 ring-surface">
          <Check className="h-2.5 w-2.5" strokeWidth={4} aria-hidden="true" />
        </span>
      ) : null}
    </span>
  );
}

/**
 * Every topic of one line, in learning order, as stations on a track that winds down the page.
 * On a phone the track runs straight down.
 */
export function LineRoute({ line }: { line: AreaLine }) {
  const here = line.stations.findIndex((station) => station.state !== "done");
  return (
    <ol className="lg:-mb-5 lg:grid lg:grid-cols-5">
      {line.stations.map((station, index) => {
        const step = index % COLUMNS;
        const back = Math.floor(index / COLUMNS) % 2 === 1;
        const last = index === line.stations.length - 1;
        const turn = step === COLUMNS - 1;
        const paint = station.state === "done" ? "border-tone bg-tone" : "border-tone/25 bg-tone/25";
        const from = back ? "right-1/2" : "left-1/2";
        return (
          <li
            key={station.key}
            className="relative pb-5 last:pb-0 lg:h-[8.25rem] lg:pb-0 lg:[grid-column:var(--column)] lg:[grid-row:var(--row)]"
            style={
              {
                "--column": back ? COLUMNS - step : step + 1,
                "--row": Math.floor(index / COLUMNS) + 1,
              } as CSSProperties
            }
          >
            {last ? null : (
              <>
                <span className={`absolute bottom-0 left-[1.125rem] top-5 w-2 lg:hidden ${paint} ${index === 0 ? "" : "top-0"}`} aria-hidden="true" />
                {turn ? (
                  <motion.span
                    aria-hidden="true"
                    className={`absolute top-[2.9rem] hidden h-[calc(100%+0.5rem)] w-1/2 border-8 !bg-transparent lg:block ${paint} ${from} ${
                      back ? "rounded-l-[2.4rem] !border-r-0" : "rounded-r-[2.4rem] !border-l-0"
                    }`}
                    initial={{ clipPath: "inset(0 0 100% 0)" }}
                    whileInView={{ clipPath: "inset(0 0 0% 0)" }}
                    viewport={{ once: true }}
                    transition={{ duration: 0.4, delay: 0.1 + step * 0.09, ease: EASE }}
                  />
                ) : (
                  <motion.span
                    aria-hidden="true"
                    className={`absolute top-[2.9rem] hidden h-2 w-full lg:block ${paint} ${from}`}
                    style={{ originX: back ? 1 : 0 }}
                    initial={{ scaleX: 0 }}
                    whileInView={{ scaleX: 1 }}
                    viewport={{ once: true }}
                    transition={{ duration: 0.35, delay: 0.1 + step * 0.09, ease: EASE }}
                  />
                )}
              </>
            )}
            <Link
              href={station.href}
              className="group relative flex items-center gap-4 rounded-xl lg:mx-2 lg:flex-col lg:gap-1.5 lg:pt-7 lg:text-center"
            >
              {index === here ? (
                <motion.span
                  className="absolute right-0 lg:right-auto lg:top-1"
                  initial={{ opacity: 0, x: back ? 60 : -60 }}
                  whileInView={{ opacity: 1, x: 0 }}
                  viewport={{ once: true }}
                  transition={{ duration: 1, delay: 0.4, ease: EASE }}
                >
                  <Train />
                </motion.span>
              ) : null}
              <Dial station={station} />
              <span className="font-medium leading-tight group-hover:underline">
                {station.name}
                <span className="sr-only">, {STATES[station.state]}</span>
              </span>
            </Link>
          </li>
        );
      })}
    </ol>
  );
}
