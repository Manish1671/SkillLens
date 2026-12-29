"""Study plan, problem sheet progress and spaced revision. All owned by one learner."""

import uuid
from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.workspace import _in, _user_fk

SHEET_STATUSES = ("todo", "solved", "revise")


class StudyPlan(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "study_plans"
    __table_args__ = (UniqueConstraint("user_id", name="uq_study_plans_user"),)

    user_id: Mapped[uuid.UUID] = _user_fk()
    target_date: Mapped[date] = mapped_column(Date, nullable=False)
    minutes_per_day: Mapped[int] = mapped_column(Integer, nullable=False)
    study_days: Mapped[list] = mapped_column(JSONB, nullable=False)  # 0 is Monday


class PlanTask(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "plan_tasks"
    __table_args__ = (Index("ix_plan_tasks_user_day", "user_id", "day"),)

    user_id: Mapped[uuid.UUID] = _user_fk()
    day: Mapped[date] = mapped_column(Date, nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    area: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    detail: Mapped[str] = mapped_column(Text, nullable=False, server_default="")
    minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    href: Mapped[str] = mapped_column(String(300), nullable=False)
    ref: Mapped[str] = mapped_column(String(160), nullable=False, server_default="")
    done_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    auto_done: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="false")


class SheetProgress(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "sheet_progress"
    __table_args__ = (
        UniqueConstraint("user_id", "slug", name="uq_sheet_progress_user_slug"),
        CheckConstraint(_in("status", SHEET_STATUSES), name="ck_sheet_progress_status"),
    )

    user_id: Mapped[uuid.UUID] = _user_fk()
    slug: Mapped[str] = mapped_column(String(160), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False, server_default="todo")
    note: Mapped[str] = mapped_column(Text, nullable=False, server_default="")


class ReviewItem(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "review_items"
    __table_args__ = (
        UniqueConstraint("user_id", "kind", "ref", name="uq_review_items_user_ref"),
        CheckConstraint(_in("kind", ("problem", "sheet")), name="ck_review_items_kind"),
        Index("ix_review_items_user_due", "user_id", "due_on"),
    )

    user_id: Mapped[uuid.UUID] = _user_fk()
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    ref: Mapped[str] = mapped_column(String(160), nullable=False)
    due_on: Mapped[date] = mapped_column(Date, nullable=False)
    interval_days: Mapped[int] = mapped_column(Integer, nullable=False, server_default="1")
    ease: Mapped[float] = mapped_column(Numeric(3, 2), nullable=False, server_default="2.30")
    reviews: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    lapses: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
