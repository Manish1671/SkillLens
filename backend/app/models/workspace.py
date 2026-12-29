"""Learner-owned workspace: profile, connected accounts, projects, interviews, applications."""

import uuid
from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

PROVIDERS = (
    "github",
    "leetcode",
    "codeforces",
    "codechef",
    "hackerrank",
    "geeksforgeeks",
)
APPLICATION_STATUSES = ("wishlist", "applied", "test", "interview", "offer", "rejected")
ASSESSMENT_STATUSES = ("active", "completed", "abandoned")


def _in(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN ({', '.join(repr(value) for value in values)})"


def _user_fk() -> Mapped[uuid.UUID]:
    return mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )


class LearnerProfile(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "learner_profiles"
    __table_args__ = (UniqueConstraint("user_id", name="uq_learner_profiles_user"),)

    user_id: Mapped[uuid.UUID] = _user_fk()
    headline: Mapped[str] = mapped_column(String(160), nullable=False, server_default="")
    college: Mapped[str] = mapped_column(String(160), nullable=False, server_default="")
    degree: Mapped[str] = mapped_column(String(120), nullable=False, server_default="")
    graduation_year: Mapped[int] = mapped_column(Integer, nullable=True)
    linkedin_url: Mapped[str] = mapped_column(String(300), nullable=False, server_default="")
    resume_url: Mapped[str] = mapped_column(String(500), nullable=False, server_default="")
    resume_checks: Mapped[list] = mapped_column(JSONB, nullable=False, server_default="[]")
    weekly_goal: Mapped[int] = mapped_column(Integer, nullable=False, server_default="5")
    # Emails are opt-in, and only go to verified addresses.
    weekly_email: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    reminder_email: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    last_weekly_on: Mapped[date] = mapped_column(Date, nullable=True)
    last_reminder_on: Mapped[date] = mapped_column(Date, nullable=True)


class ConnectedAccount(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "connected_accounts"
    __table_args__ = (
        UniqueConstraint("user_id", "provider", name="uq_connected_accounts_user_provider"),
        CheckConstraint(_in("provider", PROVIDERS), name="ck_connected_accounts_provider"),
    )

    user_id: Mapped[uuid.UUID] = _user_fk()
    provider: Mapped[str] = mapped_column(String(32), nullable=False)
    handle: Mapped[str] = mapped_column(String(80), nullable=False)
    stats: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default="{}")
    synced_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)


class PortfolioProject(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "portfolio_projects"
    __table_args__ = (Index("ix_portfolio_projects_user", "user_id"),)

    user_id: Mapped[uuid.UUID] = _user_fk()
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False, server_default="")
    tech: Mapped[list] = mapped_column(JSONB, nullable=False, server_default="[]")
    repo_url: Mapped[str] = mapped_column(String(300), nullable=False, server_default="")
    live_url: Mapped[str] = mapped_column(String(300), nullable=False, server_default="")
    checks: Mapped[list] = mapped_column(JSONB, nullable=False, server_default="[]")


class InterviewAnswer(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "interview_answers"
    __table_args__ = (
        UniqueConstraint("user_id", "question_slug", name="uq_interview_answers_user_question"),
        CheckConstraint(
            "rating IS NULL OR rating BETWEEN 1 AND 5", name="ck_interview_answers_rating"
        ),
    )

    user_id: Mapped[uuid.UUID] = _user_fk()
    question_slug: Mapped[str] = mapped_column(String(80), nullable=False)
    answer_text: Mapped[str] = mapped_column(Text, nullable=False, server_default="")
    rating: Mapped[int] = mapped_column(Integer, nullable=True)
    practice_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    # Out of 5, from the AI interviewer. Counts in full, unlike the learner's own rating.
    coach_score: Mapped[float] = mapped_column(Numeric(3, 2), nullable=True)


class JobApplication(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "job_applications"
    __table_args__ = (
        Index("ix_job_applications_user", "user_id"),
        CheckConstraint(_in("status", APPLICATION_STATUSES), name="ck_job_applications_status"),
    )

    user_id: Mapped[uuid.UUID] = _user_fk()
    company: Mapped[str] = mapped_column(String(120), nullable=False)
    role: Mapped[str] = mapped_column(String(120), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default="wishlist")
    next_step: Mapped[str] = mapped_column(String(160), nullable=False, server_default="")
    next_date: Mapped[date] = mapped_column(Date, nullable=True)
    link: Mapped[str] = mapped_column(String(500), nullable=False, server_default="")
    package: Mapped[str] = mapped_column(String(60), nullable=False, server_default="")
    notes: Mapped[str] = mapped_column(Text, nullable=False, server_default="")
    # [{id, name, result, day, score}]: score is the learner's rating when the round was added.
    rounds: Mapped[list] = mapped_column(JSONB, nullable=False, server_default="[]")


class AssessmentSession(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A frozen set of questions, so a refresh or a new device resumes the same test."""

    __tablename__ = "assessment_sessions"
    __table_args__ = (
        CheckConstraint(_in("status", ASSESSMENT_STATUSES), name="ck_assessment_sessions_status"),
        Index(
            "uq_assessment_sessions_active_user",
            "user_id",
            unique=True,
            postgresql_where=text("status = 'active'"),
        ),
        Index("ix_assessment_sessions_user", "user_id"),
    )

    user_id: Mapped[uuid.UUID] = _user_fk()
    focus: Mapped[str] = mapped_column(String(32), nullable=True)
    # "assessment", "drill" (one skill) or the key of a timed mock.
    kind: Mapped[str] = mapped_column(String(40), nullable=False, server_default="assessment")
    title: Mapped[str] = mapped_column(String(120), nullable=False, server_default="Assessment")
    duration_seconds: Mapped[int] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default="active")
    items: Mapped[list] = mapped_column(JSONB, nullable=False)
    answers: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default="{}")
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)


class RatingSnapshot(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """One row per learner per day, for the progress chart."""

    __tablename__ = "rating_snapshots"
    __table_args__ = (UniqueConstraint("user_id", "day", name="uq_rating_snapshots_user_day"),)

    user_id: Mapped[uuid.UUID] = _user_fk()
    day: Mapped[date] = mapped_column(Date, nullable=False)
    score: Mapped[float] = mapped_column(Numeric(5, 1), nullable=False)
    dimensions: Mapped[dict] = mapped_column(JSONB, nullable=False, server_default="{}")
    proven: Mapped[float] = mapped_column(Numeric(5, 1), nullable=True)


class InterviewSession(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """One mock interview: the questions planned, and each question asked with its answer."""

    __tablename__ = "interview_sessions"
    __table_args__ = (
        CheckConstraint(_in("status", ASSESSMENT_STATUSES), name="ck_interview_sessions_status"),
        Index(
            "uq_interview_sessions_active_user",
            "user_id",
            unique=True,
            postgresql_where=text("status = 'active'"),
        ),
        Index("ix_interview_sessions_user", "user_id"),
        Index("ix_interview_sessions_created", "created_at"),
    )

    user_id: Mapped[uuid.UUID] = _user_fk()
    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("portfolio_projects.id", ondelete="SET NULL"), nullable=True
    )
    topic: Mapped[str] = mapped_column(String(16), nullable=False)
    use_ai: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default="active")
    plan: Mapped[list] = mapped_column(JSONB, nullable=False)
    turns: Mapped[list] = mapped_column(JSONB, nullable=False)
    ai_calls: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    score: Mapped[float] = mapped_column(Numeric(3, 2), nullable=True)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)


class Cohort(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A batch run by a placement officer. Students join with a code and can leave."""

    __tablename__ = "cohorts"
    __table_args__ = (
        UniqueConstraint("join_code", name="uq_cohorts_join_code"),
        Index("ix_cohorts_owner", "owner_id"),
    )

    owner_id: Mapped[uuid.UUID] = _user_fk()
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    college: Mapped[str] = mapped_column(String(160), nullable=False, server_default="")
    join_code: Mapped[str] = mapped_column(String(12), nullable=False)


class CohortMember(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "cohort_members"
    __table_args__ = (
        UniqueConstraint("cohort_id", "user_id", name="uq_cohort_members_cohort_user"),
        Index("ix_cohort_members_user", "user_id"),
    )

    cohort_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("cohorts.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = _user_fk()
    roll_number: Mapped[str] = mapped_column(String(40), nullable=False, server_default="")
