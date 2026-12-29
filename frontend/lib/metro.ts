import type { AreaLine, Station } from "@/lib/types";

export const ROW = 58;
const TOP = 34;
const LABEL_WIDTH = 176;
const HUB_RADIUS = 58;
const TRACK_GAP = 15;
const CORNER = 14;

export type Point = { x: number; y: number };
export type PlacedStation = Station & Point;
export type PlacedLine = {
  line: AreaLine;
  y: number;
  width: number;
  stations: PlacedStation[];
  path: string;
  /** Share of the path, from the left, that is behind you. */
  covered: number;
  next: PlacedStation | null;
};
export type MetroLayout = { height: number; hub: Point & { r: number }; lines: PlacedLine[] };

const RANK = { done: 0, started: 1, open: 2 };

/** Lines run left to right, bend at 45°, and all end at the score. */
export function layoutMetro(lines: AreaLine[], width: number): MetroLayout {
  const height = TOP * 2 + (lines.length - 1) * ROW;
  const middle = height / 2;
  const hub = { x: width - HUB_RADIUS - 8, y: middle, r: HUB_RADIUS };
  const entry = (index: number) => middle + (index - (lines.length - 1) / 2) * TRACK_GAP;
  const steepest = Math.max(
    ...lines.map((_, index) => Math.abs(TOP + index * ROW - entry(index))),
    0,
  );
  // Bends finish at the same x, just before the hub.
  const bendEnd = hub.x - HUB_RADIUS - 18;
  const lastStation = bendEnd - steepest - CORNER;

  return {
    height,
    hub,
    lines: lines.map((line, index) => {
      const y = TOP + index * ROW;
      const end = entry(index);
      const drop = Math.abs(end - y);
      const down = Math.sign(end - y);
      const bendStart = bendEnd - drop;
      const corner = Math.min(CORNER, drop / 2);
      const slant = corner * Math.SQRT1_2;
      const path = drop
        ? `M${LABEL_WIDTH} ${y}H${bendStart - corner}Q${bendStart} ${y} ${bendStart + slant} ${y + down * slant}` +
          `L${bendEnd - slant} ${end - down * slant}Q${bendEnd} ${end} ${bendEnd + corner} ${end}H${hub.x}`
        : `M${LABEL_WIDTH} ${y}H${hub.x}`;
      const ordered = [...line.stations].sort((a, b) => RANK[a.state] - RANK[b.state]);
      const first = LABEL_WIDTH + 14;
      const gap = ordered.length > 1 ? (lastStation - first) / (ordered.length - 1) : 0;
      const stations = ordered.map((station, position) => ({
        ...station,
        x: first + gap * position,
        y,
      }));
      const reached = stations.filter((station) => station.state === "done").at(-1);
      const length = bendStart - LABEL_WIDTH + drop * Math.SQRT2 + (hub.x - bendEnd);
      const complete = stations.length > 0 && stations.every((station) => station.state === "done");
      return {
        line,
        y,
        // Thicker lines count for more of the score.
        width: 4 + Math.min(1, line.weight / 0.4) * 8,
        stations,
        path,
        covered: complete ? 1 : reached ? (reached.x - LABEL_WIDTH) / length : 0,
        next: stations.find((station) => station.state !== "done") ?? null,
      };
    }),
  };
}
