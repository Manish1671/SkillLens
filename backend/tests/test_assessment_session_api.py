from app.core.enums import Difficulty, MasteryStatus, ReadinessDimension
from app.domain.assessment_session import QuizCandidate, SkillState, plan_questions
from app.models.attempt import Attempt
from app.models.problem import Problem
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from tests.test_attempt_api import register_and_login


def _skill(slug: str, score: float | None = None) -> SkillState:
    status = MasteryStatus.INSUFFICIENT if score is None else MasteryStatus.ASSESSED
    return SkillState(slug, slug, ReadinessDimension.DSA, 0, status, score)


def _quizzes(slug: str, count: int, attempted: int = 0) -> list[QuizCandidate]:
    return [
        QuizCandidate(f"{slug}{i}", f"{slug}{i}", slug, Difficulty.EASY, i < attempted)
        for i in range(count)
    ]


def test_plan_starts_with_unknown_then_weak_skills() -> None:
    skills = [_skill("arrays", 0.9), _skill("trees", 0.3), _skill("graphs")]
    quizzes = [item for skill in skills for item in _quizzes(skill.slug, 2)]
    planned = plan_questions(skills, quizzes, ReadinessDimension.DSA)
    assert [item.skill_slug for item in planned[::2]] == ["graphs", "trees", "arrays"]


def test_plan_skips_thin_skills_and_prefers_new_questions() -> None:
    quizzes = [*_quizzes("arrays", 4, attempted=2), *_quizzes("trees", 1)]
    planned = plan_questions([_skill("arrays"), _skill("trees")], quizzes, ReadinessDimension.DSA)
    assert [item.slug for item in planned] == ["arrays2", "arrays3"]


def _keys(db_session: Session, body: dict) -> dict[str, str]:
    slugs = [item["slug"] for item in body["questions"]]
    rows = db_session.scalars(select(Problem).where(Problem.slug.in_(slugs)))
    return {row.slug: row.quiz_spec["correct_option_id"] for row in rows}


def _answer_all(client: TestClient, db_session: Session, body: dict, *, correct: bool) -> None:
    keys = _keys(db_session, body)
    for question in body["questions"]:
        key = keys[question["slug"]]
        option = key if correct else next(o["id"] for o in question["options"] if o["id"] != key)
        response = client.put(
            "/api/me/assessment/answer",
            json={"slug": question["slug"], "option": option, "seconds": 20},
        )
        assert response.status_code == 204


def _areas(client: TestClient) -> dict[str, dict]:
    return {item["key"]: item for item in client.get("/api/me/dashboard").json()["lines"]}


def test_one_assessment_scores_all_three_areas(
    seeded_client: TestClient, db_session: Session
) -> None:
    register_and_login(seeded_client, "as-right@example.com")
    seeded_client.put("/api/me/target", json={"profile_slug": "product-sde"})
    body = seeded_client.post("/api/me/assessment", json={}).json()
    assert len(body["questions"]) == 20
    assert "correct_option" not in str(body)
    assert all(item["correct"] is None for item in body["questions"])

    _answer_all(seeded_client, db_session, body, correct=True)
    result = seeded_client.post("/api/me/assessment/finish").json()
    assert result["status"] == "completed"
    assert sum(item["correct"] for item in result["skills"]) == 20
    assert all(item["explanation"] for item in result["questions"])

    areas = _areas(seeded_client)
    assert all(areas[key]["score"] > 0.6 for key in ("dsa", "core_cs", "aptitude"))
    assert areas["projects"]["score"] is None


def test_wrong_answers_are_scored_too(seeded_client: TestClient, db_session: Session) -> None:
    register_and_login(seeded_client, "as-wrong@example.com")
    seeded_client.put("/api/me/target", json={"profile_slug": "product-sde"})
    body = seeded_client.post("/api/me/assessment", json={}).json()
    _answer_all(seeded_client, db_session, body, correct=False)
    seeded_client.post("/api/me/assessment/finish")
    areas = _areas(seeded_client)
    for key in ("dsa", "core_cs", "aptitude"):
        assert areas[key]["score"] is not None and areas[key]["score"] < 0.3


def test_assessment_resumes_with_the_same_questions(
    seeded_client: TestClient, db_session: Session
) -> None:
    register_and_login(seeded_client, "as-resume@example.com")
    first = seeded_client.post("/api/me/assessment", json={"focus": "aptitude"}).json()
    assert {item["dimension"] for item in first["questions"]} == {"aptitude"}
    question = first["questions"][0]
    seeded_client.put(
        "/api/me/assessment/answer",
        json={"slug": question["slug"], "option": question["options"][0]["id"]},
    )
    again = seeded_client.post("/api/me/assessment", json={"focus": "dsa"}).json()
    current = seeded_client.get("/api/me/assessment").json()["active"]
    assert first["id"] == again["id"] == current["id"]
    # A different kind of test must not silently replace this one.
    clash = seeded_client.post("/api/me/assessment", json={"mock": "aptitude-sprint"})
    assert clash.json()["code"] == "assessment_active"
    assert [q["options"] for q in first["questions"]] == [q["options"] for q in again["questions"]]
    assert again["questions"][0]["selected"] == question["options"][0]["id"]
    # Nothing counts until the learner finishes.
    assert db_session.scalar(select(func.count()).select_from(Attempt)) == 0

    seeded_client.post("/api/me/assessment/finish")
    assert db_session.scalar(select(func.count()).select_from(Attempt)) == 1
    state = seeded_client.get("/api/me/assessment").json()
    assert state["active"] is None and state["latest"]["id"] == first["id"]


def test_assessment_guards(seeded_client: TestClient) -> None:
    register_and_login(seeded_client, "as-guard@example.com")
    assert seeded_client.post("/api/me/assessment/finish").status_code == 409
    seeded_client.post("/api/me/assessment", json={})
    assert seeded_client.post("/api/me/assessment/finish").status_code == 409
    foreign = {"slug": "pair-sum-lookup", "option": "a"}
    assert seeded_client.put("/api/me/assessment/answer", json=foreign).status_code == 404
    assert seeded_client.delete("/api/me/assessment").status_code == 204
    assert seeded_client.get("/api/me/assessment").json()["active"] is None


def test_review_appears_only_after_submission(
    seeded_client: TestClient, db_session: Session
) -> None:
    register_and_login(seeded_client, "as-review@example.com")
    problem = db_session.scalar(select(Problem).where(Problem.slug == "sql-inner-join-drop"))
    attempt = seeded_client.post(
        "/api/attempts", json={"problem_id": str(problem.id), "client_attempt_id": "review-1"}
    ).json()
    url = f"/api/attempts/{attempt['id']}"
    assert seeded_client.get(url).json()["review"] is None
    seeded_client.post(f"{url}/submit", json={"selected_option": "a", "time_spent_seconds": 5})
    review = seeded_client.get(url).json()["review"]
    assert review["selected_option"] == "a"
    assert review["correct_option"] == problem.quiz_spec["correct_option_id"]
    assert review["explanation"]
