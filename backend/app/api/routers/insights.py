"""Dashboard, gap analysis, study plan, problem sheet, revision, mocks and companies."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.catalog_errors import NotFoundError
from app.core.database import get_db
from app.core.deps import CurrentUser
from app.core.services import (
    assessment_session_service,
    contest_service,
    insight_service,
    planner_service,
    report_service,
)
from app.schemas.insights import (
    AnalysisResponse,
    CompanyListResponse,
    ContestListResponse,
    DashboardResponse,
    GradeRequest,
    LessonResponse,
    MockListResponse,
    MockSection,
    MockSummary,
    PlanResponse,
    PlanSettings,
    PlanTaskResponse,
    ReviewListResponse,
    SheetResponse,
    SheetRow,
    SheetUpdate,
    TaskDoneRequest,
    WeeklyReport,
)
from app.seed.lessons import LESSONS
from app.seed.mock_bank import MOCKS

router = APIRouter(tags=["insights"])
Db = Annotated[Session, Depends(get_db)]


@router.get("/me/dashboard", response_model=DashboardResponse)
def get_dashboard(db: Db, user: CurrentUser):
    return insight_service.dashboard(db, user.id, planner_service.get_plan(db, user.id))


@router.get("/me/analysis", response_model=AnalysisResponse)
def get_analysis(db: Db, user: CurrentUser):
    return insight_service.analysis(db, user.id)


@router.get("/me/report", response_model=WeeklyReport)
def get_report(db: Db, user: CurrentUser):
    return report_service.weekly(db, user.id)


@router.get("/me/companies", response_model=CompanyListResponse)
def list_companies(db: Db, user: CurrentUser):
    return insight_service.companies(db, user.id)


@router.get("/me/plan", response_model=PlanResponse)
def get_plan(db: Db, user: CurrentUser):
    return planner_service.get_plan(db, user.id)


@router.put("/me/plan", response_model=PlanResponse)
def save_plan(payload: PlanSettings, db: Db, user: CurrentUser):
    return planner_service.save_plan(db, user.id, payload)


@router.post("/me/plan/rebuild", response_model=PlanResponse)
def rebuild_plan(db: Db, user: CurrentUser):
    return planner_service.rebuild(db, user.id)


@router.put("/me/plan/tasks/{task_id}", response_model=PlanTaskResponse)
def set_task_done(task_id: UUID, payload: TaskDoneRequest, db: Db, user: CurrentUser):
    return planner_service.set_done(db, user.id, task_id, payload.done)


@router.get("/me/sheet", response_model=SheetResponse)
def get_sheet(db: Db, user: CurrentUser):
    return planner_service.get_sheet(db, user.id)


@router.put("/me/sheet/{slug}", response_model=SheetRow)
def save_sheet_row(slug: str, payload: SheetUpdate, db: Db, user: CurrentUser):
    return planner_service.save_sheet(db, user.id, slug, payload)


@router.get("/me/reviews", response_model=ReviewListResponse)
def list_reviews(db: Db, user: CurrentUser):
    return planner_service.get_reviews(db, user.id)


@router.post("/me/reviews/{item_id}", response_model=ReviewListResponse)
def grade_review(item_id: UUID, payload: GradeRequest, db: Db, user: CurrentUser):
    return planner_service.grade_review(db, user.id, item_id, payload.grade)


@router.delete("/me/reviews/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def drop_review(item_id: UUID, db: Db, user: CurrentUser) -> None:
    planner_service.drop_review(db, user.id, item_id)


@router.get("/me/mocks", response_model=MockListResponse)
def list_mocks(db: Db, user: CurrentUser):
    return MockListResponse(
        mocks=[
            MockSummary(
                sections=[MockSection.model_validate(part) for part in item["sections"]],
                **{name: item[name] for name in ("key", "name", "minutes", "summary", "company")},
            )
            for item in MOCKS
        ],
        history=assessment_session_service.history(db, user.id),
    )


@router.get("/lessons/{skill_slug}", response_model=LessonResponse)
def get_lesson(skill_slug: str):
    lesson = LESSONS.get(skill_slug)
    if lesson is None:
        raise NotFoundError("There is no lesson for that skill.", "lesson_not_found")
    return LessonResponse(skill_slug=skill_slug, **lesson)


@router.get("/contests", response_model=ContestListResponse)
def list_contests():
    return contest_service.upcoming()
