from uuid import UUID

from app.core.security import hash_password
from app.core.services import attempt_service
from app.models.assessment import SkillMastery
from app.models.attempt import Attempt
from app.models.problem import Problem
from app.models.user import User
from app.repositories.problem_repository import ProblemRepository
from app.repositories.user_repository import UserRepository
from app.schemas.attempt import StartAttemptRequest, SubmitAttemptRequest
from app.seed.bootstrap import bootstrap_data
from app.seed.demo_script import DEMO_EMAIL
from app.seed.rescore import rescore_mastery
from app.seed.runner import run_seed
from sqlalchemy import func, select
from sqlalchemy.orm import Session


def test_bootstrap_syncs_catalog_without_touching_learner_data(
    db_session: Session, monkeypatch
) -> None:
    monkeypatch.setenv("SKILLENS_DEMO_PASSWORD", "demo-pass-123")
    run_seed(db_session, commit=False)

    user = UserRepository().create(
        db_session,
        email=DEMO_EMAIL,
        password_hash=hash_password("demo-pass-123"),
        display_name="Alex",
    )
    problem = ProblemRepository().find_published_by_slug(db_session, "valid-parentheses")
    assert problem is not None
    started = attempt_service.start_attempt(
        db_session,
        user,
        StartAttemptRequest(problem_id=problem.id, client_attempt_id="bootstrap-keep-1"),
    )
    attempt_service.submit_attempt(
        db_session,
        user,
        UUID(started.id),
        SubmitAttemptRequest(is_correct=True, time_spent_seconds=40),
    )

    before_problems = db_session.scalar(select(func.count()).select_from(Problem))
    before_attempts = db_session.scalar(select(func.count()).select_from(Attempt))

    # Simulate a deploy whose content differs from what is in the database.
    problem_id = problem.id
    problem.title = "Stale title"
    retired = Problem(
        slug="retired-problem",
        title="Retired",
        prompt_md="Old",
        difficulty=problem.difficulty,
        estimated_minutes=5,
        topic_id=problem.topic_id,
        is_published=True,
    )
    db_session.add(retired)
    db_session.flush()

    actions = bootstrap_data(db_session)

    synced = ProblemRepository().find_published_by_slug(db_session, "valid-parentheses")
    assert synced is not None
    assert synced.id == problem_id
    assert synced.title == "Valid Parentheses"
    assert db_session.scalar(select(Problem).where(Problem.slug == "retired-problem")) is not None
    assert ProblemRepository().find_published_by_slug(db_session, "retired-problem") is None
    before_problems += 1

    assert actions["catalog"] == "synced"
    assert actions["demo"] == "skipped"
    assert db_session.scalar(select(func.count()).select_from(Problem)) == before_problems
    assert db_session.scalar(select(func.count()).select_from(Attempt)) == before_attempts
    assert db_session.scalar(select(User).where(User.email == DEMO_EMAIL)) is not None


def test_bootstrap_skips_demo_without_password(monkeypatch) -> None:
    monkeypatch.delenv("SKILLENS_DEMO_PASSWORD", raising=False)
    monkeypatch.setattr("app.seed.bootstrap.run_seed", lambda _session: {})
    monkeypatch.setattr("app.seed.bootstrap.rescore_mastery", lambda _session: 0)
    actions = bootstrap_data(object())  # type: ignore[arg-type]
    assert actions == {"catalog": "synced", "demo": "skipped_no_password"}


def test_rescore_repairs_old_scores_and_is_stable(db_session: Session) -> None:
    run_seed(db_session, commit=False)
    user = UserRepository().create(
        db_session,
        email="rescore@example.com",
        password_hash=hash_password("rescore-pass-1"),
        display_name="Rescore",
    )
    for slug, correct in [("valid-parentheses", True), ("next-greater-element", False)]:
        problem = ProblemRepository().find_published_by_slug(db_session, slug)
        started = attempt_service.start_attempt(
            db_session,
            user,
            StartAttemptRequest(problem_id=problem.id, client_attempt_id=f"rescore-{slug}"),
        )
        attempt_service.submit_attempt(
            db_session,
            user,
            UUID(started.id),
            SubmitAttemptRequest(is_correct=correct, time_spent_seconds=40),
        )
    rescore_mastery(db_session)
    rows = db_session.scalars(select(SkillMastery).where(SkillMastery.user_id == user.id)).all()
    expected = {row.skill_id: (row.score, row.confidence, row.status) for row in rows}
    assert expected

    for row in rows:
        row.score = 0
    db_session.flush()

    assert rescore_mastery(db_session) == len(rows)
    assert {row.skill_id: (row.score, row.confidence, row.status) for row in rows} == expected
    assert rescore_mastery(db_session) == 0
