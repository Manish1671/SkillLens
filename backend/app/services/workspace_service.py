from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.core.catalog_errors import NotFoundError
from app.domain.workspace import (
    PROJECT_CHECKS,
    RESUME_CHECKS,
    known_checks,
    project_score,
)
from app.models.workspace import (
    ConnectedAccount,
    InterviewAnswer,
    JobApplication,
    LearnerProfile,
    PortfolioProject,
)
from app.repositories.planner_repository import PlannerRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.schemas.workspace import (
    ApplicationFields,
    ApplicationResponse,
    CheckOption,
    ConnectAccountRequest,
    ConnectedAccountResponse,
    InterviewAnswerRequest,
    InterviewQuestionResponse,
    InterviewResponse,
    NotificationFields,
    ProfileFields,
    ProfileResponse,
    ProjectFields,
    ProjectListResponse,
    ProjectResponse,
    RoundFields,
)
from app.seed.interview_bank import (
    INTERVIEW_BY_SLUG,
    INTERVIEW_CATEGORIES,
    INTERVIEW_QUESTIONS,
)
from app.services.profile_sync import PROFILE_URLS, ProfileSyncError, clean_handle, fetch_stats
from sqlalchemy.orm import Session

RESYNC_AFTER = timedelta(minutes=10)


def _options(catalog: tuple[tuple[str, str], ...]) -> list[CheckOption]:
    return [CheckOption(key=key, label=label) for key, label in catalog]


class WorkspaceService:
    def __init__(
        self,
        repository: WorkspaceRepository,
        planner: PlannerRepository,
    ) -> None:
        self._repo = repository
        self._planner = planner

    # Profile

    def get_profile(self, session: Session, user_id: UUID) -> ProfileResponse:
        row = self._repo.get_profile(session, user_id)
        response = ProfileResponse.model_validate(row) if row else ProfileResponse()
        response.resume_check_options = _options(RESUME_CHECKS)
        return response

    def save_notifications(
        self, session: Session, user_id: UUID, payload: NotificationFields
    ) -> ProfileResponse:
        row = self._repo.get_profile(session, user_id)
        if row is None:
            row = LearnerProfile(user_id=user_id)
            session.add(row)
        row.weekly_email, row.reminder_email = payload.weekly_email, payload.reminder_email
        session.commit()
        return self.get_profile(session, user_id)

    def save_profile(
        self, session: Session, user_id: UUID, payload: ProfileFields
    ) -> ProfileResponse:
        row = self._repo.get_profile(session, user_id)
        if row is None:
            row = LearnerProfile(user_id=user_id)
            session.add(row)
        for name, value in payload.model_dump().items():
            setattr(row, name, value)
        row.resume_checks = known_checks(payload.resume_checks, RESUME_CHECKS)
        session.commit()
        return self.get_profile(session, user_id)

    # Connected accounts

    def list_accounts(self, session: Session, user_id: UUID) -> list[ConnectedAccountResponse]:
        return [self._account(row) for row in self._repo.list_accounts(session, user_id)]

    def connect_account(
        self, session: Session, user_id: UUID, provider: str, payload: ConnectAccountRequest
    ) -> ConnectedAccountResponse:
        handle = clean_handle(payload.handle)
        typed = payload.model_dump(include={"rating", "solved"}, exclude_none=True)
        try:
            stats = fetch_stats(provider, handle)
            handle = stats.pop("handle")
        except ProfileSyncError as error:
            # A site can be down or change its page. Numbers the learner typed still count.
            if not typed or error.status_code == 404:
                raise
            stats = {**typed, "manual": True}
        row = self._repo.get_account(session, user_id, provider)
        if row is None:
            row = ConnectedAccount(user_id=user_id, provider=provider)
            session.add(row)
        row.handle, row.stats, row.synced_at = handle, stats, datetime.now(UTC)
        self._planner.import_solved(session, user_id, stats.get("recent") or [])
        session.commit()
        return self._account(row)

    def refresh_account(
        self, session: Session, user_id: UUID, provider: str
    ) -> ConnectedAccountResponse:
        row = self._repo.get_account(session, user_id, provider)
        if row is None:
            raise NotFoundError("That profile is not connected.", "account_not_connected")
        fresh = row.synced_at and datetime.now(UTC) - row.synced_at < RESYNC_AFTER
        if not fresh:
            stats = fetch_stats(provider, row.handle)
            row.handle = stats.pop("handle")
            row.stats, row.synced_at = stats, datetime.now(UTC)
            self._planner.import_solved(session, user_id, stats.get("recent") or [])
            session.commit()
        return self._account(row)

    def disconnect_account(self, session: Session, user_id: UUID, provider: str) -> None:
        row = self._repo.get_account(session, user_id, provider)
        if row is not None:
            session.delete(row)
            session.commit()

    # Projects

    def list_projects(self, session: Session, user_id: UUID) -> ProjectListResponse:
        return ProjectListResponse(
            items=[self._project(row) for row in self._repo.list_projects(session, user_id)],
            check_options=_options(PROJECT_CHECKS),
        )

    def save_project(
        self,
        session: Session,
        user_id: UUID,
        payload: ProjectFields,
        project_id: UUID | None = None,
    ) -> ProjectResponse:
        row = self._save(session, PortfolioProject, user_id, payload, project_id)
        row.checks = known_checks(payload.checks, PROJECT_CHECKS)
        session.commit()
        return self._project(row)

    # Applications

    def list_applications(self, session: Session, user_id: UUID) -> list[ApplicationResponse]:
        return [
            ApplicationResponse.model_validate(row)
            for row in self._repo.list_applications(session, user_id)
        ]

    def save_application(
        self,
        session: Session,
        user_id: UUID,
        payload: ApplicationFields,
        application_id: UUID | None = None,
    ) -> ApplicationResponse:
        row = self._save(session, JobApplication, user_id, payload, application_id, skip={"rounds"})
        row.rounds = self._rounds(session, user_id, row.rounds or [], payload.rounds)
        session.commit()
        return ApplicationResponse.model_validate(row)

    def _rounds(
        self, session: Session, user_id: UUID, before: list[dict], rounds: list[RoundFields]
    ) -> list[dict]:
        """The score is ours to fill in: it stays as it was on the day the round was added."""
        known = {item["id"]: item.get("score") for item in before}
        latest = None
        if any(item.id not in known for item in rounds):
            snapshot = self._repo.latest_snapshot(session, user_id)
            latest = float(snapshot.score) if snapshot else None
        return [
            {**item.model_dump(mode="json"), "score": known.get(item.id, latest)}
            for item in {item.id: item for item in rounds}.values()
        ]

    def _save(
        self, session: Session, model, user_id: UUID, payload, row_id: UUID | None, skip=frozenset()
    ):
        if row_id is None:
            row = model(user_id=user_id)
            session.add(row)
        else:
            row = self._require(session, model, user_id, row_id)
        for name, value in payload.model_dump(exclude=skip).items():
            setattr(row, name, value)
        return row

    def delete(self, session: Session, model, user_id: UUID, row_id: UUID) -> None:
        session.delete(self._require(session, model, user_id, row_id))
        session.commit()

    def _require(self, session: Session, model, user_id: UUID, row_id: UUID):
        row = self._repo.find_owned(session, model, user_id, row_id)
        if row is None:
            raise NotFoundError("That item no longer exists.", "not_found")
        return row

    # Interview practice

    def get_interview(self, session: Session, user_id: UUID) -> InterviewResponse:
        answers = {row.question_slug: row for row in self._repo.list_answers(session, user_id)}
        return InterviewResponse(
            categories=INTERVIEW_CATEGORIES,
            questions=[
                self._question(item, answers.get(item["slug"])) for item in INTERVIEW_QUESTIONS
            ],
        )

    def save_answer(
        self, session: Session, user_id: UUID, slug: str, payload: InterviewAnswerRequest
    ) -> InterviewQuestionResponse:
        if slug not in INTERVIEW_BY_SLUG:
            raise NotFoundError("That question does not exist.", "question_not_found")
        rows = self._repo.list_answers(session, user_id)
        row = next((item for item in rows if item.question_slug == slug), None)
        if row is None:
            row = InterviewAnswer(user_id=user_id, question_slug=slug, practice_count=0)
            session.add(row)
        row.answer_text = payload.answer_text.strip()
        if payload.rating is not None:
            row.rating = payload.rating
            row.practice_count += 1
        session.commit()
        return self._question(INTERVIEW_BY_SLUG[slug], row)

    # Mapping

    def _account(self, row: ConnectedAccount) -> ConnectedAccountResponse:
        return ConnectedAccountResponse(
            provider=row.provider,
            handle=row.handle,
            url=PROFILE_URLS[row.provider].format(row.handle),
            stats=row.stats,
            is_live=not row.stats.get("manual", False),
            synced_at=row.synced_at,
        )

    def _project(self, row: PortfolioProject) -> ProjectResponse:
        fields = ProjectFields.model_validate(row)
        return ProjectResponse(id=row.id, score=project_score(row.checks), **fields.model_dump())

    def _question(self, item: dict, row: InterviewAnswer | None) -> InterviewQuestionResponse:
        saved = (
            {
                "answer_text": row.answer_text,
                "rating": row.rating,
                "practice_count": row.practice_count,
                "coach_score": row.coach_score,
            }
            if row
            else {}
        )
        return InterviewQuestionResponse(**item, **saved)
