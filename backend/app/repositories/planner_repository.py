from datetime import UTC, date, datetime, timedelta
from uuid import UUID

from app.models.planner import PlanTask, ReviewItem, SheetProgress, StudyPlan
from app.seed.sheet import SHEET_BY_PRACTICE, SHEET_BY_SLUG
from sqlalchemy import delete, func, or_, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

FIRST_REVIEW_DAYS = 3


class PlannerRepository:
    def get_plan(self, session: Session, user_id: UUID) -> StudyPlan | None:
        return session.scalar(select(StudyPlan).where(StudyPlan.user_id == user_id))

    def list_tasks(self, session: Session, user_id: UUID, start: date, end: date) -> list[PlanTask]:
        return list(
            session.scalars(
                select(PlanTask)
                .where(PlanTask.user_id == user_id, PlanTask.day.between(start, end))
                .order_by(PlanTask.day, PlanTask.position)
            )
        )

    def get_task(self, session: Session, user_id: UUID, task_id: UUID) -> PlanTask | None:
        return session.scalar(
            select(PlanTask).where(PlanTask.id == task_id, PlanTask.user_id == user_id)
        )

    def drop_open_tasks(self, session: Session, user_id: UUID, start: date) -> None:
        """Rebuilding never removes finished work or the record of past days."""
        session.execute(
            delete(PlanTask).where(
                PlanTask.user_id == user_id, PlanTask.day >= start, PlanTask.done_at.is_(None)
            )
        )

    def task_refs(self, session: Session, user_id: UUID, today: date) -> set[str]:
        """Work already planned or finished. Missed tasks may be planned again."""
        return set(
            session.scalars(
                select(PlanTask.ref).where(
                    PlanTask.user_id == user_id,
                    PlanTask.ref != "",
                    or_(PlanTask.done_at.is_not(None), PlanTask.day >= today),
                )
            )
        )

    # Problem sheet

    def sheet_rows(self, session: Session, user_id: UUID) -> dict[str, SheetProgress]:
        rows = session.scalars(select(SheetProgress).where(SheetProgress.user_id == user_id))
        return {row.slug: row for row in rows}

    def save_sheet(
        self,
        session: Session,
        user_id: UUID,
        slug: str,
        status: str,
        note: str,
        today: date,
        *,
        before: str = "todo",
    ) -> SheetProgress:
        """`before` is the status shown until now for a problem that was never saved."""
        practice_slug = SHEET_BY_SLUG[slug]["practice_slug"]
        row = session.scalar(
            select(SheetProgress).where(
                SheetProgress.user_id == user_id, SheetProgress.slug == slug
            )
        )
        if row is None:
            row = SheetProgress(user_id=user_id, slug=slug, status=before, note="")
            session.add(row)
        if status != row.status:
            if status == "todo":
                self._forget(session, user_id, "problem", practice_slug)
            else:
                days = 1 if status == "revise" else FIRST_REVIEW_DAYS
                due_on = today + timedelta(days=days)
                self._schedule(session, user_id, "problem", practice_slug, due_on, days)
        row.status, row.note = status, note
        session.flush()
        return row

    def import_solved(self, session: Session, user_id: UUID, recent: list[dict]) -> None:
        """Tick sheet problems LeetCode reports as solved. A learner's own choice is kept."""
        slugs = {item.get("slug") for item in recent} & set(SHEET_BY_SLUG)
        if not slugs:
            return
        known = self.sheet_rows(session, user_id)
        today = datetime.now(UTC).date()
        for slug in sorted(slugs - set(known)):
            self.save_sheet(session, user_id, slug, "solved", "", today)

    # Revision

    def list_reviews(self, session: Session, user_id: UUID) -> list[ReviewItem]:
        return list(
            session.scalars(
                select(ReviewItem)
                .where(ReviewItem.user_id == user_id)
                .order_by(ReviewItem.due_on, ReviewItem.created_at, ReviewItem.ref)
            )
        )

    def due_count(self, session: Session, user_id: UUID, today: date) -> int:
        return (
            session.scalar(
                select(func.count())
                .select_from(ReviewItem)
                .where(ReviewItem.user_id == user_id, ReviewItem.due_on <= today)
            )
            or 0
        )

    def get_review(self, session: Session, user_id: UUID, item_id: UUID) -> ReviewItem | None:
        return session.scalar(
            select(ReviewItem).where(ReviewItem.id == item_id, ReviewItem.user_id == user_id)
        )

    def schedule_problem(
        self,
        session: Session,
        user_id: UUID,
        slug: str,
        *,
        correct: bool,
        is_quiz: bool,
        today: date,
    ) -> None:
        """Wrong answers return tomorrow. Solved coding problems return in a few days."""
        if correct and is_quiz:
            return
        if correct and slug in SHEET_BY_PRACTICE:
            session.execute(
                update(SheetProgress)
                .where(
                    SheetProgress.user_id == user_id,
                    SheetProgress.slug == SHEET_BY_PRACTICE[slug]["slug"],
                    SheetProgress.status == "todo",
                )
                .values(status="solved")
            )
        days = FIRST_REVIEW_DAYS if correct else 1
        self._schedule(
            session,
            user_id,
            "problem",
            slug,
            today + timedelta(days=days),
            days,
            keep_existing=correct,
        )

    def _schedule(
        self,
        session: Session,
        user_id: UUID,
        kind: str,
        ref: str,
        due_on: date,
        interval: int,
        *,
        keep_existing: bool = False,
    ) -> None:
        stmt = insert(ReviewItem).values(
            user_id=user_id, kind=kind, ref=ref, due_on=due_on, interval_days=interval
        )
        if keep_existing:
            stmt = stmt.on_conflict_do_nothing(constraint="uq_review_items_user_ref")
        else:
            stmt = stmt.on_conflict_do_update(
                constraint="uq_review_items_user_ref",
                set_={"due_on": due_on, "interval_days": interval},
            )
        session.execute(stmt)

    def _forget(self, session: Session, user_id: UUID, kind: str, ref: str) -> None:
        session.execute(
            delete(ReviewItem).where(
                ReviewItem.user_id == user_id, ReviewItem.kind == kind, ReviewItem.ref == ref
            )
        )
