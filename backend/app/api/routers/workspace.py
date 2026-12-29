from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import CurrentUser
from app.core.services import assessment_session_service, workspace_service
from app.models.workspace import JobApplication, PortfolioProject
from app.schemas.workspace import (
    AnswerRequest,
    ApplicationFields,
    ApplicationResponse,
    AssessmentResponse,
    ConnectAccountRequest,
    ConnectedAccountResponse,
    CurrentAssessmentResponse,
    InterviewAnswerRequest,
    InterviewQuestionResponse,
    InterviewResponse,
    NotificationFields,
    ProfileFields,
    ProfileResponse,
    ProjectFields,
    ProjectListResponse,
    ProjectResponse,
    Provider,
    StartAssessmentRequest,
)

router = APIRouter(prefix="/me", tags=["workspace"])
Db = Annotated[Session, Depends(get_db)]


@router.get("/profile", response_model=ProfileResponse)
def get_profile(db: Db, user: CurrentUser):
    return workspace_service.get_profile(db, user.id)


@router.put("/profile", response_model=ProfileResponse)
def save_profile(payload: ProfileFields, db: Db, user: CurrentUser):
    return workspace_service.save_profile(db, user.id, payload)


@router.put("/notifications", response_model=ProfileResponse)
def save_notifications(payload: NotificationFields, db: Db, user: CurrentUser):
    return workspace_service.save_notifications(db, user.id, payload)


@router.get("/accounts", response_model=list[ConnectedAccountResponse])
def list_accounts(db: Db, user: CurrentUser):
    return workspace_service.list_accounts(db, user.id)


@router.put("/accounts/{provider}", response_model=ConnectedAccountResponse)
def connect_account(provider: Provider, payload: ConnectAccountRequest, db: Db, user: CurrentUser):
    return workspace_service.connect_account(db, user.id, provider, payload)


@router.post("/accounts/{provider}/refresh", response_model=ConnectedAccountResponse)
def refresh_account(provider: Provider, db: Db, user: CurrentUser):
    return workspace_service.refresh_account(db, user.id, provider)


@router.delete("/accounts/{provider}", status_code=status.HTTP_204_NO_CONTENT)
def disconnect_account(provider: Provider, db: Db, user: CurrentUser) -> None:
    workspace_service.disconnect_account(db, user.id, provider)


@router.get("/projects", response_model=ProjectListResponse)
def list_projects(db: Db, user: CurrentUser):
    return workspace_service.list_projects(db, user.id)


@router.post("/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(payload: ProjectFields, db: Db, user: CurrentUser):
    return workspace_service.save_project(db, user.id, payload)


@router.put("/projects/{project_id}", response_model=ProjectResponse)
def update_project(project_id: UUID, payload: ProjectFields, db: Db, user: CurrentUser):
    return workspace_service.save_project(db, user.id, payload, project_id)


@router.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: UUID, db: Db, user: CurrentUser) -> None:
    workspace_service.delete(db, PortfolioProject, user.id, project_id)


@router.get("/interview", response_model=InterviewResponse)
def get_interview(db: Db, user: CurrentUser):
    return workspace_service.get_interview(db, user.id)


@router.put("/interview/{slug}", response_model=InterviewQuestionResponse)
def save_answer(slug: str, payload: InterviewAnswerRequest, db: Db, user: CurrentUser):
    return workspace_service.save_answer(db, user.id, slug, payload)


@router.get("/applications", response_model=list[ApplicationResponse])
def list_applications(db: Db, user: CurrentUser):
    return workspace_service.list_applications(db, user.id)


@router.post(
    "/applications", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED
)
def create_application(payload: ApplicationFields, db: Db, user: CurrentUser):
    return workspace_service.save_application(db, user.id, payload)


@router.put("/applications/{application_id}", response_model=ApplicationResponse)
def update_application(application_id: UUID, payload: ApplicationFields, db: Db, user: CurrentUser):
    return workspace_service.save_application(db, user.id, payload, application_id)


@router.delete("/applications/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(application_id: UUID, db: Db, user: CurrentUser) -> None:
    workspace_service.delete(db, JobApplication, user.id, application_id)


@router.get("/assessment", response_model=CurrentAssessmentResponse)
def get_assessment(db: Db, user: CurrentUser):
    return assessment_session_service.current(db, user.id)


@router.post("/assessment", response_model=AssessmentResponse)
def start_assessment(payload: StartAssessmentRequest, db: Db, user: CurrentUser):
    return assessment_session_service.start(db, user.id, payload)


@router.put("/assessment/answer", status_code=status.HTTP_204_NO_CONTENT)
def answer_question(payload: AnswerRequest, db: Db, user: CurrentUser) -> None:
    assessment_session_service.answer(db, user.id, payload)


@router.post("/assessment/finish", response_model=AssessmentResponse)
def finish_assessment(db: Db, user: CurrentUser):
    return assessment_session_service.finish(db, user)


@router.delete("/assessment", status_code=status.HTTP_204_NO_CONTENT)
def discard_assessment(db: Db, user: CurrentUser) -> None:
    assessment_session_service.discard(db, user.id)
