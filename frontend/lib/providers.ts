import { plural } from "@/lib/format";
import type { Account, AccountStats, ProviderKey } from "@/lib/types";

export const PROVIDERS: {
  key: ProviderKey;
  name: string;
  placeholder: string;
  gives: string;
  /** Close to the site's own colour, dark enough for white letters. For its mark only. */
  mark: string;
  initials: string;
}[] = [
  { key: "leetcode", name: "LeetCode", placeholder: "username", gives: "Solved by topic, contest rating, daily activity", mark: "#FFA116", initials: "LC" },
  { key: "github", name: "GitHub", placeholder: "octocat", gives: "Repositories, languages, recent activity", mark: "#24292F", initials: "GH" },
  { key: "codeforces", name: "Codeforces", placeholder: "handle", gives: "Rating history, solved by topic, activity", mark: "#1875AE", initials: "CF" },
  { key: "codechef", name: "CodeChef", placeholder: "username", gives: "Rating history, stars, problems solved", mark: "#5B4638", initials: "CC" },
  { key: "hackerrank", name: "HackerRank", placeholder: "username", gives: "Badges and problems solved", mark: "#12803A", initials: "HR" },
  { key: "geeksforgeeks", name: "GeeksforGeeks", placeholder: "username", gives: "Coding score, streak, problems solved", mark: "#28793C", initials: "GfG" },
];

export const providerName = (key: string) =>
  PROVIDERS.find((provider) => provider.key === key)?.name ?? key;

/** The one number worth showing large, and the detail line under it. */
export function headline(account: Pick<Account, "provider" | "stats">): {
  value: string;
  unit: string;
  detail: string;
} {
  const stats: AccountStats = account.stats;
  if (account.provider === "github") {
    return {
      value: String(stats.repos ?? 0),
      unit: "public repos",
      detail: [
        plural(stats.stars ?? 0, "star"),
        `${stats.active_repos_90d ?? 0} active in 90 days`,
      ].join(" · "),
    };
  }
  const detail: string[] = [];
  if (account.provider === "leetcode") {
    detail.push(`${stats.easy ?? 0} easy, ${stats.medium ?? 0} medium, ${stats.hard ?? 0} hard`);
    if (stats.contests) detail.push(plural(stats.contests, "contest"));
  }
  if (stats.rank) detail.push(stats.rank);
  if (stats.streak) detail.push(`${stats.streak} day streak`);
  if (stats.coding_score) detail.push(`coding score ${stats.coding_score}`);
  if (stats.max_rating) detail.push(`best ${stats.max_rating}`);
  if (stats.rating) {
    if (stats.solved) detail.unshift(`${stats.solved} solved`);
    return { value: String(stats.rating), unit: "rating", detail: detail.join(" · ") };
  }
  if (stats.solved !== undefined) {
    return { value: String(stats.solved), unit: "solved", detail: detail.join(" · ") };
  }
  return { value: "–", unit: "no rating yet", detail: detail.join(" · ") };
}
