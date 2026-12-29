"use client";

import { useInView } from "motion/react";
import { useEffect, useRef, useState } from "react";

import { Roundel } from "@/components/brand";
import { Flaps } from "@/components/motion";

type Row = { min: string; area: string; text: string };
const DAYS: { day: string; rows: Row[] }[] = [
  { day: "MON", rows: [
    { min: "15", area: "dsa", text: "SLIDING WINDOW" }, { min: "20", area: "core_cs", text: "SQL JOINS" }, { min: "10", area: "interview", text: "ANSWER ALOUD" }, { min: "15", area: "aptitude", text: "PERCENTAGES" },
  ] },
  { day: "TUE", rows: [
    { min: "35", area: "dsa", text: "SOLVE A GRAPH" }, { min: "12", area: "core_cs", text: "DEADLOCKS" }, { min: "20", area: "projects", text: "WRITE README" }, { min: "05", area: "all", text: "REVISION" },
  ] },
  { day: "WED", rows: [
    { min: "50", area: "all", text: "FULL MOCK TEST" }, { min: "15", area: "all", text: "REVIEW MISTAKES" }, { min: "10", area: "profile", text: "FIX RESUME" }, { min: "10", area: "aptitude", text: "TIME AND WORK" },
  ] },
];
const WIDE = 15;

/** Three days of an example plan, turning over on a departure board. */
export function Board() {
  const ref = useRef<HTMLDivElement>(null);
  const seen = useInView(ref, { amount: 0.3 });
  const [index, setIndex] = useState(0);
  useEffect(() => {
    if (!seen || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const timer = setInterval(() => setIndex((old) => (old + 1) % DAYS.length), 5200);
    return () => clearInterval(timer);
  }, [seen]);
  const today = DAYS[index];
  return (
    <div ref={ref} className="night overflow-hidden rounded-3xl p-4 sm:p-8" role="img" aria-label="An example study plan: a few short tasks for each day">
      <div aria-hidden="true">
        <Flaps text={today.day} className="text-3xl sm:text-5xl" />
        <ul className="mt-5 space-y-3 sm:mt-7 sm:space-y-4">
          {today.rows.map((row, order) => (
            <li key={order} className="flex items-center gap-2.5 text-[0.95rem] sm:gap-5 sm:text-2xl lg:text-[2.4rem] xl:text-[3rem]">
              <Flaps text={row.min} start={order * 2} />
              <Roundel area={row.area} className="!h-6 !w-6 sm:!h-9 sm:!w-9 lg:!h-14 lg:!w-14" />
              <Flaps text={row.text.padEnd(WIDE)} start={order * 2 + 2} />
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
