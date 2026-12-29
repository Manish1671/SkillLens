import { describe, expect, it } from "vitest";

import { lastWeeks } from "@/components/skyline";
import { EXAMPLE, EXAMPLE_SCORE } from "@/lib/city/example";
import { along, makeRoute, planCity, STEP, towerFloors } from "@/lib/city/layout";

describe("tower", () => {
  it("lights one floor per point and shares them out by area", () => {
    const floors = towerFloors(EXAMPLE, EXAMPLE_SCORE);
    expect(floors).toHaveLength(100);
    expect(floors.filter(Boolean)).toHaveLength(Math.round(EXAMPLE_SCORE));
    for (const line of EXAMPLE) {
      const lit = floors.filter((floor) => floor === line.key).length;
      expect(Math.abs(lit - line.weight * (line.score ?? 0) * 100)).toBeLessThanOrEqual(1);
    }
  });

  it("stays dark for a student with no score", () => {
    const blank = EXAMPLE.map((line) => ({ ...line, score: null }));
    expect(towerFloors(blank, null).some(Boolean)).toBe(false);
  });
});

describe("routes", () => {
  it("keeps even steps round the corners, so trains hold their speed", () => {
    const { points } = makeRoute([[-20, -6], [-8, -6], [0, 0]]);
    for (let index = 1; index < points.length; index += 1) {
      const step = Math.hypot(points[index].x - points[index - 1].x, points[index].z - points[index - 1].z);
      expect(step).toBeGreaterThan(STEP * 0.9);
      expect(step).toBeLessThan(STEP * 1.1);
    }
  });

  it("never runs off either end", () => {
    const route = makeRoute([[-10, 0], [0, 0]]);
    expect(along(route, -5).x).toBeCloseTo(-10);
    expect(along(route, 999).x).toBeCloseTo(0, 1);
  });
});

describe("city", () => {
  const city = planCity(EXAMPLE, EXAMPLE_SCORE);

  it("gives every skill a building, taller for a better score", () => {
    for (const { line, stations } of city.lines) {
      expect(stations).toHaveLength(line.stations.length);
      const measured = stations.filter((station) => station.state !== "open" && station.score !== null);
      for (const a of measured) {
        for (const b of measured) if (a.score! > b.score!) expect(a.height).toBeGreaterThan(b.height);
      }
    }
  });

  it("keeps ordinary buildings off the tracks and away from the tower", () => {
    const tracks = city.lines.flatMap((item) => item.route.points);
    for (const block of city.blocks) {
      expect(Math.hypot(block.x, block.z)).toBeGreaterThan(4.9);
      expect(tracks.some((point) => Math.hypot(point.x - block.x, point.z - block.z) < 1.5)).toBe(false);
    }
  });
});

describe("activity", () => {
  it("ends on today and adds the sites together", () => {
    const today = new Date(2026, 11, 28);
    const days = lastWeeks({ leetcode: { "2026-12-28": 2 }, github: { "2026-12-28": 3 } }, 4, today);
    expect(days.at(-1)).toMatchObject({ day: "2026-12-28", total: 5 });
  });
});
