"""Interview coach, proven scores, round outcomes, account safety, emails and batches.

Revision ID: 007_proof_and_people
Revises: 006_planner
Create Date: 2026-12-28
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "007_proof_and_people"
down_revision: str | Sequence[str] | None = "006_planner"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

JSON = postgresql.JSONB(astext_type=sa.Text())
WHEN = sa.DateTime(timezone=True)

# (table, column, type, default). A column without a default may be empty.
ADDED = (
    ("users", "email_verified_at", WHEN, None),
    ("users", "token_version", sa.Integer(), "0"),
    ("learner_profiles", "weekly_email", sa.Boolean(), "false"),
    ("learner_profiles", "reminder_email", sa.Boolean(), "false"),
    ("learner_profiles", "last_weekly_on", sa.Date(), None),
    ("learner_profiles", "last_reminder_on", sa.Date(), None),
    ("interview_answers", "coach_score", sa.Numeric(3, 2), None),
    ("job_applications", "rounds", JSON, "[]"),
    ("rating_snapshots", "proven", sa.Numeric(5, 1), None),
)


def _column(name: str, kind, default: str | None = None, *, nullable: bool = False) -> sa.Column:
    return sa.Column(name, kind, nullable=nullable, server_default=default)


def _table(name: str, *columns) -> None:
    now = sa.text("now()")
    op.create_table(
        name,
        _column("id", sa.UUID()),
        *columns,
        sa.Column("created_at", WHEN, server_default=now, nullable=False),
        sa.Column("updated_at", WHEN, server_default=now, nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def upgrade() -> None:
    for table, name, kind, default in ADDED:
        op.add_column(table, _column(name, kind, default, nullable=default is None))

    _table(
        "interview_sessions",
        _column("user_id", sa.UUID()),
        _column("project_id", sa.UUID(), nullable=True),
        _column("topic", sa.String(16)),
        _column("use_ai", sa.Boolean(), "false"),
        _column("status", sa.String(16), "active"),
        _column("plan", JSON),
        _column("turns", JSON),
        _column("ai_calls", sa.Integer(), "0"),
        _column("score", sa.Numeric(3, 2), nullable=True),
        _column("completed_at", WHEN, nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["portfolio_projects.id"], ondelete="SET NULL"),
        sa.CheckConstraint(
            "status IN ('active', 'completed', 'abandoned')", name="ck_interview_sessions_status"
        ),
    )
    op.create_index("ix_interview_sessions_user", "interview_sessions", ["user_id"])
    op.create_index("ix_interview_sessions_created", "interview_sessions", ["created_at"])
    op.create_index(
        "uq_interview_sessions_active_user",
        "interview_sessions",
        ["user_id"],
        unique=True,
        postgresql_where=sa.text("status = 'active'"),
    )

    _table(
        "cohorts",
        _column("owner_id", sa.UUID()),
        _column("name", sa.String(120)),
        _column("college", sa.String(160), ""),
        _column("join_code", sa.String(12)),
        sa.ForeignKeyConstraint(["owner_id"], ["users.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("join_code", name="uq_cohorts_join_code"),
    )
    op.create_index("ix_cohorts_owner", "cohorts", ["owner_id"])
    _table(
        "cohort_members",
        _column("cohort_id", sa.UUID()),
        _column("user_id", sa.UUID()),
        _column("roll_number", sa.String(40), ""),
        sa.ForeignKeyConstraint(["cohort_id"], ["cohorts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("cohort_id", "user_id", name="uq_cohort_members_cohort_user"),
    )
    op.create_index("ix_cohort_members_user", "cohort_members", ["user_id"])


def downgrade() -> None:
    for table in ("cohort_members", "cohorts", "interview_sessions"):
        op.drop_table(table)
    for table, name, _, _ in reversed(ADDED):
        op.drop_column(table, name)
