import { describe, expect, it } from "vitest";

import { areaNote, daysUntil, duration } from "@/lib/format";
import { headline } from "@/lib/providers";
import type { AreaLine } from "@/lib/types";

const area = (extra: Partial<AreaLine>): AreaLine => ({
  key: "dsa",
  name: "DSA",
  score: 0.5,
  target: 0.7,
  weight: 0.4,
  is_critical: true,
  self_reported: false,
  done: 3,
  total: 9,
  points: 20,
  points_open: 8,
  proven: 12,
  estimated_count: 0,
  stations: [0.4, 0.6, null].map((score, index) => ({
    key: `s${index}`,
    name: `Skill ${index}`,
    state: score === null ? "open" : "started",
    score,
    estimated: false,
    href: "/skills/x",
    solved: null,
    guide: null,
    results: 0,
  })),
  ...extra,
});

describe("dates", () => {
  const now = new Date(2026, 2, 10, 23, 30);
  it("counts calendar days, whatever the time", () => {
    expect(daysUntil("2026-03-10", now)).toBe("Today");
    expect(daysUntil("2026-03-11", now)).toBe("Tomorrow");
    expect(daysUntil("2026-03-09", now)).toBe("1 day ago");
    expect(daysUntil("2026-04-01", now)).toBe("In 22 days");
  });

  it("writes durations the way people say them", () => {
    expect([0, 45, 60, 95].map(duration)).toEqual(["0 min", "45 min", "1 h", "1 h 35 min"]);
  });
});

describe("areaNote", () => {
  it("separates unmeasured, below and at target", () => {
    expect(areaNote(area({}))).toBe("20 below target");
    expect(areaNote(area({ score: 0.7 }))).toBe("At target");
    expect(areaNote(area({ score: null, stations: [] }))).toBe("Not measured yet");
    expect(areaNote(area({ score: null }))).toBe("2 of 9 skills measured so far");
  });
});

describe("headline", () => {
  it("prefers a rating and falls back to problems solved", () => {
    const solved = { easy: 60, medium: 50, hard: 10, solved: 120 };
    expect(headline({ provider: "leetcode", stats: { ...solved, rating: 1712 } })).toMatchObject({
      value: "1712",
      unit: "rating",
    });
    expect(headline({ provider: "leetcode", stats: solved })).toMatchObject({
      value: "120",
      unit: "solved",
    });
    expect(headline({ provider: "codeforces", stats: {} }).unit).toBe("no rating yet");
  });
});
