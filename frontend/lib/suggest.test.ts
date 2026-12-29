import { expect, it } from "vitest";

import { places, suggest } from "@/lib/suggest";
import type { AreaLine, Difficulty, ProblemItem } from "@/lib/types";

const problem = (slug: string, skill: string, difficulty: Difficulty, state: Partial<ProblemItem["learner_state"]> = {}) =>
  ({
    slug,
    difficulty,
    skills: [{ slug: skill, name: skill, is_primary: true }],
    learner_state: { attempted: false, solved: false, in_progress: false, ...state },
  }) as ProblemItem;

const skills = places([
  {
    key: "dsa",
    stations: [
      { key: "arrays", name: "Arrays", score: 0.9, state: "done" },
      { key: "graphs", name: "Graphs", score: 0.2, state: "started" },
      { key: "heaps", name: "Heaps", score: 0.6, state: "started" },
      { key: "tries", name: "Tries", score: null, state: "open" },
    ],
  },
] as unknown as AreaLine[]);

it("starts with the weakest topic, at a difficulty that fits", () => {
  const items = [
    problem("a", "arrays", "easy"),
    problem("t", "tries", "easy"),
    problem("h-hard", "heaps", "hard"),
    problem("h", "heaps", "medium"),
    problem("g-hard", "graphs", "hard"),
    problem("g", "graphs", "easy"),
  ];
  const next = suggest(items, skills);
  expect(next.map(({ item }) => item.slug)).toEqual(["g", "h", "t"]);
  expect(next.map(({ why }) => why)).toEqual(["You're at 20 in Graphs", "You're at 60 in Heaps", "Tries isn't measured yet"]);
});

it("puts unfinished work first, skips solved problems and repeats no topic", () => {
  const items = [
    problem("g1", "graphs", "easy", { attempted: true }),
    problem("g2", "graphs", "easy"),
    problem("h1", "heaps", "medium", { solved: true, attempted: true }),
    problem("a1", "arrays", "hard", { attempted: true, in_progress: true }),
  ];
  expect(suggest(items, skills).map(({ item }) => item.slug)).toEqual(["a1", "g1"]);
});

it("still suggests something before any score is loaded", () => {
  expect(suggest([problem("g", "graphs", "easy")], new Map())).toHaveLength(1);
});
