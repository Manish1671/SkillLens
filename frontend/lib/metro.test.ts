import { describe, expect, it } from "vitest";

import { layoutMetro } from "@/lib/metro";
import type { AreaLine, StopState } from "@/lib/types";

const line = (key: string, weight: number, states: StopState[]) =>
  ({
    key,
    name: key,
    weight,
    stations: states.map((state, index) => ({ key: `${index}`, name: `${index}`, state })),
  }) as unknown as AreaLine;

const lines = [
  line("dsa", 0.4, ["open", "done", "started", "done"]),
  line("core_cs", 0.25, ["done", "done"]),
  line("aptitude", 0.05, ["open"]),
  line("projects", 0.15, []),
];

describe("metro layout", () => {
  it("puts finished stations first and keeps every station before the bend", () => {
    const { lines: placed, hub } = layoutMetro(lines, 1000);
    expect(placed[0].stations.map((stop) => stop.state)).toEqual(["done", "done", "started", "open"]);
    expect(placed[0].next?.state).toBe("started");
    for (const item of placed) {
      const xs = item.stations.map((stop) => stop.x);
      expect(xs).toEqual([...xs].sort((a, b) => a - b));
      expect(Math.max(0, ...xs)).toBeLessThan(hub.x - hub.r);
      expect(item.path).not.toContain("NaN");
    }
  });

  it("covers the line up to the last finished station, and all of it when complete", () => {
    const [dsa, core, aptitude, projects] = layoutMetro(lines, 1000).lines;
    expect(dsa.covered).toBeGreaterThan(0.1);
    expect(dsa.covered).toBeLessThan(0.6);
    expect([core.covered, aptitude.covered, projects.covered]).toEqual([1, 0, 0]);
    expect(dsa.width).toBeGreaterThan(aptitude.width);
  });
});
