import json
from collections import deque
from datetime import UTC, date, datetime, timedelta

import httpx
import pytest
from app.domain.insights import (
    ESTIMATE_CAP,
    activity_streaks,
    blend,
    estimate_score,
    guide_for,
    practice_by_skill,
)
from app.domain.revision import next_schedule
from app.domain.study_plan import (
    PlanInput,
    SkillQueue,
    Task,
    build_phases,
    build_plan,
    study_dates,
)
from app.services import profile_sync
from app.services.contest_service import ContestService

MONDAY = date(2026, 3, 2)


def test_practice_elsewhere_never_proves_mastery() -> None:
    assert estimate_score(2, 30) is None
    assert estimate_score(15, 30) == round(ESTIMATE_CAP / 2, 4)
    assert estimate_score(900, 30) == ESTIMATE_CAP


def test_blending_can_lift_but_never_lower() -> None:
    assert blend(None, 0, 0.5) == 0.5
    assert blend(0.9, 4, 0.5) == 0.9
    assert 0.2 < blend(0.2, 2, 0.6) < 0.6
    # More results here means the estimate matters less.
    assert blend(0.2, 10, 0.6) < blend(0.2, 2, 0.6)


def test_guides_scale_with_the_target() -> None:
    product, service = guide_for("arrays", "product-sde"), guide_for("arrays", "service-sde")
    assert product > service
    assert guide_for("oop", "product-sde") is None


def test_topics_add_up_across_sites() -> None:
    stats = [{"topics": {"arrays": 4}}, {}, {"topics": {"arrays": 2, "trees": 1}}]
    assert practice_by_skill(stats) == {"arrays": 6, "trees": 1}


def test_streak_survives_until_the_day_ends() -> None:
    today = date(2026, 3, 10)
    days = {today - timedelta(days=offset) for offset in (1, 2, 4, 5, 6)}
    assert activity_streaks(days, today) == (2, 3)
    assert activity_streaks(days | {today}, today) == (3, 3)
    assert activity_streaks(set(), today) == (0, 0)


# Study plan


def _skill(slug: str, count: int = 20, minutes: int = 20) -> SkillQueue:
    tasks = deque(
        Task("solve", "dsa", f"{slug} {n}", "", minutes, "/", f"{slug}:{n}") for n in range(count)
    )
    return SkillQueue(slug, slug, "dsa", tasks)


def test_plan_fits_the_time_and_never_repeats() -> None:
    days = study_dates(MONDAY, 14, [0, 1, 2, 3, 4])
    assert len(days) == 10
    plan = build_plan(days, 60, PlanInput([_skill("a"), _skill("b"), _skill("c")], mock_weekday=4))
    refs = [task.ref for _, tasks in plan for task in tasks]
    assert len(refs) == len(set(refs))
    for _, tasks in plan:
        assert tasks and sum(task.minutes for task in tasks) <= 60
    # One mock a week, on the last study day.
    mocks = [day for day, tasks in plan if any(task.kind == "mock" for task in tasks)]
    assert mocks == [MONDAY + timedelta(days=4), MONDAY + timedelta(days=11)]


def test_short_days_still_get_one_task() -> None:
    plan = build_plan([MONDAY, MONDAY + timedelta(days=1)], 20, PlanInput([_skill("a", 3, 45)]))
    assert [len(tasks) for _, tasks in plan] == [1, 1]


def test_plan_ends_quietly_when_nothing_is_left() -> None:
    assert build_plan([MONDAY], 30, PlanInput(skills=[])) == [(MONDAY, [])]


@pytest.mark.parametrize("days", [5, 14, 30, 200])
def test_phases_cover_every_day_once(days: int) -> None:
    target = MONDAY + timedelta(days=days)
    phases = build_phases(MONDAY, target)
    assert phases[0].start == MONDAY and phases[-1].end == target
    for before, after in zip(phases, phases[1:], strict=False):
        assert after.start == before.end + timedelta(days=1)


# Revision


def test_revision_intervals_grow_and_reset() -> None:
    interval, ease, seen = 1, 2.3, []
    for review in range(4):
        schedule = next_schedule(interval, ease, review, "good")
        interval, ease = schedule.interval_days, schedule.ease
        seen.append(interval)
    assert seen == sorted(seen) and seen[0] == 3 and seen[-1] > 20
    again = next_schedule(interval, ease, 5, "again")
    assert again.interval_days == 1 and again.lapsed and again.ease < ease
    hard, good, easy = (
        next_schedule(10, 2.3, 3, g).interval_days for g in ("hard", "good", "easy")
    )
    assert hard < good < easy


# Sites


def _client(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_leetcode_topics_activity_and_history() -> None:
    now = datetime.now(UTC)
    stamp = int(now.timestamp())
    body = {
        "matchedUser": {
            "username": "asha",
            "submitStatsGlobal": {"acSubmissionNum": [{"difficulty": "All", "count": 40}]},
            "tagProblemCounts": {
                "fundamental": [{"tagSlug": "array", "problemsSolved": 20}],
                "intermediate": [
                    {"tagSlug": "tree", "problemsSolved": 9},
                    {"tagSlug": "binary-tree", "problemsSolved": 8},
                ],
                "advanced": None,
            },
            "now": {"streak": 2, "submissionCalendar": json.dumps({str(stamp): 3})},
            "before": {"submissionCalendar": json.dumps({str(stamp): 3, "1000": 9})},
        },
        "userContestRanking": {"rating": 1600.4, "attendedContestsCount": 1},
        "userContestRankingHistory": [
            {"attended": False, "rating": 1500, "contest": {"startTime": 1}},
            {"attended": True, "rating": 1600.4, "contest": {"startTime": stamp}},
        ],
        "recentAcSubmissionList": [
            {"title": "Two Sum", "titleSlug": "two-sum", "timestamp": str(stamp)}
        ],
    }
    stats = profile_sync._leetcode(
        _client(lambda _r: httpx.Response(200, json={"data": body})), "asha"
    )
    assert stats["topics"] == {"arrays": 20, "trees": 9}  # overlapping tags are not added
    assert stats["activity"] == {now.date().isoformat(): 3}  # merged, and only the last year
    assert stats["rating_history"] == [[now.date().isoformat(), 1600]]
    assert stats["recent"][0]["slug"] == "two-sum"


def test_codeforces_counts_each_problem_once() -> None:
    stamp = int(datetime.now(UTC).timestamp())

    def solve(index: str, verdict: str, rating: int) -> dict:
        problem = {"contestId": 1, "index": index, "name": index, "tags": ["dp"], "rating": rating}
        return {"problem": problem, "verdict": verdict, "creationTimeSeconds": stamp}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("user.info"):
            return httpx.Response(200, json={"result": [{"handle": "Asha", "rating": 1200}]})
        if request.url.path.endswith("user.rating"):
            return httpx.Response(500)
        rows = [solve("A", "OK", 900), solve("A", "OK", 900), solve("B", "WRONG_ANSWER", 1500)]
        return httpx.Response(200, json={"result": rows})

    stats = profile_sync._codeforces(_client(handler), "asha")
    assert (stats["solved"], stats["easy"], stats["medium"]) == (1, 1, 0)
    assert stats["topics"] == {"dynamic-programming": 1}
    assert stats["rating_history"] == []


def test_codechef_page_is_read_or_rejected() -> None:
    page = (
        'x var all_rating = [{"rating":"1500","end_date":"2026-01-01 15:00:00"},'
        '{"rating":"1650","end_date":"2026-02-01 15:00:00"}]; <small>(Highest Rating 1700)</small>'
        "<h3>Total Problems Solved: 210</h3>"
    )
    stats = profile_sync._codechef(_client(lambda _r: httpx.Response(200, text=page)), "asha")
    assert (stats["rating"], stats["max_rating"], stats["solved"]) == (1650, 1700, 210)
    assert stats["rank"] == "3 star"
    with pytest.raises(ValueError):
        profile_sync._codechef(_client(lambda _r: httpx.Response(200, text="<p>hi</p>")), "asha")


def test_one_broken_calendar_does_not_hide_the_others(monkeypatch) -> None:
    from app.services import contest_service

    soon = datetime.now(UTC) + timedelta(days=1)

    def works(_client):
        return [
            contest_service.Contest(
                site="leetcode", name="Weekly", url="https://x.test", starts_at=soon, minutes=90
            )
        ]

    def broken(_client):
        raise httpx.ConnectError("down")

    monkeypatch.setattr(contest_service, "SOURCES", {"leetcode": works, "codechef": broken})
    result = ContestService().upcoming()
    assert [item.name for item in result.items] == ["Weekly"]
    assert result.unavailable == ["codechef"]


def test_a_skill_is_drilled_once_a_day() -> None:
    from collections import deque
    from datetime import date

    from app.domain.study_plan import PlanInput, SkillQueue, Task, build_day

    def queue(slug: str) -> SkillQueue:
        tasks = [Task("drill", "dsa", f"Drill {slug}", "", 8, "/", f"{slug}{n}") for n in range(4)]
        return SkillQueue(slug, slug, "dsa", deque(tasks))

    plan = PlanInput(skills=[queue("a"), queue("b"), queue("c"), queue("d")])
    tasks = build_day(date(2026, 1, 5), 0, 90, plan)
    assert [task.title for task in tasks] == ["Drill a", "Drill b", "Drill c"]
