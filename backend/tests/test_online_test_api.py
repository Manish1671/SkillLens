"""Timed tests with coding: part marks, cut-offs and the verdict."""

import random

from app.core.enums import ActivityKind, Difficulty, ReadinessDimension
from app.domain.assessment_session import (
    QuizCandidate,
    SectionScore,
    SkillState,
    pick_problems,
    verdict,
)
from app.models.attempt import Attempt
from app.models.problem import Problem
from app.seed.mock_bank import MOCK_BY_KEY
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session
from tests.test_attempt_api import register_and_login


def _section(share: float, cutoff: float = 0.6) -> SectionScore:
    return SectionScore("quiz", "aptitude", share * 100, 100, cutoff)


def test_the_weakest_section_decides_the_verdict() -> None:
    assert verdict([]) is None
    assert verdict([_section(0.6), _section(0.9)]) == "likely"
    assert verdict([_section(1.0), _section(0.5)]) == "close"
    assert verdict([_section(1.0), _section(0.2)]) == "not_yet"


def test_coding_picker_prefers_unsolved_and_different_skills() -> None:
    skills = [
        SkillState(slug, slug, ReadinessDimension.DSA, 0, None, None)
        for slug in ("arrays", "trees")
    ]
    problems = [
        QuizCandidate("1", "seen", "trees", Difficulty.EASY, True),
        QuizCandidate("2", "new", "arrays", Difficulty.EASY, False),
        QuizCandidate("3", "same-skill", "arrays", Difficulty.MEDIUM, False),
        QuizCandidate("4", "other-skill", "trees", Difficulty.MEDIUM, False),
        QuizCandidate("5", "not-wanted", "graphs", Difficulty.MEDIUM, False),
    ]
    for seed in range(20):
        picked = pick_problems(
            problems, skills, ("arrays", "trees"), ("easy", "medium"), random.Random(seed)
        )
        assert [item.slug for item in picked] == ["new", "other-skill"]


def _sit(client: TestClient, db: Session, mock: str, share_passed: float) -> dict:
    """Answer every question right and pass this share of each problem's tests."""
    body = client.post("/api/me/assessment", json={"mock": mock}).json()
    slugs = [item["slug"] for item in body["questions"]]
    rows = {row.slug: row for row in db.scalars(select(Problem).where(Problem.slug.in_(slugs)))}
    for question in body["questions"]:
        answer = {"slug": question["slug"], "seconds": 60}
        if question["kind"] == "coding":
            sql = question["code_spec"].get("language") == "sql"
            answer |= {
                "code": "SELECT 1" if sql else "def f(): pass",
                "language": "sql" if sql else "python",
                "passed": round(question["total"] * share_passed),
            }
        else:
            answer["option"] = rows[question["slug"]].quiz_spec["correct_option_id"]
        assert client.put("/api/me/assessment/answer", json=answer).status_code == 204
    return client.post("/api/me/assessment/finish").json()


def test_company_test_scores_code_and_gives_a_verdict(
    seeded_client: TestClient, db_session: Session
) -> None:
    register_and_login(seeded_client, "online@example.com")
    done = _sit(seeded_client, db_session, "company-tcs", 1)
    assert done["verdict"] == "likely" and done["company"] == "tcs"
    assert {(row["kind"], row["dimension"]) for row in done["sections"]} == {
        ("quiz", "aptitude"),
        ("quiz", "core_cs"),
        ("coding", "dsa"),
    }
    assert all(row["marks"] == row["total"] for row in done["sections"])
    coding = [question for question in done["questions"] if question["kind"] == "coding"]
    assert len(coding) == 2 and all(question["explanation"] for question in coding)
    attempts = db_session.scalars(
        select(Attempt).join(Problem).where(Problem.activity_kind == ActivityKind.CODING)
    ).all()
    assert len(attempts) == 2 and all(attempt.is_correct for attempt in attempts)

    history = seeded_client.get("/api/me/mocks").json()["history"]
    assert history[0]["verdict"] == "likely"
    assert history[0]["correct"] == history[0]["asked"]


def test_no_tests_passed_fails_the_coding_cutoff(
    seeded_client: TestClient, db_session: Session
) -> None:
    register_and_login(seeded_client, "online-zero@example.com")
    done = _sit(seeded_client, db_session, "coding-round", 0)
    assert done["verdict"] == "not_yet" and done["sections"][0]["marks"] == 0
    attempts = db_session.scalars(select(Attempt)).all()
    assert attempts and not any(attempt.is_correct for attempt in attempts)


def test_answers_must_fit_the_question(seeded_client: TestClient) -> None:
    register_and_login(seeded_client, "online-guard@example.com")
    body = seeded_client.post("/api/me/assessment", json={"mock": "company-startup"}).json()
    kinds = {question["kind"]: question for question in body["questions"]}
    code = {"code": "x", "language": "python", "passed": 100}

    def put(kind: str, **answer: object):
        payload = {"slug": kinds[kind]["slug"], **answer}
        return seeded_client.put("/api/me/assessment/answer", json=payload)

    assert put("quiz", **code).status_code == 404
    assert put("coding", option="a").status_code == 404
    assert put("quiz").status_code == 422
    assert put("quiz", option="a", **code).status_code == 422
    assert put("coding", code="x").status_code == 422
    # More passes than there are tests is capped, not trusted.
    assert put("coding", **code).status_code == 204
    active = seeded_client.get("/api/me/assessment").json()["active"]
    saved = next(item for item in active["questions"] if item["code"])
    assert saved["passed"] == saved["total"]
    assert all(item["explanation"] is None for item in active["questions"])
    # An unfinished test gives nothing away.
    assert active["verdict"] is None and active["sections"] == []


def test_one_problem_of_two_is_only_enough_in_mass_hiring() -> None:
    def coding(key: str) -> float:
        return next(p["cutoff"] for p in MOCK_BY_KEY[key]["sections"] if p["kind"] == "coding")

    assert coding("company-tcs") == 0.5
    assert coding("coding-round") > 0.5 and coding("company-amazon") > 0.5
