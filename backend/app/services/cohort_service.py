"""Batches: a placement officer sees how ready a group is. Students choose to join, and to leave."""

import secrets
from uuid import UUID

from app.core.catalog_errors import NotFoundError
from app.core.exceptions import AppError
from app.core.rate_limit import FailureLimiter
from app.models.attempt import Attempt
from app.models.user import User
from app.models.workspace import AssessmentSession, Cohort, CohortMember, RatingSnapshot
from app.schemas.cohort import (
    CohortFields,
    CohortList,
    CohortPreview,
    CohortReport,
    JoinedCohort,
    JoinRequest,
    MemberRow,
    OwnedCohort,
)
from app.seed.mock_bank import MOCK_BY_KEY
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

# No 0/O or 1/I/L, because codes are read out in classrooms.
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
CODE_LENGTH = 8
MAX_OWNED, MAX_JOINED, MAX_MEMBERS = 10, 5, 500


class CohortService:
    def __init__(self) -> None:
        self._guesses = FailureLimiter(limit=10)

    def listing(self, session: Session, user_id: UUID) -> CohortList:
        members = (
            select(CohortMember.cohort_id, func.count().label("count"))
            .group_by(CohortMember.cohort_id)
            .subquery()
        )
        owned = session.execute(
            select(Cohort, func.coalesce(members.c.count, 0))
            .outerjoin(members, members.c.cohort_id == Cohort.id)
            .where(Cohort.owner_id == user_id)
            .order_by(Cohort.created_at.desc())
        )
        joined = session.execute(
            select(Cohort, CohortMember, User.display_name)
            .join(CohortMember, CohortMember.cohort_id == Cohort.id)
            .join(User, User.id == Cohort.owner_id)
            .where(CohortMember.user_id == user_id)
            .order_by(CohortMember.created_at.desc())
        )
        return CohortList(
            owned=[self._owned(cohort, count) for cohort, count in owned],
            joined=[
                JoinedCohort(
                    id=cohort.id,
                    name=cohort.name,
                    college=cohort.college,
                    owner_name=owner,
                    roll_number=member.roll_number,
                    joined_at=member.created_at,
                )
                for cohort, member, owner in joined
            ],
        )

    # Owners

    def create(self, session: Session, user_id: UUID, payload: CohortFields) -> OwnedCohort:
        count = session.scalar(
            select(func.count()).select_from(Cohort).where(Cohort.owner_id == user_id)
        )
        if count >= MAX_OWNED:
            raise AppError(f"You can run {MAX_OWNED} batches at most.", "too_many_batches", 409)
        code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))
        row = Cohort(owner_id=user_id, name=payload.name, college=payload.college, join_code=code)
        session.add(row)
        session.commit()
        return self._owned(row, 0)

    def delete(self, session: Session, user_id: UUID, cohort_id: UUID) -> None:
        session.delete(self._own(session, user_id, cohort_id))
        session.commit()

    def remove(self, session: Session, user_id: UUID, cohort_id: UUID, member_id: UUID) -> None:
        self._own(session, user_id, cohort_id)
        row = session.scalar(
            select(CohortMember).where(
                CohortMember.id == member_id, CohortMember.cohort_id == cohort_id
            )
        )
        if row is not None:
            session.delete(row)
            session.commit()

    def report(self, session: Session, user_id: UUID, cohort_id: UUID) -> CohortReport:
        cohort = self._own(session, user_id, cohort_id)
        ids = select(CohortMember.user_id).where(CohortMember.cohort_id == cohort_id)
        latest = (
            select(RatingSnapshot)
            .where(RatingSnapshot.user_id.in_(ids))
            .distinct(RatingSnapshot.user_id)
            .order_by(RatingSnapshot.user_id, RatingSnapshot.day.desc())
        )
        snapshots = {row.user_id: row for row in session.scalars(latest)}
        practised = dict(
            session.execute(
                select(Attempt.user_id, func.date(func.max(Attempt.submitted_at)))
                .where(Attempt.user_id.in_(ids), Attempt.submitted_at.is_not(None))
                .group_by(Attempt.user_id)
            ).all()
        )
        tests = dict(
            session.execute(
                select(AssessmentSession.user_id, func.count())
                .where(
                    AssessmentSession.user_id.in_(ids),
                    AssessmentSession.status == "completed",
                    AssessmentSession.kind.in_(MOCK_BY_KEY),
                )
                .group_by(AssessmentSession.user_id)
            ).all()
        )
        people = session.execute(
            select(CohortMember, User.display_name)
            .join(User, User.id == CohortMember.user_id)
            .where(CohortMember.cohort_id == cohort_id)
            .order_by(CohortMember.roll_number, User.display_name)
        ).all()
        rows = []
        for member, name in people:
            snapshot = snapshots.get(member.user_id)
            proven = snapshot.proven if snapshot else None
            rows.append(
                MemberRow(
                    id=member.id,
                    name=name,
                    roll_number=member.roll_number,
                    score=float(snapshot.score) if snapshot else None,
                    proven=float(proven) if proven is not None else None,
                    areas=snapshot.dimensions if snapshot else {},
                    as_of=snapshot.day if snapshot else None,
                    last_practice=practised.get(member.user_id),
                    tests=tests.get(member.user_id, 0),
                )
            )
        return CohortReport(**self._owned(cohort, len(rows)).model_dump(), rows=rows)

    # Students

    def preview(self, session: Session, user_id: UUID, code: str) -> CohortPreview:
        cohort = self._by_code(session, user_id, code)
        owner = session.get(User, cohort.owner_id)
        return CohortPreview(
            name=cohort.name, college=cohort.college, owner_name=owner.display_name
        )

    def join(self, session: Session, user_id: UUID, payload: JoinRequest) -> CohortList:
        cohort = self._by_code(session, user_id, payload.code)
        if cohort.owner_id == user_id:
            raise AppError("You run this batch, so you cannot join it.", "own_batch", 409)
        joined = session.scalar(
            select(func.count()).select_from(CohortMember).where(CohortMember.user_id == user_id)
        )
        size = session.scalar(
            select(func.count())
            .select_from(CohortMember)
            .where(CohortMember.cohort_id == cohort.id)
        )
        if joined >= MAX_JOINED or size >= MAX_MEMBERS:
            raise AppError("This batch is full, or you are in too many already.", "batch_full", 409)
        session.add(
            CohortMember(
                cohort_id=cohort.id, user_id=user_id, roll_number=payload.roll_number.strip()
            )
        )
        try:
            session.commit()
        except IntegrityError:  # Already in it.
            session.rollback()
        return self.listing(session, user_id)

    def leave(self, session: Session, user_id: UUID, cohort_id: UUID) -> None:
        row = session.scalar(
            select(CohortMember).where(
                CohortMember.cohort_id == cohort_id, CohortMember.user_id == user_id
            )
        )
        if row is not None:
            session.delete(row)
            session.commit()

    # Internals

    @staticmethod
    def _own(session: Session, user_id: UUID, cohort_id: UUID) -> Cohort:
        row = session.scalar(
            select(Cohort).where(Cohort.id == cohort_id, Cohort.owner_id == user_id)
        )
        if row is None:
            raise NotFoundError("That batch does not exist.", "batch_not_found")
        return row

    def _by_code(self, session: Session, user_id: UUID, code: str) -> Cohort:
        self._guesses.check(str(user_id))
        clean = code.strip().upper().replace("-", "").replace(" ", "")
        row = session.scalar(select(Cohort).where(Cohort.join_code == clean))
        if row is None:
            self._guesses.record_failure(str(user_id))
            raise NotFoundError("No batch uses that code.", "batch_not_found")
        return row

    @staticmethod
    def _owned(row: Cohort, members: int) -> OwnedCohort:
        return OwnedCohort(
            id=row.id,
            name=row.name,
            college=row.college,
            join_code=row.join_code,
            members=members,
        )
