"""What practice on other sites says about a skill, and how much is usually enough. Pure.

The guide numbers are SkillLens study targets, not official requirements of any company.
"""

from datetime import date, timedelta

# Problems per pattern that most people need before it feels routine.
SKILL_GUIDE: dict[str, int] = {
    "arrays": 30,
    "hashing": 20,
    "two-pointers": 12,
    "sliding-window": 10,
    "prefix-sum": 8,
    "linked-lists": 10,
    "stack": 12,
    "queue": 5,
    "trees": 20,
    "graphs": 15,
    "binary-search": 12,
    "intervals": 5,
    "greedy": 10,
    "dynamic-programming": 20,
}
# How far each target needs to go along that guide, and the contest rating worth aiming for.
TARGET_SCALE = {"product-sde": 1.0, "startup-fullstack": 0.6, "service-sde": 0.4}
CONTEST_GUIDE = {"product-sde": {"leetcode": 1700, "codeforces": 1300, "codechef": 1700}}
DEFAULT_SCALE = 0.7

ESTIMATE_CAP = 0.75
MIN_SOLVED_FOR_ESTIMATE = 3
ESTIMATE_CONFIDENCE = 0.4
ESTIMATE_EVIDENCE = 2


def guide_for(skill_slug: str, target_slug: str | None) -> int | None:
    full = SKILL_GUIDE.get(skill_slug)
    if full is None:
        return None
    return max(3, round(full * TARGET_SCALE.get(target_slug or "", DEFAULT_SCALE)))


def estimate_score(solved: int, guide: int) -> float | None:
    """Solved counts show practice, not recall, so they never prove more than the cap."""
    if solved < MIN_SOLVED_FOR_ESTIMATE or guide <= 0:
        return None
    return round(ESTIMATE_CAP * min(1.0, solved / guide), 4)


def blend(measured: float | None, evidence: int, estimate: float | None) -> float | None:
    """Practice elsewhere can lift a thin result here. It never lowers one."""
    if measured is None:
        return estimate
    if estimate is None or estimate <= measured:
        return measured
    total = evidence + ESTIMATE_EVIDENCE
    return round((measured * evidence + estimate * ESTIMATE_EVIDENCE) / total, 4)


def practice_by_skill(stats: list[dict]) -> dict[str, int]:
    """Add up topic counts from every connected site."""
    totals: dict[str, int] = {}
    for item in stats:
        for slug, count in (item.get("topics") or {}).items():
            totals[slug] = totals.get(slug, 0) + int(count)
    return totals


def activity_streaks(days: set[date], today: date) -> tuple[int, int]:
    """(current, longest) runs of active days. Today counts as open until it ends."""
    longest = run = 0
    previous: date | None = None
    for day in sorted(days):
        run = run + 1 if previous and day - previous == timedelta(days=1) else 1
        longest = max(longest, run)
        previous = day
    cursor = today if today in days else today - timedelta(days=1)
    current = 0
    while cursor in days:
        current += 1
        cursor -= timedelta(days=1)
    return current, longest
