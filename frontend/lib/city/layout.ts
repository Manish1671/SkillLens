import type { AreaKey, AreaLine, Station } from "@/lib/types";

export type Spot = { x: number; z: number };
export type Route = { points: Spot[]; length: number };
export type CityStation = Station & Spot & { building: Spot; height: number; at: number };
export type CityLine = { line: AreaLine; route: Route; covered: number; stations: CityStation[]; next: CityStation | null };
export type Block = Spot & { width: number; depth: number; height: number };
export type City = { lines: CityLine[]; blocks: Block[]; trees: Spot[]; river: Spot[]; floors: (AreaKey | null)[] };

export const STEP = 0.25;
const RANK = { done: 0, started: 1, open: 2 };

/** Corners of each line, from its far end to the tower in the middle. Always 45° bends. */
const CORNERS: Record<AreaKey, [number, number][]> = {
  dsa: [[-37, -6], [-13, -6], [-7, 0], [0, 0]],
  core_cs: [[35, 5], [13, 5], [8, 0], [0, 0]],
  aptitude: [[-25, 14], [-6, 14], [0, 8], [0, 0]],
  projects: [[29, -7], [7, -7], [0, 0]],
  interview: [[20, -15], [6, -15], [0, -9], [0, 0]],
  profile: [[-32, 6], [-6, 6], [0, 0]],
};

export function seeded(seed: number) {
  let state = seed;
  return () => {
    state = (state + 0x6d2b79f5) | 0;
    let value = Math.imul(state ^ (state >>> 15), 1 | state);
    value = (value + Math.imul(value ^ (value >>> 7), 61 | value)) ^ value;
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
}

const between = (a: Spot, b: Spot, share: number): Spot => ({
  x: a.x + (b.x - a.x) * share,
  z: a.z + (b.z - a.z) * share,
});
const distance = (a: Spot, b: Spot) => Math.hypot(a.x - b.x, a.z - b.z);

/** Round the corners, then resample so every point is STEP apart. */
export function makeRoute(corners: [number, number][], radius = 2.4): Route {
  const spots = corners.map(([x, z]) => ({ x, z }));
  const dense: Spot[] = [];
  spots.forEach((spot, index) => {
    const before = spots[index - 1];
    const after = spots[index + 1];
    if (!before || !after) {
      dense.push(spot);
      return;
    }
    const enter = between(spot, before, radius / distance(spot, before));
    const leave = between(spot, after, radius / distance(spot, after));
    for (let part = 0; part <= 12; part += 1) {
      const share = part / 12;
      dense.push(between(between(enter, spot, share), between(spot, leave, share), share));
    }
  });
  const points = [dense[0]];
  let left = STEP;
  for (let index = 1; index < dense.length; index += 1) {
    let from = dense[index - 1];
    let gap = distance(from, dense[index]);
    while (gap >= left) {
      from = between(from, dense[index], left / gap);
      points.push(from);
      gap = distance(from, dense[index]);
      left = STEP;
    }
    left -= gap;
  }
  return { points, length: (points.length - 1) * STEP };
}

/** Where you are after travelling `at` along a route, and which way you face. */
export function along(route: Route, at: number): Spot & { dx: number; dz: number } {
  const place = Math.max(0, Math.min(route.length - 0.001, at)) / STEP;
  const index = Math.floor(place);
  const a = route.points[index];
  const b = route.points[index + 1];
  return { ...between(a, b, place - index), dx: (b.x - a.x) / STEP, dz: (b.z - a.z) / STEP };
}

/** One entry per point of the score: who earned it, or null when nobody has yet. */
export function towerFloors(lines: AreaLine[], score: number | null): (AreaKey | null)[] {
  const total = Math.max(0, Math.min(100, Math.round(score ?? 0)));
  const earned = lines.map((line) => ({ key: line.key, value: line.weight * (line.score ?? 0) }));
  const sum = earned.reduce((all, item) => all + item.value, 0);
  const floors: (AreaKey | null)[] = [];
  let passed = 0;
  for (const item of earned) {
    passed += item.value;
    const upTo = sum ? Math.round((passed / sum) * total) : 0;
    while (floors.length < upTo) floors.push(item.key);
  }
  while (floors.length < 100) floors.push(null);
  return floors;
}

export function planCity(lines: AreaLine[], score: number | null): City {
  const random = seeded(7);
  const placed = lines
    .filter((line) => CORNERS[line.key])
    .map((line): CityLine => {
      const route = makeRoute(CORNERS[line.key]);
      const ordered = [...line.stations].sort((a, b) => RANK[a.state] - RANK[b.state]);
      const last = route.length - 6.5;
      const gap = ordered.length > 1 ? (last - 1) / (ordered.length - 1) : 0;
      const stations = ordered.map((station, index): CityStation => {
        const at = 1 + gap * index;
        const spot = along(route, at);
        const side = index % 2 ? 1 : -1;
        const share = station.score ?? (station.state === "done" ? 0.8 : 0);
        return {
          ...station,
          at,
          x: spot.x,
          z: spot.z,
          building: { x: spot.x - spot.dz * 2.3 * side, z: spot.z + spot.dx * 2.3 * side },
          height: station.state === "open" ? 0.7 : 1.6 + share * 7,
        };
      });
      const reached = stations.filter((station) => station.state === "done").at(-1);
      const complete = stations.length > 0 && stations.every((station) => station.state === "done");
      return {
        line,
        route,
        stations,
        covered: complete ? route.length : (reached?.at ?? 0),
        next: stations.find((station) => station.state !== "done") ?? null,
      };
    });

  const river: Spot[] = [];
  // Long enough that its ends stay out of the frame.
  for (let z = -30; z <= 70; z += 1) river.push({ x: -19 + Math.sin(z * 0.13) * 5 + z * 0.22, z });

  const tracks = placed.flatMap((item) => item.route.points.filter((_, index) => index % 3 === 0));
  const landmarks = placed.flatMap((item) => item.stations.map((station) => station.building));
  const blocks: Block[] = [];
  const trees: Spot[] = [];
  for (let x = -42; x <= 42; x += 2.35) {
    for (let z = -23; z <= 23; z += 2.35) {
      const spot = { x: x + (random() - 0.5) * 0.5, z: z + (random() - 0.5) * 0.5 };
      const reach = (spot.x / 43) ** 2 + (spot.z / 23) ** 2;
      const roll = random();
      const size = random();
      const tall = random();
      if (reach > 0.72 + roll * 0.3) continue;
      if (distance(spot, { x: 0, z: 0 }) < 5) continue;
      if (river.some((bend) => distance(bend, spot) < 2.7)) continue;
      if (tracks.some((point) => distance(point, spot) < 1.75)) continue;
      if (landmarks.some((point) => distance(point, spot) < 1.95)) continue;
      if (roll < 0.17) {
        for (let index = 0; index < 4; index += 1) {
          trees.push({ x: spot.x + (random() - 0.5) * 1.7, z: spot.z + (random() - 0.5) * 1.7 });
        }
        continue;
      }
      blocks.push({
        ...spot,
        width: 1.1 + size * 0.75,
        depth: 1.1 + tall * 0.75,
        height: 0.5 + (1 - reach) * (0.6 + tall ** 2 * 2.6),
      });
    }
  }
  return { lines: placed, blocks, trees, river, floors: towerFloors(lines, score) };
}
