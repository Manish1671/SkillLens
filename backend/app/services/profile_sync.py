"""Read public stats from coding profiles.

Only public data is read and nothing is posted. Handles are validated before they
are placed in a URL. The learner types the handle, so ownership is not proven.
"""

import json
import re
from collections import Counter
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import httpx
from app.core.config import settings
from app.core.exceptions import AppError

TIMEOUT_SECONDS = 10
HANDLE_PATTERN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9_.-]{0,58}[A-Za-z0-9_-])?$")
USER_AGENT = "SkillLens profile sync"

PROFILE_URLS = {
    "github": "https://github.com/{}",
    "leetcode": "https://leetcode.com/u/{}/",
    "codeforces": "https://codeforces.com/profile/{}",
    "codechef": "https://www.codechef.com/users/{}",
    "hackerrank": "https://www.hackerrank.com/profile/{}",
    "geeksforgeeks": "https://www.geeksforgeeks.org/user/{}/",
}

LEETCODE_QUERY = """
query stats($username: String!, $year: Int!) {
  matchedUser(username: $username) {
    username
    submitStatsGlobal { acSubmissionNum { difficulty count } }
    tagProblemCounts {
      fundamental { tagSlug problemsSolved }
      intermediate { tagSlug problemsSolved }
      advanced { tagSlug problemsSolved }
    }
    now: userCalendar { streak submissionCalendar }
    before: userCalendar(year: $year) { submissionCalendar }
  }
  userContestRanking(username: $username) {
    rating attendedContestsCount topPercentage
  }
  userContestRankingHistory(username: $username) {
    attended rating contest { startTime }
  }
  recentAcSubmissionList(username: $username, limit: 20) { title titleSlug timestamp }
}
"""

ACTIVITY_DAYS = 365
HISTORY_POINTS = 60

# Each skill takes the largest matching tag: tags overlap, so adding them would double count.
LEETCODE_TAGS: dict[str, tuple[str, ...]] = {
    "arrays": ("array",),
    "hashing": ("hash-table",),
    "two-pointers": ("two-pointers",),
    "sliding-window": ("sliding-window",),
    "prefix-sum": ("prefix-sum",),
    "linked-lists": ("linked-list",),
    "stack": ("stack", "monotonic-stack"),
    "queue": ("queue", "monotonic-queue"),
    "trees": ("tree", "binary-tree"),
    "graphs": ("graph", "graph-theory", "union-find", "topological-sort"),
    "binary-search": ("binary-search",),
    "greedy": ("greedy",),
    "dynamic-programming": ("dynamic-programming",),
}
CODEFORCES_TAGS: dict[str, tuple[str, ...]] = {
    "arrays": ("implementation", "sortings"),
    "hashing": ("hashing",),
    "two-pointers": ("two pointers",),
    "trees": ("trees",),
    "graphs": ("graphs", "dfs and similar", "shortest paths", "dsu"),
    "binary-search": ("binary search",),
    "greedy": ("greedy",),
    "dynamic-programming": ("dp",),
}


class ProfileSyncError(AppError):
    def __init__(self, detail: str, code: str = "profile_sync_failed", status: int = 502) -> None:
        super().__init__(detail=detail, code=code, status_code=status)


def _day(timestamp: int | str) -> str:
    return datetime.fromtimestamp(int(timestamp), UTC).date().isoformat()


def _recent_days(counts: dict[str, int]) -> dict[str, int]:
    """Only the last year, so a long history does not bloat the row."""
    first = (datetime.now(UTC).date() - timedelta(days=ACTIVITY_DAYS)).isoformat()
    return {day: count for day, count in sorted(counts.items()) if day >= first and count > 0}


def _topics(tags: dict[str, int], names: dict[str, tuple[str, ...]]) -> dict[str, int]:
    found = {skill: max(tags.get(tag, 0) for tag in wanted) for skill, wanted in names.items()}
    return {skill: count for skill, count in found.items() if count}


def _not_found(site: str, handle: str) -> ProfileSyncError:
    return ProfileSyncError(
        f"{site} has no public profile called “{handle}”.", "profile_not_found", 404
    )


def clean_handle(raw: str) -> str:
    """Accept a handle, an @handle or a pasted profile URL."""
    value = raw.strip().split("?")[0].rstrip("/")
    if "/" in value:
        value = value.rsplit("/", 1)[-1]
    value = value.removeprefix("@")
    if not HANDLE_PATTERN.fullmatch(value):
        raise ProfileSyncError(
            "Enter a username, such as octocat, or paste the profile link.",
            "invalid_handle",
            422,
        )
    return value


def _github(client: httpx.Client, handle: str) -> dict:
    headers = {"Accept": "application/vnd.github+json"}
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"
    base = f"https://api.github.com/users/{handle}"
    user_response = client.get(base, headers=headers)
    if user_response.status_code == 404:
        raise _not_found("GitHub", handle)
    if user_response.status_code in {403, 429}:
        raise ProfileSyncError(
            "GitHub's hourly limit is used up. Try again in an hour.", "provider_busy", 503
        )
    user_response.raise_for_status()
    repos_response = client.get(
        f"{base}/repos", headers=headers, params={"per_page": 100, "sort": "pushed"}
    )
    repos_response.raise_for_status()
    # The public feed covers up to 90 days. The rest of the profile still works without it.
    events_response = client.get(f"{base}/events/public", headers=headers, params={"per_page": 100})
    events = events_response.json() if events_response.is_success else []
    activity = Counter(event["created_at"][:10] for event in events)
    user = user_response.json()
    own = [repo for repo in repos_response.json() if not repo.get("fork")]
    recent = (datetime.now(UTC) - timedelta(days=90)).strftime("%Y-%m-%dT%H:%M:%SZ")
    languages = Counter(repo["language"] for repo in own if repo.get("language"))
    ranked = sorted(own, key=lambda repo: -(repo.get("stargazers_count") or 0))
    return {
        "handle": user["login"],
        "repos": user.get("public_repos", 0),
        "followers": user.get("followers", 0),
        "stars": sum(repo.get("stargazers_count") or 0 for repo in own),
        "active_repos_90d": sum(1 for repo in own if (repo.get("pushed_at") or "") >= recent),
        "languages": [name for name, _ in languages.most_common(6)],
        "language_counts": dict(languages.most_common(6)),
        "activity": _recent_days(activity),
        "top_repos": [
            {
                "name": repo["name"],
                "url": repo["html_url"],
                "description": (repo.get("description") or "")[:300],
                "language": repo.get("language"),
                "stars": repo.get("stargazers_count") or 0,
                "homepage": repo.get("homepage") or "",
            }
            for repo in ranked[:12]
        ],
    }


def _leetcode(client: httpx.Client, handle: str) -> dict:
    response = client.post(
        "https://leetcode.com/graphql",
        json={
            "query": LEETCODE_QUERY,
            "variables": {"username": handle, "year": datetime.now(UTC).year - 1},
        },
        headers={"Referer": "https://leetcode.com"},
    )
    response.raise_for_status()
    data = response.json().get("data") or {}
    user = data.get("matchedUser")
    if user is None:
        raise _not_found("LeetCode", handle)
    solved = {
        row["difficulty"].lower(): row["count"]
        for row in user["submitStatsGlobal"]["acSubmissionNum"]
    }
    contest = data.get("userContestRanking") or {}
    calendar = user.get("now") or {}
    activity: Counter[str] = Counter()
    for part in (calendar, user.get("before") or {}):
        days: Counter[str] = Counter()
        for stamp, count in json.loads(part.get("submissionCalendar") or "{}").items():
            days[_day(stamp)] += count
        activity |= days  # The two calendars can overlap, so keep the larger count.
    tags = {
        row["tagSlug"]: row["problemsSolved"]
        for level in (user.get("tagProblemCounts") or {}).values()
        for row in level or []
    }
    attended = [row for row in data.get("userContestRankingHistory") or [] if row.get("attended")]
    return {
        "handle": user["username"],
        "solved": solved.get("all", 0),
        "easy": solved.get("easy", 0),
        "medium": solved.get("medium", 0),
        "hard": solved.get("hard", 0),
        "rating": round(contest["rating"]) if contest.get("rating") else None,
        "max_rating": round(max(row["rating"] for row in attended)) if attended else None,
        "contests": contest.get("attendedContestsCount") or 0,
        "top_percent": contest.get("topPercentage"),
        "streak": calendar.get("streak") or 0,
        "topics": _topics(tags, LEETCODE_TAGS),
        "activity": _recent_days(activity),
        "rating_history": [
            [_day(row["contest"]["startTime"]), round(row["rating"])]
            for row in attended[-HISTORY_POINTS:]
        ],
        "recent": [
            {
                "title": row["title"],
                "slug": row["titleSlug"],
                "url": f"https://leetcode.com/problems/{row['titleSlug']}/",
                "day": _day(row["timestamp"]),
            }
            for row in data.get("recentAcSubmissionList") or []
        ],
    }


def _codeforces(client: httpx.Client, handle: str) -> dict:
    base = "https://codeforces.com/api"
    response = client.get(f"{base}/user.info", params={"handles": handle})
    if response.status_code == 400:
        raise _not_found("Codeforces", handle)
    response.raise_for_status()
    user = response.json()["result"][0]
    ratings = client.get(f"{base}/user.rating", params={"handle": handle})
    history = ratings.json()["result"] if ratings.is_success else []
    attempts = client.get(
        f"{base}/user.status", params={"handle": handle, "from": 1, "count": 5000}
    )
    submissions = attempts.json()["result"] if attempts.is_success else []
    accepted = {
        (row["problem"].get("contestId"), row["problem"]["index"]): row
        for row in submissions
        if row.get("verdict") == "OK"
    }
    tags = Counter(tag for row in accepted.values() for tag in row["problem"].get("tags", []))
    levels = Counter()
    for row in accepted.values():
        rating = row["problem"].get("rating")
        if rating:
            levels["easy" if rating < 1300 else "medium" if rating < 1900 else "hard"] += 1
    newest = sorted(accepted.values(), key=lambda row: -row["creationTimeSeconds"])[:10]
    return {
        "handle": user["handle"],
        "rating": user.get("rating"),
        "max_rating": user.get("maxRating"),
        "rank": user.get("rank"),
        "solved": len(accepted),
        "easy": levels["easy"],
        "medium": levels["medium"],
        "hard": levels["hard"],
        "contests": len(history),
        "topics": _topics(tags, CODEFORCES_TAGS),
        "activity": _recent_days(Counter(_day(row["creationTimeSeconds"]) for row in submissions)),
        "rating_history": [
            [_day(row["ratingUpdateTimeSeconds"]), row["newRating"]]
            for row in history[-HISTORY_POINTS:]
        ],
        "recent": [
            {
                "title": row["problem"]["name"],
                "url": "https://codeforces.com/contest/{}/problem/{}".format(
                    row["problem"].get("contestId"), row["problem"]["index"]
                ),
                "day": _day(row["creationTimeSeconds"]),
            }
            for row in newest
        ],
    }


def _codechef(client: httpx.Client, handle: str) -> dict:
    """CodeChef has no public API, so this reads the public profile page."""
    response = client.get(f"https://www.codechef.com/users/{handle}")
    if response.status_code == 404 or (response.is_redirect or "/users/" not in str(response.url)):
        raise _not_found("CodeChef", handle)
    response.raise_for_status()
    page = response.text
    history_match = re.search(r"all_rating = (\[.*?\]);", page, re.S)
    history = json.loads(history_match.group(1)) if history_match else []
    solved = re.search(r"Total Problems Solved:\s*(\d+)", page)
    best = re.search(r"Highest Rating\s*(\d+)", page)
    rating = int(history[-1]["rating"]) if history else None
    if solved is None and rating is None:
        raise ValueError("profile page has changed")
    return {
        "handle": handle,
        "rating": rating,
        "max_rating": int(best.group(1)) if best and int(best.group(1)) else rating,
        "rank": _codechef_stars(rating),
        "solved": int(solved.group(1)) if solved else 0,
        "contests": len(history),
        "rating_history": [
            [row["end_date"][:10], int(row["rating"])] for row in history[-HISTORY_POINTS:]
        ],
    }


def _codechef_stars(rating: int | None) -> str | None:
    if rating is None:
        return None
    steps = (1400, 1600, 1800, 2000, 2200, 2500)
    stars = 1 + sum(rating >= step for step in steps)
    return f"{stars} star"


def _hackerrank(client: httpx.Client, handle: str) -> dict:
    response = client.get(f"https://www.hackerrank.com/rest/hackers/{handle}/badges")
    if response.status_code == 404:
        raise _not_found("HackerRank", handle)
    response.raise_for_status()
    badges = [row for row in response.json()["models"] if row.get("solved")]
    return {
        "handle": handle,
        "solved": sum(row["solved"] for row in badges),
        "badges": [
            {"name": row["badge_name"], "stars": row.get("stars") or 0, "solved": row["solved"]}
            for row in sorted(badges, key=lambda row: (-(row.get("stars") or 0), -row["solved"]))
        ][:8],
    }


def _geeksforgeeks(client: httpx.Client, handle: str) -> dict:
    response = client.get(
        "https://authapi.geeksforgeeks.org/api-get/user-profile-info/",
        params={"handle": handle, "article_count": "false", "redirect": "true"},
    )
    data = response.json().get("data") if response.content else None
    if not data:
        raise _not_found("GeeksforGeeks", handle)
    return {
        "handle": handle,
        "solved": data.get("total_problems_solved") or 0,
        "coding_score": data.get("score") or 0,
        "streak": data.get("pod_solved_current_streak") or 0,
        "institute_rank": data.get("institute_rank") or None,
    }


FETCHERS: dict[str, Callable[[httpx.Client, str], dict]] = {
    "github": _github,
    "leetcode": _leetcode,
    "codeforces": _codeforces,
    "codechef": _codechef,
    "hackerrank": _hackerrank,
    "geeksforgeeks": _geeksforgeeks,
}
SITE_NAMES = {
    "github": "GitHub",
    "leetcode": "LeetCode",
    "codeforces": "Codeforces",
    "codechef": "CodeChef",
    "hackerrank": "HackerRank",
    "geeksforgeeks": "GeeksforGeeks",
}


def fetch_stats(provider: str, handle: str) -> dict:
    fetcher = FETCHERS[provider]
    try:
        with httpx.Client(timeout=TIMEOUT_SECONDS, headers={"User-Agent": USER_AGENT}) as client:
            return fetcher(client, handle)
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError) as exc:
        raise ProfileSyncError(
            f"{SITE_NAMES[provider]} did not answer properly. Try again in a few minutes."
        ) from exc
