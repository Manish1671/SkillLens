"""Placement workspace, assessment sessions, aptitude dimension and code tests.

Revision ID: 005_placement_workspace
Revises: 004_placement_actions
Create Date: 2026-12-27
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "005_placement_workspace"
down_revision: str | Sequence[str] | None = "004_placement_actions"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

OLD_DIMENSIONS = ("dsa", "core_cs", "projects", "interview", "profile")
NEW_DIMENSIONS = ("dsa", "core_cs", "aptitude", "projects", "interview", "profile")
OLD_KINDS = ("dsa_problem", "cs_quiz", "assess_dimension")
NEW_KINDS = (*OLD_KINDS, "aptitude_quiz", "portfolio_task")
PROVIDERS = ("github", "leetcode", "codeforces", "codechef", "hackerrank", "geeksforgeeks")
APPLICATION_STATUSES = ("wishlist", "applied", "test", "interview", "offer", "rejected")
ASSESSMENT_STATUSES = ("active", "completed", "abandoned")

DIMENSION_CHECKS = (
    ("ck_target_requirements_dimension", "target_requirements", "dimension"),
    ("ck_dimension_skills_dimension", "dimension_skills", "dimension"),
    ("ck_placement_actions_target_dimension", "placement_actions", "target_dimension"),
)

NEW_TABLES = (
    "rating_snapshots",
    "assessment_sessions",
    "job_applications",
    "interview_answers",
    "portfolio_projects",
    "connected_accounts",
    "learner_profiles",
)


def _in(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN ({', '.join(repr(value) for value in values)})"


def _replace_checks(dimensions: tuple[str, ...], kinds: tuple[str, ...]) -> None:
    for name, table, column in DIMENSION_CHECKS:
        op.drop_constraint(name, table, type_="check")
        op.create_check_constraint(name, table, _in(column, dimensions))
    op.drop_constraint("ck_placement_actions_action_kind", "placement_actions", type_="check")
    op.create_check_constraint(
        "ck_placement_actions_action_kind", "placement_actions", _in("action_kind", kinds)
    )


def _json() -> postgresql.JSONB:
    return postgresql.JSONB(astext_type=sa.Text())


def _text_column(name: str, length: int | None = None) -> sa.Column:
    kind = sa.String(length=length) if length else sa.Text()
    return sa.Column(name, kind, nullable=False, server_default="")


def _user_table(name: str, *columns) -> None:
    """Every workspace table belongs to one learner and disappears with them."""
    op.create_table(
        name,
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        *columns,
        *(
            sa.Column(
                column,
                sa.DateTime(timezone=True),
                server_default=sa.text("now()"),
                nullable=False,
            )
            for column in ("created_at", "updated_at")
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )


def upgrade() -> None:
    _replace_checks(NEW_DIMENSIONS, NEW_KINDS)
    op.add_column("problems", sa.Column("code_spec", _json(), nullable=True))

    _user_table(
        "learner_profiles",
        _text_column("headline", 160),
        _text_column("college", 160),
        _text_column("degree", 120),
        sa.Column("graduation_year", sa.Integer(), nullable=True),
        _text_column("linkedin_url", 300),
        _text_column("resume_url", 500),
        sa.Column("resume_checks", _json(), nullable=False, server_default="[]"),
        sa.Column("weekly_goal", sa.Integer(), nullable=False, server_default="5"),
        sa.UniqueConstraint("user_id", name="uq_learner_profiles_user"),
    )
    _user_table(
        "connected_accounts",
        sa.Column("provider", sa.String(length=32), nullable=False),
        sa.Column("handle", sa.String(length=80), nullable=False),
        sa.Column("stats", _json(), nullable=False, server_default="{}"),
        sa.Column("synced_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("user_id", "provider", name="uq_connected_accounts_user_provider"),
        sa.CheckConstraint(_in("provider", PROVIDERS), name="ck_connected_accounts_provider"),
    )
    _user_table(
        "portfolio_projects",
        sa.Column("name", sa.String(length=120), nullable=False),
        _text_column("summary"),
        sa.Column("tech", _json(), nullable=False, server_default="[]"),
        _text_column("repo_url", 300),
        _text_column("live_url", 300),
        sa.Column("checks", _json(), nullable=False, server_default="[]"),
    )
    op.create_index("ix_portfolio_projects_user", "portfolio_projects", ["user_id"])
    _user_table(
        "interview_answers",
        sa.Column("question_slug", sa.String(length=80), nullable=False),
        _text_column("answer_text"),
        sa.Column("rating", sa.Integer(), nullable=True),
        sa.Column("practice_count", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("user_id", "question_slug", name="uq_interview_answers_user_question"),
        sa.CheckConstraint(
            "rating IS NULL OR rating BETWEEN 1 AND 5", name="ck_interview_answers_rating"
        ),
    )
    _user_table(
        "job_applications",
        sa.Column("company", sa.String(length=120), nullable=False),
        sa.Column("role", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="wishlist"),
        _text_column("next_step", 160),
        sa.Column("next_date", sa.Date(), nullable=True),
        _text_column("link", 500),
        _text_column("package", 60),
        _text_column("notes"),
        sa.CheckConstraint(_in("status", APPLICATION_STATUSES), name="ck_job_applications_status"),
    )
    op.create_index("ix_job_applications_user", "job_applications", ["user_id"])
    _user_table(
        "assessment_sessions",
        sa.Column("focus", sa.String(length=32), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="active"),
        sa.Column("items", _json(), nullable=False),
        sa.Column("answers", _json(), nullable=False, server_default="{}"),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            _in("status", ASSESSMENT_STATUSES), name="ck_assessment_sessions_status"
        ),
    )
    op.create_index("ix_assessment_sessions_user", "assessment_sessions", ["user_id"])
    op.create_index(
        "uq_assessment_sessions_active_user",
        "assessment_sessions",
        ["user_id"],
        unique=True,
        postgresql_where=sa.text("status = 'active'"),
    )
    _user_table(
        "rating_snapshots",
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("score", sa.Numeric(precision=5, scale=1), nullable=False),
        sa.Column("dimensions", _json(), nullable=False, server_default="{}"),
        sa.UniqueConstraint("user_id", "day", name="uq_rating_snapshots_user_day"),
    )


def downgrade() -> None:
    for table in NEW_TABLES:
        op.drop_table(table)
    op.drop_column("problems", "code_spec")
    # Rows using the new values would violate the old constraints.
    op.execute(
        "DELETE FROM placement_actions WHERE target_dimension = 'aptitude' "
        "OR action_kind IN ('aptitude_quiz', 'portfolio_task')"
    )
    op.execute("DELETE FROM target_requirements WHERE dimension = 'aptitude'")
    op.execute("DELETE FROM dimension_skills WHERE dimension = 'aptitude'")
    _replace_checks(OLD_DIMENSIONS, OLD_KINDS)
