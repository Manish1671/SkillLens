"use client";

import { Check } from "lucide-react";
import { useInView } from "motion/react";
import { useEffect, useRef, useState, type ComponentType } from "react";

import type { AreaKey } from "@/lib/types";

/** Counts from 0 to `steps` while on screen, then starts over. */
function useSteps(steps: number, every: number, rest = 14) {
  const ref = useRef<HTMLDivElement>(null);
  const seen = useInView(ref, { amount: 0.4 });
  const [step, setStep] = useState(0);
  useEffect(() => {
    if (!seen) return;
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setStep(steps);
      return;
    }
    const timer = setInterval(() => setStep((old) => (old >= steps + rest ? 0 : old + 1)), every);
    return () => clearInterval(timer);
  }, [seen, steps, every, rest]);
  return [ref, Math.min(step, steps)] as const;
}

const CODE = `def two_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return [seen[target - n], i]
        seen[n] = i`;

function Coding() {
  const [ref, step] = useSteps(CODE.length + 24, 28, 90);
  const passed = Math.max(0, Math.floor((step - CODE.length) / 6));
  return (
    <div ref={ref}>
      <pre className="h-[10.5rem] overflow-hidden rounded-xl bg-[#11131a] p-4 font-mono text-[12.5px] leading-relaxed text-white">
        {CODE.slice(0, step)}
        <span className="caret" />
      </pre>
      <ul className="mt-3 flex gap-2 text-sm font-medium">
        {[1, 2, 3, 4].map((test) => (
          <li
            key={test}
            className={`flex flex-1 items-center justify-center gap-1 rounded-lg py-1.5 transition-all duration-300 ${passed >= test ? "bg-white text-[#0a744a]" : "bg-white/20"}`}
          >
            {passed >= test ? <Check className="h-4 w-4" strokeWidth={3} aria-hidden="true" /> : null}
            Test {test}
          </li>
        ))}
      </ul>
    </div>
  );
}

const ROWS = [["Asha", "DBMS", "91"], ["Ravi", "Networks", "87"], ["Meera", "OS", "84"]];

function Sql() {
  const [ref, step] = useSteps(ROWS.length + 2, 420, 6);
  return (
    <div ref={ref}>
      <pre className="overflow-hidden rounded-xl bg-[#11131a] p-4 font-mono text-[12.5px] leading-relaxed text-white">
        {"SELECT name, topic, MAX(score)\nFROM results GROUP BY topic;"}
      </pre>
      <table className="mt-3 w-full overflow-hidden rounded-xl bg-white text-left text-sm text-[#141518]">
        <tbody>
          {ROWS.map((row, index) => (
            <tr
              key={row[0]}
              className={`border-b border-black/10 transition-all duration-300 last:border-0 ${step > index + 1 ? "" : "-translate-x-3 opacity-0"}`}
            >
              {row.map((cell) => (
                <td key={cell} className="px-4 py-2 last:text-right last:font-mono">
                  {cell}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Timer() {
  const [ref, step] = useSteps(60, 90, 10);
  const left = 900 - step * 11;
  return (
    <div ref={ref} className="flex items-center gap-5">
      <svg viewBox="0 0 100 100" className="h-28 w-28 shrink-0 -rotate-90" fill="none" strokeWidth={9} aria-hidden="true">
        <circle cx="50" cy="50" r="43" stroke="currentColor" opacity={0.25} />
        <circle
          cx="50" cy="50" r="43" stroke="currentColor" strokeLinecap="round" pathLength={1}
          strokeDasharray="1 1" strokeDashoffset={step / 72} className="transition-[stroke-dashoffset] duration-100 ease-linear"
        />
      </svg>
      <div>
        <p className="font-display text-5xl font-black tabular-nums leading-none">
          {Math.floor(left / 60)}:{String(left % 60).padStart(2, "0")}
        </p>
        <p className="mt-2 font-medium">Question {1 + Math.floor(step / 5)} of 15</p>
      </div>
    </div>
  );
}

const ASKED = ["Why this database, and not another?", "What breaks at 10,000 users?", "Which part did you write yourself?"];

function Questions() {
  const [ref, step] = useSteps(4, 700, 4);
  return (
    <div ref={ref} className="space-y-2">
      {ASKED.map((question, index) => (
        <p
          key={question}
          className={`w-fit rounded-2xl rounded-bl-sm bg-white px-4 py-2.5 text-sm font-medium text-[#141518] transition-all duration-500 ${step > index ? "" : "translate-y-3 scale-95 opacity-0"}`}
        >
          {question}
        </p>
      ))}
    </div>
  );
}

function Recording() {
  return (
    <div className="flex items-center gap-4">
      <span className="flex items-center gap-2 font-mono text-lg font-semibold">
        <span className="rec h-3 w-3 rounded-full bg-white" /> 1:24
      </span>
      <span className="flex h-16 flex-1 items-center gap-[3px]" aria-hidden="true">
        {Array.from({ length: 34 }, (_, index) => (
          <span
            key={index}
            className="voice w-full rounded-full bg-white"
            style={{ height: `${Math.round(24 + Math.abs(Math.sin(index * 1.7)) * 76)}%`, animationDelay: `${-((index * 137) % 900)}ms` }}
          />
        ))}
      </span>
    </div>
  );
}

const STAGES = ["Applied", "Online test", "Interview", "Offer"];

function Stages() {
  const [ref, step] = useSteps(4, 850, 2);
  return (
    <div ref={ref}>
      <p className="font-medium">Example Bank, software engineer</p>
      <ol className="mt-4 grid grid-cols-4">
        {STAGES.map((stage, index) => (
          <li key={stage} className="relative text-center text-xs font-medium">
            {index ? (
              <span className="absolute right-1/2 top-[9px] h-1.5 w-full bg-white/25" aria-hidden="true">
                <span className={`block h-full origin-left bg-white transition-transform duration-500 ${step > index ? "" : "scale-x-0"}`} />
              </span>
            ) : null}
            <span
              className={`relative mx-auto mb-2 block h-6 w-6 rounded-full border-4 border-white transition-colors delay-300 duration-300 ${step > index ? "bg-white" : "bg-tone"}`}
              aria-hidden="true"
            />
            {stage}
          </li>
        ))}
      </ol>
    </div>
  );
}

/** A small moving picture of what each part of the site does. */
export const VIGNETTES: Record<AreaKey, ComponentType> = {
  dsa: Coding,
  core_cs: Sql,
  aptitude: Timer,
  projects: Questions,
  interview: Recording,
  profile: Stages,
};
