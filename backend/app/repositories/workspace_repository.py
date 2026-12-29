from datetime import UTC, date, datetime, timedelta
from typing import TypeVar
from uuid import UUID

from app.core.enums import ActivityKind, AttemptStatus
from app.models.attempt import Attempt
from app.models.problem import Problem
from app.models.workspace import (
    AssessmentSession,
    ConnectedAccount,
    InterviewAnswer,
    JobApplication,
    LearnerProfile,
    PortfolioProject,
    RatingSnapshot,
)
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

Owned = TypeVar("Owned", PortfolioProject, JobApplication, AssessmentSession)


class WorkspaceRepository:
    def find_owned(
        self, session: Session, model: type[Owned], user_id: UUID, row_id: UUID
    ) -> Owned | None:
        """Every lookup by id also checks the owner."""
        return session.scalar(select(model).where(model.id == row_id, model.user_id == user_id))

    def get_profile(self, session: Session, user_id: UUID) -> LearnerProfile | None:
        return session.scalar(select(LearnerProfile).where(LearnerProfile.user_id == user_id))

    def list_accounts(self, session: Session, user_id: UUID) -> list[ConnectedAccount]:
        return list(
            session.scalars(
                select(ConnectedAccount)
                .where(ConnectedAccount.user_id == user_id)
                .order_by(ConnectedAccount.created_at)
            )
        )

    def get_account(
        self, session: Session, user_id: UUID, provider: str
    ) -> ConnectedAccount | None:
        return session.scalar(
            select(ConnectedAccount).where(
                ConnectedAccount.user_id == user_id, ConnectedAccount.provider == provider
            )
        )

    def list_projects(self, session: Session, user_id: UUID) -> list[PortfolioProject]:
        return list(
            session.scalars(
                select(PortfolioProject)
                .where(PortfolioProject.user_id == user_id)
                .order_by(PortfolioProject.created_at, PortfolioProject.name)
            )
        )

    def list_answers(self, session: Session, user_id: UUID) -> list[InterviewAnswer]:
        return list(
            session.scalars(select(InterviewAnswer).where(InterviewAnswer.user_id == user_id))
        )

    def list_applications(self, session: Session, user_id: UUID) -> list[JobApplication]:
        return list(
            session.scalars(
                select(JobApplication)
                .where(JobApplication.user_id == user_id)
                .order_by(JobApplication.next_date.nulls_last(), JobApplication.updated_at.desc())
            )
        )

    def active_assessment(
        self, session: Session, user_id: UUID, *, lock: bool = False
    ) -> AssessmentSession | None:
        stmt = select(AssessmentSession).where(
            AssessmentSession.user_id == user_id, AssessmentSession.status == "active"
        )
        return session.scalar(stmt.with_for_update() if lock else stmt)

    def completed_assessments(
        self, session: Session, user_id: UUID, limit: int = 30
    ) -> list[AssessmentSession]:
        return list(
            session.scalars(
                select(AssessmentSession)
                .where(
                    AssessmentSession.user_id == user_id, AssessmentSession.status == "completed"
                )
                .order_by(AssessmentSession.completed_at.desc())
                .limit(limit)
            )
        )

    def latest_completed_assessment(
        self, session: Session, user_id: UUID
    ) -> AssessmentSession | None:
        return session.scalar(
            select(AssessmentSession)
            .where(AssessmentSession.user_id == user_id, AssessmentSession.status == "completed")
            .order_by(AssessmentSession.completed_at.desc())
            .limit(1)
        )

    def record_snapshot(
        self,
        session: Session,
        user_id: UUID,
        day: date,
        score: float,
        dimensions: dict,
        proven: float,
    ) -> None:
        values = {"score": score, "dimensions": dimensions, "proven": proven}
        session.execute(
            insert(RatingSnapshot)
            .values(user_id=user_id, day=day, **values)
            .on_conflict_do_update(constraint="uq_rating_snapshots_user_day", set_=values)
        )

    def latest_snapshot(self, session: Session, user_id: UUID) -> RatingSnapshot | None:
        return session.scalar(
            select(RatingSnapshot)
            .where(RatingSnapshot.user_id == user_id)
            .order_by(RatingSnapshot.day.desc())
            .limit(1)
        )

    def list_snapshots(self, session: Session, user_id: UUID, since: date) -> list[RatingSnapshot]:
        return list(
            session.scalars(
                select(RatingSnapshot)
                .where(RatingSnapshot.user_id == user_id, RatingSnapshot.day >= since)
                .order_by(RatingSnapshot.day)
            )
        )

    def activity_by_day(self, session: Session, user_id: UUID, days: int) -> dict[date, int]:
        """Submitted attempts per UTC day."""
        day = func.date(func.timezone("UTC", Attempt.submitted_at))
        rows = session.execute(
            select(day, func.count())
            .where(
                Attempt.user_id == user_id,
                Attempt.status == AttemptStatus.SUBMITTED,
                Attempt.submitted_at >= datetime.now(UTC) - timedelta(days=days),
            )
            .group_by(day)
        )
        return {row[0]: int(row[1]) for row in rows}

    def solved_problem_slugs(self, session: Session, user_id: UUID) -> set[str]:
        return set(
            session.scalars(
                select(Problem.slug)
                .join(Attempt, Attempt.problem_id == Problem.id)
                .where(Attempt.user_id == user_id, Attempt.is_correct.is_(True))
                .distinct()
            )
        )

    def solved_count(self, session: Session, user_id: UUID) -> int:
        return (
            session.scalar(
                select(func.count(func.distinct(Attempt.problem_id)))
                .join(Problem, Problem.id == Attempt.problem_id)
                .where(
                    Attempt.user_id == user_id,
                    Attempt.is_correct.is_(True),
                    Problem.activity_kind == ActivityKind.CODING,
                )
            )
            or 0
        )
