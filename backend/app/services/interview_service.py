"""Mock interviews: one question at a time, feedback after each answer, a follow-up when useful."""

import random
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.core.config import settings
from app.core.exceptions import AppError
from app.domain.interview_coach import (
    MIXED,
    PROJECT_QUESTIONS,
    QUESTIONS,
    Feedback,
    follow_up_limit,
    interview_score,
    review_by_rules,
)
from app.models.workspace import InterviewAnswer, InterviewSession, PortfolioProject
from app.repositories.workspace_repository import WorkspaceRepository
from app.schemas.interview import (
    CoachAnswerRequest,
    CoachHistoryItem,
    CoachResponse,
    CoachSession,
    StartCoachRequest,
)
from app.seed.interview_bank import INTERVIEW_BY_SLUG, INTERVIEW_QUESTIONS
from app.services.interview_ai import InterviewAI
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

# A second click while an answer is being read must not pay for a second reading.
READING_LIMIT = timedelta(seconds=120)
HISTORY = 12


class CoachStateError(AppError):
    def __init__(self, detail: str, code: str) -> None:
        super().__init__(detail=detail, code=code, status_code=409)


def _pick(category: str, count: int, practised: set[str], taken: set[str]) -> list[dict]:
    """Questions not practised yet come first."""
    pool = [
        item
        for item in INTERVIEW_QUESTIONS
        if item["category"] == category and item["slug"] not in taken
    ]
    random.shuffle(pool)
    pool.sort(key=lambda item: item["slug"] in practised)
    return pool[:count]


class InterviewService:
    def __init__(self, workspace: WorkspaceRepository, ai: InterviewAI) -> None:
        self._repo = workspace
        self._ai = ai

    # Reading

    def overview(self, session: Session, user_id: UUID) -> CoachResponse:
        active = self._active(session, user_id)
        done = session.scalars(
            select(InterviewSession)
            .where(InterviewSession.user_id == user_id, InterviewSession.status == "completed")
            .order_by(InterviewSession.completed_at.desc())
            .limit(HISTORY)
        ).all()
        return CoachResponse(
            ai_available=self._ai.available,
            ai_left=self._ai_left(session, user_id) if self._ai.available else 0,
            active=self._to_response(active) if active else None,
            latest=self._to_response(done[0]) if done else None,
            history=[CoachHistoryItem.model_validate(row) for row in done],
        )

    # Taking part

    def start(self, session: Session, user_id: UUID, payload: StartCoachRequest) -> CoachSession:
        existing = self._active(session, user_id)
        if existing is not None:
            return self._to_response(existing)
        project = None
        if payload.topic == "project" and payload.project_id:
            project = self._repo.find_owned(session, PortfolioProject, user_id, payload.project_id)
            if project is None:
                raise CoachStateError("That project no longer exists.", "project_not_found")
        plan = self._plan(session, user_id, payload.topic, project)
        row = InterviewSession(
            user_id=user_id,
            project_id=project.id if project else None,
            topic=payload.topic,
            use_ai=payload.use_ai and self._ai.available,
            plan=plan,
            turns=[self._turn(plan[0])],
            ai_calls=0,
        )
        session.add(row)
        try:
            session.commit()
        except IntegrityError:  # Two tabs started at once.
            session.rollback()
            row = self._require(session, user_id)
        return self._to_response(row)

    def answer(self, session: Session, user_id: UUID, payload: CoachAnswerRequest) -> CoachSession:
        row = self._require(session, user_id, lock=True)
        turn = self._open_turn(row, payload.turn)
        now = datetime.now(UTC)
        started = turn.get("reading_since")
        if started and now - datetime.fromisoformat(started) < READING_LIMIT:
            raise CoachStateError("Your answer is still being read.", "answer_in_progress")
        follow_up_wanted = self._follow_ups(row, turn["slug"]) < follow_up_limit(row.topic)
        notice = None
        exchange = None
        if row.use_ai:
            if self._ai_left(session, user_id) > 0:
                exchange = self._exchange(session, user_id, row, turn, payload, follow_up_wanted)
                row.ai_calls += 1
            else:
                notice = "Today's AI feedback is used up, so this is from our checklist."
        row.turns = [*row.turns[:-1], {**turn, "reading_since": now.isoformat()}]
        # Reading takes a while. Do not hold a lock or a database connection during it.
        session.commit()

        feedback: Feedback | None = None
        if exchange is not None:
            feedback = self._ai.review(exchange)
            if feedback is None:
                notice = "The AI interviewer did not reply, so this is from our checklist."
        if feedback is None:
            feedback = review_by_rules(
                turn["category"],
                payload.answer,
                payload.seconds,
                spoken=payload.spoken,
                asked={item["question"] for item in row.turns},
            )

        row = self._require(session, user_id, lock=True)
        turn = self._open_turn(row, payload.turn)
        done = {
            **turn,
            "answer": payload.answer,
            "seconds": payload.seconds,
            "spoken": payload.spoken,
            "feedback": {**asdict(feedback), "score": feedback.score, "notice": notice},
        }
        done.pop("reading_since", None)
        turns = [*row.turns[:-1], done]
        following = self._next(row, done, feedback.follow_up if follow_up_wanted else None)
        if following:
            turns.append(following)
        row.turns = turns
        if following is None:
            self._complete(session, row)
        session.commit()
        return self._to_response(row)

    def finish(self, session: Session, user_id: UUID) -> CoachSession:
        """End early. Only the questions that were answered count."""
        row = self._require(session, user_id, lock=True)
        answered = [turn for turn in row.turns if turn.get("feedback")]
        if not answered:
            raise CoachStateError("Answer at least one question first.", "nothing_answered")
        row.turns = answered
        self._complete(session, row)
        session.commit()
        return self._to_response(row)

    def discard(self, session: Session, user_id: UUID) -> None:
        row = self._active(session, user_id, lock=True)
        if row is not None:
            row.status = "abandoned"
            session.commit()

    # Internals

    def _active(
        self, session: Session, user_id: UUID, *, lock: bool = False
    ) -> InterviewSession | None:
        stmt = select(InterviewSession).where(
            InterviewSession.user_id == user_id, InterviewSession.status == "active"
        )
        if lock:
            stmt = stmt.with_for_update().execution_options(populate_existing=True)
        return session.scalar(stmt)

    def _require(self, session: Session, user_id: UUID, *, lock: bool = False) -> InterviewSession:
        row = self._active(session, user_id, lock=lock)
        if row is None:
            raise CoachStateError("No interview is running.", "no_active_interview")
        return row

    @staticmethod
    def _open_turn(row: InterviewSession, index: int) -> dict:
        if index != len(row.turns) - 1 or row.turns[index].get("feedback"):
            raise CoachStateError("That question is already answered.", "turn_closed")
        return row.turns[index]

    def _plan(
        self, session: Session, user_id: UUID, topic: str, project: PortfolioProject | None
    ) -> list[dict]:
        practised = {row.question_slug for row in self._repo.list_answers(session, user_id)}
        if topic == "mixed":
            chosen: list[dict] = []
            for category in MIXED:
                chosen += _pick(category, 1, practised, {item["slug"] for item in chosen})
        else:
            count = PROJECT_QUESTIONS if topic == "project" else QUESTIONS
            chosen = _pick(topic, count, practised, set())
        return [
            {
                "slug": item["slug"],
                "category": item["category"],
                "question": f"About {project.name}: {item['question']}"
                if project
                else item["question"],
            }
            for item in chosen
        ]

    @staticmethod
    def _turn(item: dict, follow_up: str | None = None) -> dict:
        return {
            **item,
            "question": follow_up or item["question"],
            "kind": "follow_up" if follow_up else "main",
        }

    @staticmethod
    def _follow_ups(row: InterviewSession, slug: str) -> int:
        return sum(turn["slug"] == slug and turn["kind"] == "follow_up" for turn in row.turns)

    def _next(self, row: InterviewSession, done: dict, follow_up: str | None) -> dict | None:
        item = {key: done[key] for key in ("slug", "category", "question")}
        if follow_up:
            return self._turn(item, follow_up)
        slugs = [planned["slug"] for planned in row.plan]
        place = slugs.index(done["slug"]) + 1
        return self._turn(row.plan[place]) if place < len(row.plan) else None

    def _exchange(
        self,
        session: Session,
        user_id: UUID,
        row: InterviewSession,
        turn: dict,
        payload: CoachAnswerRequest,
        follow_up_wanted: bool,
    ) -> dict:
        question = INTERVIEW_BY_SLUG.get(turn["slug"], {})
        exchange = {
            "topic": turn["category"],
            "question": turn["question"],
            "what_a_good_answer_shows": question.get("looking_for", ""),
            "answer": payload.answer,
            "spoken": payload.spoken,
            "follow_up_wanted": follow_up_wanted,
            "earlier_in_this_question": [
                {"question": item["question"], "answer": item["answer"]}
                for item in row.turns[:-1]
                if item["slug"] == turn["slug"]
            ],
        }
        if row.project_id:
            project = self._repo.find_owned(session, PortfolioProject, user_id, row.project_id)
            if project is not None:
                exchange["project"] = {
                    "name": project.name,
                    "summary": project.summary[:2000],
                    "tech": project.tech[:20],
                }
        return exchange

    def _ai_left(self, session: Session, user_id: UUID) -> int:
        """Readings left today: the smaller of this learner's share and the whole site's."""
        today = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
        mine, everyone = session.execute(
            select(
                func.coalesce(
                    func.sum(InterviewSession.ai_calls).filter(InterviewSession.user_id == user_id),
                    0,
                ),
                func.coalesce(func.sum(InterviewSession.ai_calls), 0),
            ).where(InterviewSession.created_at >= today)
        ).one()
        return max(
            0,
            min(settings.ai_daily_per_learner - int(mine), settings.ai_daily_total - int(everyone)),
        )

    def _complete(self, session: Session, row: InterviewSession) -> None:
        row.status, row.completed_at = "completed", datetime.now(UTC)
        row.score = interview_score(row.turns)
        saved = {item.question_slug: item for item in self._repo.list_answers(session, row.user_id)}
        for slug in dict.fromkeys(turn["slug"] for turn in row.turns):
            turns = [turn for turn in row.turns if turn["slug"] == slug]
            answer = saved.get(slug)
            if answer is None:
                answer = InterviewAnswer(user_id=row.user_id, question_slug=slug, practice_count=0)
                session.add(answer)
            answer.practice_count = (answer.practice_count or 0) + 1
            score = interview_score(turns)
            if score is not None:
                answer.coach_score = score
            if not answer.answer_text:
                answer.answer_text = turns[0]["answer"]

    def _to_response(self, row: InterviewSession) -> CoachSession:
        asked = {turn["slug"] for turn in row.turns}
        return CoachSession(
            id=row.id,
            topic=row.topic,
            status=row.status,
            use_ai=row.use_ai,
            turns=[
                {**turn, "looking_for": INTERVIEW_BY_SLUG[turn["slug"]]["looking_for"]}
                if turn.get("feedback") and turn["slug"] in INTERVIEW_BY_SLUG
                else turn
                for turn in row.turns
            ],
            question=len(asked),
            questions=len(row.plan),
            score=float(row.score) if row.score is not None else None,
            completed_at=row.completed_at,
        )
