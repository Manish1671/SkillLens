import type { Action, AreaKey, AreaLine, Difficulty } from "@/lib/types";

export const percent = (value: number) => `${Math.round(value * 100)}%`;

/** "2026-03-10" is a calendar day, so read it as local time rather than UTC. */
export function parseDay(value: string): Date {
  const [year, month, day] = value.slice(0, 10).split("-").map(Number);
  return new Date(year, month - 1, day);
}

export function shortDate(value: string): string {
  const date = value.length === 10 ? parseDay(value) : new Date(value);
  return date.toLocaleDateString("en-IN", { day: "numeric", month: "short" });
}

export function isoDay(date: Date): string {
  return [date.getFullYear(), date.getMonth() + 1, date.getDate()]
    .map((part) => String(part).padStart(2, "0"))
    .join("-");
}

export function daysUntil(value: string, now = new Date()): string {
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const days = Math.round((parseDay(value).getTime() - today.getTime()) / 86_400_000);
  if (days === 0) return "Today";
  if (days === 1) return "Tomorrow";
  if (days < 0) return `${-days} ${days === -1 ? "day" : "days"} ago`;
  return `In ${days} days`;
}

export const DIFFICULTY: Record<Difficulty, string> = {
  easy: "Easy",
  medium: "Medium",
  hard: "Hard",
};

export const QUIZ_AREAS: AreaKey[] = ["dsa", "core_cs", "aptitude"];

export function areaHref(key: AreaKey): string {
  if (key === "projects") return "/projects";
  if (key === "interview") return "/interview";
  if (key === "profile") return "/resume";
  return `/mocks?focus=${key}`;
}

export function actionHref(action: Action): string {
  return action.problem_slug ? `/practice/${action.problem_slug}` : areaHref(action.dimension);
}

/** One line on what an area's number means, or what would produce one. */
export function areaNote(line: AreaLine): string {
  if (line.score === null) {
    if (line.key === "projects") return "Add your two best projects";
    if (line.key === "interview") return "Rate three practice answers";
    if (line.key === "profile") return "Connect a profile";
    const seen = line.stations.filter((station) => station.score !== null).length;
    return seen ? `${seen} of ${line.total} skills measured so far` : "Not measured yet";
  }
  if (line.target !== null && line.score < line.target) {
    return `${Math.ceil((line.target - line.score) * 100)} below target`;
  }
  return line.target === null ? "Not part of this target" : "At target";
}

export function duration(minutes: number): string {
  const hours = Math.floor(minutes / 60);
  const rest = Math.round(minutes % 60);
  return [hours ? `${hours} h` : "", rest || !hours ? `${rest} min` : ""].filter(Boolean).join(" ");
}

export const clock = (seconds: number) =>
  `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;

export const plural = (count: number, one: string, many = `${one}s`) =>
  `${count.toLocaleString("en-IN")} ${count === 1 ? one : many}`;
