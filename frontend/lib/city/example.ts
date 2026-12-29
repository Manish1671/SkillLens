import type { AreaKey, AreaLine, StopState } from "@/lib/types";

function line(
  key: AreaKey,
  name: string,
  score: number | null,
  target: number,
  weight: number,
  stations: string[],
  done: number,
  started = 1,
): AreaLine {
  return {
    key,
    name,
    score,
    target,
    weight,
    points: 0,
    points_open: 0,
    proven: 0,
    is_critical: false,
    self_reported: false,
    estimated_count: 0,
    done,
    total: stations.length,
    stations: stations.map((label, index) => {
      const state: StopState = index < done ? "done" : index < done + started ? "started" : "open";
      return {
        key: label,
        name: label,
        state,
        score: state === "open" ? null : state === "done" ? 0.74 + ((index * 7) % 5) / 20 : 0.45,
        estimated: false,
        href: "/register",
        solved: null,
        guide: null,
        results: state === "open" ? 0 : 4,
      };
    }),
  };
}

/** An invented student aiming at product companies, for the pages before sign-in. */
export const EXAMPLE = [
  line("dsa", "DSA", 0.66, 0.7, 0.4, ["Arrays", "Hashing", "Two pointers", "Sliding window", "Binary search", "Linked lists", "Stack", "Trees", "Graphs", "Greedy", "Dynamic programming"], 7, 2),
  line("core_cs", "Core CS", 0.48, 0.6, 0.25, ["SQL basics", "SQL joins", "Transactions", "Operating systems", "Networks", "OOP"], 3),
  line("aptitude", "Aptitude", 0.66, 0.5, 0.05, ["Quantitative", "Logical", "Verbal"], 2),
  line("projects", "Projects", 0.56, 0.6, 0.15, ["Scope", "README", "Live link", "Trade-offs", "Numbers"], 2),
  line("interview", "Interview", 0.3, 0.6, 0.1, ["HR", "Projects", "Core CS", "Design"], 1),
  line("profile", "Profile", 0.8, 0.7, 0.05, ["GitHub", "LeetCode", "LinkedIn", "Resume"], 3),
];
export const EXAMPLE_SCORE = EXAMPLE.reduce((sum, item) => sum + item.weight * (item.score ?? 0), 0) * 100;
