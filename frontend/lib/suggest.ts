import type { AreaLine, Difficulty, ProblemItem, Station } from "@/lib/types";

export type Suggestion = { item: ProblemItem; why: string };
type Place = { station: Station; area: AreaLine["key"]; order: number };

/** Where each skill stands, and which line it is on. */
export function places(lines: AreaLine[]): Map<string, Place> {
  const found = new Map<string, Place>();
  for (const line of lines) {
    for (const station of line.stations) {
      found.set(station.key, { station, area: line.key, order: found.size });
    }
  }
  return found;
}

export const mainSkill = (item: ProblemItem) => item.skills.find((skill) => skill.is_primary) ?? item.skills[0];

const ORDER: Record<Difficulty, number> = { easy: 0, medium: 1, hard: 2 };
const level = (score: number | null) => (score === null || score < 0.45 ? 0 : score < 0.75 ? 1 : 2);

/**
 * What to open next: first what was started, then one that beat you, then the weakest topics,
 * at a difficulty that fits the score there. Never two from the same topic.
 */
export function suggest(items: ProblemItem[], skills: Map<string, Place>, count = 3): Suggestion[] {
  const picked: Suggestion[] = [];
  const used = new Set<string>();
  const add = (item: ProblemItem | undefined, why: string) => {
    const skill = item && mainSkill(item)?.slug;
    if (!item || !skill || used.has(skill) || picked.length >= count) return;
    used.add(skill);
    picked.push({ item, why });
  };
  const open = items.filter((item) => !item.learner_state?.solved);
  add(open.find((item) => item.learner_state?.in_progress), "You started this one");
  add(open.find((item) => item.learner_state?.attempted && !item.learner_state.in_progress), "Not solved yet. Try it again");

  const bySkill = new Map<string, ProblemItem[]>();
  for (const item of open) {
    const skill = mainSkill(item)?.slug;
    if (skill) bySkill.set(skill, [...(bySkill.get(skill) ?? []), item]);
  }
  const rank = (place: Place | undefined) => {
    if (!place) return 3;
    if (place.station.state === "done") return 2;
    return place.station.score === null ? 1 : 0;
  };
  const topics = [...bySkill.keys()].sort((a, b) => {
    const [left, right] = [skills.get(a), skills.get(b)];
    return (
      rank(left) - rank(right) ||
      (left?.station.score ?? 0) - (right?.station.score ?? 0) ||
      (left?.order ?? 0) - (right?.order ?? 0)
    );
  });
  for (const topic of topics) {
    const station = skills.get(topic)?.station;
    const fit = level(station?.score ?? null);
    const [best] = [...bySkill.get(topic)!].sort(
      (a, b) => Math.abs(ORDER[a.difficulty] - fit) - Math.abs(ORDER[b.difficulty] - fit),
    );
    const name = station?.name ?? mainSkill(best)!.name;
    add(best, station?.score == null ? `${name} isn't measured yet` : `You're at ${Math.round(station.score * 100)} in ${name}`);
  }
  return picked;
}
