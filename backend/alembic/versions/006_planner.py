"""Study plan, problem sheet, revision and timed mock tests.

Revision ID: 006_planner
Revises: 005_placement_workspace
Create Date: 2026-12-27
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "006_planner"
down_revision: str | Sequence[str] | None = "005_placement_workspace"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TABLES = ("review_items", "sheet_progress", "plan_tasks", "study_plans")
SESSION_COLUMNS = ("duration_seconds", "title", "kind")


def _column(name: str, kind, default: str | None = None, *, nullable: bool = False) -> sa.Column:
    return sa.Column(name, kind, nullable=nullable, server_default=default)


def _user_table(name: str, *columns) -> None:
    now = sa.text("now()")
    op.create_table(
        name,
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        *columns,
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )


def upgrade() -> None:
    op.add_column("assessment_sessions", _column("kind", sa.String(40), "assessment"))
    op.add_column("assessment_sessions", _column("title", sa.String(120), "Assessment"))
    op.add_column("assessment_sessions", _column("duration_seconds", sa.Integer(), nullable=True))

    _user_table(
        "study_plans",
        _column("target_date", sa.Date()),
        _column("minutes_per_day", sa.Integer()),
        _column("study_days", postgresql.JSONB(astext_type=sa.Text())),
        sa.UniqueConstraint("user_id", name="uq_study_plans_user"),
    )
    _user_table(
        "plan_tasks",
        _column("day", sa.Date()),
        _column("position", sa.Integer()),
        _column("kind", sa.String(16)),
        _column("area", sa.String(32)),
        _column("title", sa.String(200)),
        _column("detail", sa.Text(), ""),
        _column("minutes", sa.Integer()),
        _column("href", sa.String(300)),
        _column("ref", sa.String(160), ""),
        _column("done_at", sa.DateTime(timezone=True), nullable=True),
        _column("auto_done", sa.Boolean(), "false"),
    )
    op.create_index("ix_plan_tasks_user_day", "plan_tasks", ["user_id", "day"])
    _user_table(
        "sheet_progress",
        _column("slug", sa.String(160)),
        _column("status", sa.String(16), "todo"),
        _column("note", sa.Text(), ""),
        sa.UniqueConstraint("user_id", "slug", name="uq_sheet_progress_user_slug"),
        sa.CheckConstraint(
            "status IN ('todo', 'solved', 'revise')", name="ck_sheet_progress_status"
        ),
    )
    _user_table(
        "review_items",
        _column("kind", sa.String(16)),
        _column("ref", sa.String(160)),
        _column("due_on", sa.Date()),
        _column("interval_days", sa.Integer(), "1"),
        _column("ease", sa.Numeric(3, 2), "2.30"),
        _column("reviews", sa.Integer(), "0"),
        _column("lapses", sa.Integer(), "0"),
        sa.UniqueConstraint("user_id", "kind", "ref", name="uq_review_items_user_ref"),
        sa.CheckConstraint("kind IN ('problem', 'sheet')", name="ck_review_items_kind"),
    )
    op.create_index("ix_review_items_user_due", "review_items", ["user_id", "due_on"])


def downgrade() -> None:
    for table in TABLES:
        op.drop_table(table)
    for column in SESSION_COLUMNS:
        op.drop_column("assessment_sessions", column)
