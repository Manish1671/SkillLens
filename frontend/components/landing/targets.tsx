"use client";

import { motion } from "motion/react";
import { useState } from "react";

import { AREAS, Roundel } from "@/components/brand";
import { Segmented } from "@/components/ui";
import type { AreaKey } from "@/lib/types";

type Kind = { value: string; label: string; text: string; weights: Record<AreaKey, number> };

/** The same weights the score uses, as shares of 100. */
const KINDS: Kind[] = [
  {
    value: "product",
    label: "Product companies",
    text: "Coding rounds decide most of it, then CS fundamentals.",
    weights: { dsa: 40, core_cs: 25, projects: 15, interview: 10, aptitude: 5, profile: 5 },
  },
  {
    value: "service",
    label: "Service and mass hiring",
    text: "An aptitude test filters most people before any interview.",
    weights: { aptitude: 30, core_cs: 25, interview: 15, dsa: 15, projects: 10, profile: 5 },
  },
  {
    value: "startup",
    label: "Startups",
    text: "What you have built matters most, backed by solid coding.",
    weights: { projects: 35, dsa: 25, core_cs: 15, interview: 15, profile: 10, aptitude: 0 },
  },
];

/** Pick a kind of company, and the subjects race into the order it cares about. */
export function Targets() {
  const [value, setValue] = useState("product");
  const kind = KINDS.find((item) => item.value === value)!;
  const order = [...AREAS].sort((a, b) => kind.weights[b.key] - kind.weights[a.key]);
  return (
    <div>
      <Segmented label="Kind of company" value={value} options={KINDS} onChange={setValue} />
      <p className="mt-5 min-h-7 text-lg">{kind.text}</p>
      <ul className="mt-5 space-y-2.5">
        {order.map((area) => (
          <motion.li
            key={area.key}
            layout
            transition={{ type: "spring", stiffness: 260, damping: 28 }}
            data-area={area.key}
            className="grid grid-cols-[auto_5.5rem_1fr] items-center gap-3"
          >
            <Roundel area={area.key} />
            <span className="font-medium">{area.name}</span>
            <span className="flex items-center gap-3">
              <motion.span
                className="block h-8 rounded-lg bg-tone"
                initial={false}
                animate={{ width: `${kind.weights[area.key] * 2}%` }}
                transition={{ type: "spring", stiffness: 160, damping: 22 }}
              />
              <span className="font-display text-xl font-black tabular-nums">{kind.weights[area.key]}</span>
            </span>
          </motion.li>
        ))}
      </ul>
    </div>
  );
}
