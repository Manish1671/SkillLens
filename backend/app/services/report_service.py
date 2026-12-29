"""The weekly report, shown in the app and sent by email, and the reminder after a quiet spell."""

import logging
from datetime import UTC, date, datetime, timedelta
from uuid import UUID

from app.core.config import settings
from app.models.planner import PlanTask
from app.models.user import User
from app.models.workspace import InterviewSession, LearnerProfile
from app.repositories.planner_repository import PlannerRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.schemas.insights import ReportTest, WeeklyReport
from app.services.assessment_session_service import AssessmentSessionService
from app.services.email_service import Message, send_email, unsubscribe_link
from app.services.insight_service import InsightService
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

WEEK = timedelta(days=7)
QUIET_DAYS = 3
REMIND_EVERY = timedelta(days=4)
# One call sends this many, so it ends well before a request times out. Call again for more.
BATCH = 40
VERDICT_WORDS = {"likely": "likely clear", "close": "close", "not_yet": "not there yet"}


class ReportService:
    def __init__(
        self,
        workspace: WorkspaceRepository,
        planner: PlannerRepository,
        insights: InsightService,
        tests: AssessmentSessionService,
    ) -> None:
        self._repo = workspace
        self._planner = planner
        self._insights = insights
        self._tests = tests

    def weekly(self, session: Session, user_id: UUID) -> WeeklyReport:
        today = datetime.now(UTC).date()
        start = today - WEEK
        picture = self._insights.picture(session, user_id)
        before = [
            row for row in self._repo.list_snapshots(session, user_id, start) if row.day < today
        ]
        days = {day: 0 for activity in picture.activity.values() for day in activity if day > start}
        for activity in picture.activity.values():
            for day, count in activity.items():
                if day in days:
                    days[day] += count
        planned, done = session.execute(
            select(func.count(), func.count(PlanTask.done_at)).where(
                PlanTask.user_id == user_id, PlanTask.day > start, PlanTask.day <= today
            )
        ).one()
        since = datetime.now(UTC) - WEEK
        interviews = session.scalar(
            select(func.count())
            .select_from(InterviewSession)
            .where(
                InterviewSession.user_id == user_id,
                InterviewSession.status == "completed",
                InterviewSession.completed_at >= since,
            )
        )
        return WeeklyReport(
            start=start + timedelta(days=1),
            end=today,
            score=picture.score,
            proven=picture.proven,
            change=(
                round(picture.score - float(before[0].score), 1)
                if before and picture.score is not None
                else None
            ),
            active_days=len(days),
            solved=sum(days.values()),
            planned=planned,
            done=done,
            interviews=interviews or 0,
            tests=[
                ReportTest(
                    title=item.title,
                    percent=round(100 * item.correct / max(1, item.asked)),
                    verdict=item.verdict,
                )
                for item in self._tests.history(session, user_id)
                if item.completed_at >= since
            ][:5],
            focus=self._insights.gaps(picture)[:3],
            reviews_due=self._planner.due_count(session, user_id, today),
        )

    # Emails

    def send_due(self, session: Session) -> dict[str, int]:
        """Safe to call as often as you like: each learner is only written to when it is time."""
        today = datetime.now(UTC).date()
        sent = {"checked": 0, "weekly": 0, "reminders": 0, "failed": 0}
        if not settings.email_enabled:
            return sent
        tried: set[UUID] = set()
        while len(tried) < BATCH:
            due = self._next_due(session, today, tried)
            if due is None:
                break
            profile, user = due
            tried.add(user.id)
            sent["checked"] += 1
            weekly = profile.weekly_email and self._older(profile.last_weekly_on, today, WEEK)
            message = (
                self._weekly_message(session, user)
                if weekly
                else self._reminder_message(session, user, today)
            )
            if message is None or send_email(message):
                if weekly:
                    profile.last_weekly_on = today
                else:
                    profile.last_reminder_on = today
                if message is not None:
                    sent["weekly" if weekly else "reminders"] += 1
            else:
                sent["failed"] += 1
            session.commit()
        logger.info("digest_sent %s", sent)
        return sent

    @staticmethod
    def _older(day: date | None, today: date, gap: timedelta) -> bool:
        return day is None or day <= today - gap

    @staticmethod
    def _next_due(session: Session, today: date, tried: set[UUID]):
        """One learner at a time, locked, so two schedulers cannot write to the same person."""
        weekly = LearnerProfile.weekly_email & or_(
            LearnerProfile.last_weekly_on.is_(None), LearnerProfile.last_weekly_on <= today - WEEK
        )
        reminder = LearnerProfile.reminder_email & or_(
            LearnerProfile.last_reminder_on.is_(None),
            LearnerProfile.last_reminder_on <= today - REMIND_EVERY,
        )
        return session.execute(
            select(LearnerProfile, User)
            .join(User, User.id == LearnerProfile.user_id)
            .where(
                User.email_verified_at.is_not(None),
                or_(weekly, reminder),
                LearnerProfile.user_id.not_in(tried),
            )
            .order_by(LearnerProfile.user_id)
            .limit(1)
            .with_for_update(of=LearnerProfile, skip_locked=True)
        ).first()

    def _weekly_message(self, session: Session, user: User) -> Message:
        report = self.weekly(session, user.id)
        lines = [f"Hi {user.display_name}, here is your week."]
        if report.score is not None:
            moved = ""
            if report.change:
                moved = f", {'up' if report.change > 0 else 'down'} {abs(report.change):g}"
            lines.append(
                f"Placement score: {report.score:g} of 100{moved}. {report.proven:g} is proven."
            )
        lines.append(
            f"Active on {report.active_days} of 7 days."
            + (f" {report.done} of {report.planned} plan tasks done." if report.planned else "")
        )
        if report.tests:
            lines.append(
                "Tests:\n"
                + "\n".join(
                    f"- {item.title}: {item.percent}%"
                    + (f", {VERDICT_WORDS[item.verdict]}" if item.verdict else "")
                    for item in report.tests
                )
            )
        if report.focus:
            lines.append("Next week:\n" + "\n".join(f"- {gap.title}" for gap in report.focus))
        return Message(
            to=user.email,
            subject="Your week on SkillLens",
            lines=lines,
            button="Open your dashboard",
            link=f"{settings.site_url}/dashboard",
            footer="You turned on weekly reports.",
            unsubscribe=unsubscribe_link(user),
        )

    def _reminder_message(self, session: Session, user: User, today: date) -> Message | None:
        """Nothing is sent to someone who has practised lately."""
        activity = self._repo.activity_by_day(session, user.id, QUIET_DAYS)
        if any(day > today - timedelta(days=QUIET_DAYS) for day in activity):
            return None
        due = self._planner.due_count(session, user.id, today)
        tasks = [
            row.title
            for row in self._planner.list_tasks(session, user.id, today, today)
            if row.done_at is None
        ][:3]
        lines = [f"Hi {user.display_name}, it has been a few quiet days."]
        if tasks:
            lines.append("Today's plan:\n" + "\n".join(f"- {title}" for title in tasks))
        if due:
            lines.append(
                f"{due} {'question is' if due == 1 else 'questions are'} due for revision."
            )
        if len(lines) == 1:
            lines.append("Ten minutes is enough to get going again.")
        return Message(
            to=user.email,
            subject="A short session today?",
            lines=lines,
            button="Pick up where you left off",
            link=f"{settings.site_url}/dashboard",
            footer="You turned on reminders.",
            unsubscribe=unsubscribe_link(user),
        )
