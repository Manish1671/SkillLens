from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import CurrentUser
from app.core.services import interview_service
from app.schemas.interview import (
    CoachAnswerRequest,
    CoachResponse,
    CoachSession,
    StartCoachRequest,
)

router = APIRouter(prefix="/me/coach", tags=["interview"])
Db = Annotated[Session, Depends(get_db)]


@router.get("", response_model=CoachResponse)
def get_coach(db: Db, user: CurrentUser):
    return interview_service.overview(db, user.id)


@router.post("", response_model=CoachSession)
def start_interview(payload: StartCoachRequest, db: Db, user: CurrentUser):
    return interview_service.start(db, user.id, payload)


@router.post("/answer", response_model=CoachSession)
def answer(payload: CoachAnswerRequest, db: Db, user: CurrentUser):
    return interview_service.answer(db, user.id, payload)


@router.post("/finish", response_model=CoachSession)
def finish(db: Db, user: CurrentUser):
    return interview_service.finish(db, user.id)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def discard(db: Db, user: CurrentUser) -> None:
    interview_service.discard(db, user.id)
