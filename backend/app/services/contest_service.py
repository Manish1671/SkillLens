"""Upcoming contests from public calendars, kept in memory so sites are asked rarely."""

import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime

import httpx
from app.schemas.insights import Contest, ContestListResponse
from app.services.profile_sync import TIMEOUT_SECONDS, USER_AGENT

CACHE_SECONDS = 30 * 60
RETRY_SECONDS = 2 * 60
MAX_CONTESTS = 14


def _codeforces(client: httpx.Client) -> list[Contest]:
    response = client.get("https://codeforces.com/api/contest.list", params={"gym": "false"})
    response.raise_for_status()
    return [
        Contest(
            site="codeforces",
            name=row["name"],
            url="https://codeforces.com/contests",
            starts_at=datetime.fromtimestamp(row["startTimeSeconds"], UTC),
            minutes=row["durationSeconds"] // 60,
        )
        for row in response.json()["result"]
        if row["phase"] == "BEFORE"
    ]


def _leetcode(client: httpx.Client) -> list[Contest]:
    response = client.post(
        "https://leetcode.com/graphql",
        json={"query": "{ topTwoContests { title titleSlug startTime duration } }"},
        headers={"Referer": "https://leetcode.com"},
    )
    response.raise_for_status()
    return [
        Contest(
            site="leetcode",
            name=row["title"],
            url=f"https://leetcode.com/contest/{row['titleSlug']}/",
            starts_at=datetime.fromtimestamp(row["startTime"], UTC),
            minutes=row["duration"] // 60,
        )
        for row in response.json()["data"]["topTwoContests"]
    ]


def _codechef(client: httpx.Client) -> list[Contest]:
    response = client.get(
        "https://www.codechef.com/api/list/contests/all",
        params={"sort_by": "START", "sorting_order": "asc", "offset": 0, "mode": "all"},
    )
    response.raise_for_status()
    return [
        Contest(
            site="codechef",
            name=row["contest_name"],
            url=f"https://www.codechef.com/{row['contest_code']}",
            starts_at=datetime.fromisoformat(row["contest_start_date_iso"]),
            minutes=int(row["contest_duration"]),
        )
        for row in response.json()["future_contests"]
    ]


SOURCES: dict[str, Callable[[httpx.Client], list[Contest]]] = {
    "codeforces": _codeforces,
    "leetcode": _leetcode,
    "codechef": _codechef,
}


class ContestService:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._cached: ContestListResponse | None = None
        self._expires = 0.0

    def upcoming(self) -> ContestListResponse:
        with self._lock:
            if self._cached is None or time.monotonic() >= self._expires:
                self._cached = self._load()
                wait = RETRY_SECONDS if self._cached.unavailable else CACHE_SECONDS
                self._expires = time.monotonic() + wait
            result = self._cached
        now = datetime.now(UTC)
        items = [item for item in result.items if item.starts_at > now][:MAX_CONTESTS]
        return ContestListResponse(items=items, unavailable=result.unavailable)

    def _load(self) -> ContestListResponse:
        items: list[Contest] = []
        unavailable: list[str] = []
        with (
            httpx.Client(timeout=TIMEOUT_SECONDS, headers={"User-Agent": USER_AGENT}) as client,
            ThreadPoolExecutor(max_workers=len(SOURCES)) as pool,
        ):
            jobs = {site: pool.submit(load, client) for site, load in SOURCES.items()}
            for site, job in jobs.items():
                try:
                    items.extend(job.result())
                except (httpx.HTTPError, KeyError, TypeError, ValueError):
                    unavailable.append(site)
        items.sort(key=lambda item: item.starts_at)
        return ContestListResponse(items=items, unavailable=unavailable)
