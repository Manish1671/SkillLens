from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from app.models.planner import PlanTask, ReviewItem
from app.models.problem import Problem
from app.models.workspace import AssessmentSession
from app.seed.sheet import SHEET_BY_PRACTICE
from app.services import profile_sync
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session
from tests.test_attempt_api import register_and_login

TODAY = datetime.now(UTC).date()


def _iso(days: int) -> str:
    return (TODAY + timedelta(days=days)).isoformat()


def _start(client: TestClient, email: str, target: str = "product-sde") -> None:
    register_and_login(client, email)
    client.put("/api/me/target", json={"profile_slug": target})


def _connect(client: TestClient, monkeypatch, **stats) -> None:
    monkeypatch.setitem(
        profile_sync.FETCHERS, "leetcode", lambda _client, handle: {"handle": handle, **stats}
    )
    assert client.put("/api/me/accounts/leetcode", json={"handle": "asha"}).status_code == 200


def _line(body: dict, key: str) -> dict:
    return next(item for item in body["lines"] if item["key"] == key)


@pytest.mark.parametrize(
    "path", ["dashboard", "analysis", "companies", "plan", "sheet", "reviews", "mocks"]
)
def test_pages_require_sign_in(seeded_client: TestClient, path: str) -> None:
    assert seeded_client.get(f"/api/me/{path}").status_code == 401


def test_leetcode_practice_counts_as_an_estimate(seeded_client: TestClient, monkeypatch) -> None:
    _start(seeded_client, "estimate@example.com")
    before = seeded_client.get("/api/me/analysis").json()
    assert _line(before, "dsa")["score"] is None
    assert "connect" in {gap["key"] for gap in before["gaps"]}

    _connect(
        seeded_client,
        monkeypatch,
        solved=90,
        easy=80,
        medium=9,
        hard=1,
        topics={"arrays": 60, "hashing": 10, "trees": 5},
        activity={_iso(0): 2, _iso(-1): 1},
        rating=1500,
        rating_history=[[_iso(-3), 1500]],
    )
    after = seeded_client.get("/api/me/analysis").json()
    dsa = _line(after, "dsa")
    arrays = next(item for item in dsa["stations"] if item["key"] == "arrays")
    assert arrays["estimated"] and arrays["score"] == 0.75
    assert dsa["estimated_count"] == 3 and dsa["score"] is not None
    keys = {gap["key"]: gap for gap in after["gaps"]}
    assert "connect" not in keys
    assert {"volume", "difficulty", "contests", "skill-trees"} <= set(keys)
    assert after["totals"]["streak"] == 2 and after["ratings"][0]["guide"] == 1700


def test_gap_points_add_up_to_the_potential(seeded_client: TestClient) -> None:
    _start(seeded_client, "points@example.com", "service-sde")
    body = seeded_client.get("/api/me/analysis").json()
    assert body["score"] == 0
    assert body["potential"] == pytest.approx(sum(x["points_open"] for x in body["lines"]), abs=0.2)
    area_gaps = [gap for gap in body["gaps"] if gap["key"].startswith("area-")]
    assert sum(gap["points"] for gap in area_gaps) == pytest.approx(body["potential"], abs=0.3)


# Plan


def _plan(client: TestClient, **changes) -> dict:
    payload = {
        "target_date": _iso(60),
        "minutes_per_day": 90,
        "study_days": [0, 1, 2, 3, 4, 5, 6],
        **changes,
    }
    response = client.put("/api/me/plan", json=payload)
    assert response.status_code == 200, response.text
    return response.json()


def test_plan_fills_a_week_and_stays_put(seeded_client: TestClient) -> None:
    _start(seeded_client, "plan@example.com")
    assert seeded_client.get("/api/me/plan").json()["settings"] is None
    body = _plan(seeded_client)
    days = {task["day"] for task in body["tasks"]}
    assert days == {_iso(n) for n in range(7)}
    assert {"learn", "solve", "mock"} <= {task["kind"] for task in body["tasks"]}
    assert body["load"]["needed_hours"] > 0 and body["days_left"] == 60
    again = seeded_client.get("/api/me/plan").json()
    assert [task["id"] for task in again["tasks"]] == [task["id"] for task in body["tasks"]]


def test_finished_tasks_survive_a_rebuild(seeded_client: TestClient) -> None:
    _start(seeded_client, "rebuild@example.com")
    first = _plan(seeded_client)["tasks"][0]
    seeded_client.put(f"/api/me/plan/tasks/{first['id']}", json={"done": True})
    rebuilt = seeded_client.post("/api/me/plan/rebuild").json()["tasks"]
    kept = next(task for task in rebuilt if task["id"] == first["id"])
    assert kept["done_at"]
    titles = [task["title"] for task in rebuilt if task["title"] == first["title"]]
    assert len(titles) == 1
    undone = seeded_client.put(f"/api/me/plan/tasks/{first['id']}", json={"done": False}).json()
    assert undone["done_at"] is None


def test_plan_ticks_work_done_elsewhere(seeded_client: TestClient, db_session: Session) -> None:
    _start(seeded_client, "tick@example.com")
    _plan(seeded_client, minutes_per_day=240)
    task = db_session.scalar(select(PlanTask).where(PlanTask.ref.like("problem:%")).limit(1))
    assert task is not None
    assert task.href.startswith("/practice/")
    slug = SHEET_BY_PRACTICE[task.ref.removeprefix("problem:")]["slug"]
    seeded_client.put(f"/api/me/sheet/{slug}", json={"status": "solved"})
    tasks = {row["id"]: row for row in seeded_client.get("/api/me/plan").json()["tasks"]}
    assert tasks[str(task.id)]["done_at"] and tasks[str(task.id)]["auto_done"]


@pytest.mark.parametrize(
    "changes", [{"target_date": _iso(0)}, {"minutes_per_day": 5}, {"study_days": []}]
)
def test_impossible_plans_are_rejected(seeded_client: TestClient, changes: dict) -> None:
    _start(seeded_client, "badplan@example.com")
    payload = {"target_date": _iso(30), "minutes_per_day": 60, "study_days": [0], **changes}
    assert seeded_client.put("/api/me/plan", json=payload).status_code == 422
    assert seeded_client.post("/api/me/plan/rebuild").status_code == 404


def test_plans_belong_to_one_learner(seeded_client: TestClient) -> None:
    _start(seeded_client, "owner@example.com")
    task = _plan(seeded_client)["tasks"][0]
    _start(seeded_client, "other@example.com")
    response = seeded_client.put(f"/api/me/plan/tasks/{task['id']}", json={"done": True})
    assert response.status_code == 404


# Sheet and revision


def test_sheet_imports_from_leetcode_but_respects_choices(
    seeded_client: TestClient, monkeypatch
) -> None:
    _start(seeded_client, "sheet@example.com")
    seeded_client.put("/api/me/sheet/3sum", json={"status": "revise", "note": "duplicates"})
    recent = [{"slug": "two-sum"}, {"slug": "3sum"}, {"slug": "not-on-the-sheet"}]
    _connect(seeded_client, monkeypatch, solved=2, recent=recent)
    rows = {row["slug"]: row for row in seeded_client.get("/api/me/sheet").json()["items"]}
    assert rows["two-sum"]["status"] == "solved"
    assert (rows["3sum"]["status"], rows["3sum"]["note"]) == ("revise", "duplicates")
    assert seeded_client.put("/api/me/sheet/nope", json={"status": "todo"}).status_code == 404


def test_solving_a_sheet_problem_here_ticks_it(
    seeded_client: TestClient, db_session: Session
) -> None:
    _start(seeded_client, "solved-here@example.com")

    def status() -> str:
        rows = seeded_client.get("/api/me/sheet").json()["items"]
        return next(row["status"] for row in rows if row["slug"] == "rotate-array")

    def solve() -> None:
        problem = db_session.scalar(select(Problem).where(Problem.slug == "rotate-array"))
        payload = {"problem_id": str(problem.id), "client_attempt_id": str(uuid4())}
        attempt = seeded_client.post("/api/attempts", json=payload).json()
        body = {"is_correct": True, "time_spent_seconds": 60, "code_text": "x"}
        response = seeded_client.post(f"/api/attempts/{attempt['id']}/submit", json=body)
        assert response.status_code == 200, response.text

    assert status() == "todo"
    solve()
    assert status() == "solved"
    assert [row["href"] for row in seeded_client.get("/api/me/reviews").json()["later"]] == [
        "/practice/rotate-array"
    ]
    # The learner has the last word, until they solve it again.
    seeded_client.put("/api/me/sheet/rotate-array", json={"status": "todo"})
    assert status() == "todo" and not seeded_client.get("/api/me/reviews").json()["later"]
    solve()
    assert status() == "solved"


def test_the_plan_never_sends_you_to_another_site(seeded_client: TestClient) -> None:
    _start(seeded_client, "stay@example.com")
    tasks = _plan(seeded_client, minutes_per_day=240)["tasks"]
    assert sum(task["kind"] == "solve" for task in tasks) >= 7
    assert all(task["href"].startswith("/") for task in tasks)


def test_reviews_come_back_on_schedule(seeded_client: TestClient, db_session: Session) -> None:
    _start(seeded_client, "review@example.com")
    seeded_client.put("/api/me/sheet/two-sum", json={"status": "revise"})
    body = seeded_client.get("/api/me/reviews").json()
    assert body["due"] == [] and body["later"][0]["due_on"] == _iso(1)
    item = db_session.scalar(select(ReviewItem))
    item.due_on = TODAY
    db_session.flush()
    assert seeded_client.get("/api/me/dashboard").json()["reviews_due"] == 1
    graded = seeded_client.post(f"/api/me/reviews/{item.id}", json={"grade": "good"}).json()
    assert graded["due"] == [] and graded["later"][0]["interval_days"] == 3
    # Taking it off the sheet takes it out of revision.
    seeded_client.put("/api/me/sheet/two-sum", json={"status": "todo"})
    assert seeded_client.get("/api/me/reviews").json()["later"] == []


# Timed tests


def _wrong(db_session: Session, slug: str) -> str:
    spec = db_session.scalar(select(Problem.quiz_spec).where(Problem.slug == slug))
    return next(o["id"] for o in spec["options"] if o["id"] != spec["correct_option_id"])


def test_mock_is_timed_scored_and_remembered(
    seeded_client: TestClient, db_session: Session
) -> None:
    _start(seeded_client, "mock@example.com")
    mocks = {row["key"]: row for row in seeded_client.get("/api/me/mocks").json()["mocks"]}
    for key, mock in mocks.items():
        body = seeded_client.post("/api/me/assessment", json={"mock": key}).json()
        assert len(body["questions"]) == sum(part["count"] for part in mock["sections"]), key
        assert len({q["slug"] for q in body["questions"]}) == len(body["questions"])
        seeded_client.delete("/api/me/assessment")

    body = seeded_client.post("/api/me/assessment", json={"mock": "aptitude-sprint"}).json()
    assert body["ends_at"] and body["title"] == "Aptitude sprint"
    slug = body["questions"][0]["slug"]
    answer = {"slug": slug, "option": _wrong(db_session, slug), "seconds": 30}
    assert seeded_client.put("/api/me/assessment/answer", json=answer).status_code == 204

    row = db_session.scalar(select(AssessmentSession).where(AssessmentSession.status == "active"))
    row.created_at = datetime.now(UTC) - timedelta(hours=1)
    db_session.flush()
    late = seeded_client.put("/api/me/assessment/answer", json=answer)
    assert late.json()["code"] == "time_up"

    seeded_client.post("/api/me/assessment/finish")
    history = seeded_client.get("/api/me/mocks").json()["history"]
    assert (history[0]["correct"], history[0]["answered"], history[0]["asked"]) == (0, 1, 15)
    # The wrong answer is waiting in revision for tomorrow.
    later = seeded_client.get("/api/me/reviews").json()["later"]
    assert [item["due_on"] for item in later] == [_iso(1)]


def test_drill_covers_one_skill(seeded_client: TestClient) -> None:
    _start(seeded_client, "drill@example.com")
    body = seeded_client.post("/api/me/assessment", json={"skill": "quantitative"}).json()
    assert {q["skill_slug"] for q in body["questions"]} == {"quantitative"}
    assert len(body["questions"]) == 6 and body["ends_at"] is None
    seeded_client.delete("/api/me/assessment")
    assert seeded_client.post("/api/me/assessment", json={"skill": "nope"}).status_code == 404
    assert seeded_client.post("/api/me/assessment", json={"mock": "nope"}).status_code == 404


# Companies and lessons


def test_company_fit_follows_the_evidence(seeded_client: TestClient, monkeypatch) -> None:
    _start(seeded_client, "company@example.com")
    before = seeded_client.get("/api/me/companies").json()["items"]
    assert all(item["fit"] == 0 for item in before)
    _connect(seeded_client, monkeypatch, solved=80, topics={"arrays": 40, "graphs": 40})
    seeded_client.post("/api/me/applications", json={"company": "Google", "role": "SDE"})
    after = {item["slug"]: item for item in seeded_client.get("/api/me/companies").json()["items"]}
    assert after["google"]["fit"] > 0 and after["google"]["tracked"]
    assert not after["tcs"]["tracked"]


def test_lessons_are_public(seeded_client: TestClient) -> None:
    assert seeded_client.get("/api/lessons/arrays").json()["code"]
    assert seeded_client.get("/api/lessons/nope").status_code == 404
