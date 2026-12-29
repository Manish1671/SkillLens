import type { CityLine } from "@/lib/city/layout";
import type { Shot } from "@/lib/city/scene";

const HALF_VIEW = Math.tan((13 * Math.PI) / 180);

/** The whole city. On tall screens it turns, so the long side runs away from you. */
export function overview(aspect: number, shift: Partial<Shot> = {}): Shot {
  if (aspect < 1.15) {
    return { x: 0, y: 3, z: 0, distance: Math.min(180, 25 / (HALF_VIEW * aspect)), yaw: -0.95, pitch: 0.66, ...shift };
  }
  if (aspect < 1.9) {
    return { x: 0, y: 3, z: 0, distance: 33 / (HALF_VIEW * aspect), yaw: -0.5, pitch: 0.66, ...shift };
  }
  return { x: 0, y: 2, z: 0, distance: Math.max(74, 40 / (HALF_VIEW * aspect)), yaw: -0.32, pitch: 0.55, ...shift };
}

/** One line up close, from its far end to the tower. */
export function closeUp(item: CityLine, aspect: number, shift: Partial<Shot> = {}): Shot {
  const xs = item.stations.map((station) => station.x);
  const zs = item.stations.map((station) => station.z);
  const left = Math.min(...xs);
  const right = Math.max(...xs);
  const reach = (right - left) / 2 + 5;
  return {
    x: (left + right) / 2,
    y: 2.4,
    z: (Math.min(...zs) + Math.max(...zs)) / 2,
    distance: Math.max(38, Math.min(130, reach / (HALF_VIEW * aspect))),
    yaw: left + right < 0 ? 0.3 : -0.3,
    pitch: 0.5,
    ...shift,
  };
}
