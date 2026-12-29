from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import CurrentUser
from app.core.services import cohort_service
from app.schemas.cohort import (
    CodeRequest,
    CohortFields,
    CohortList,
    CohortPreview,
    CohortReport,
    JoinRequest,
    OwnedCohort,
)

router = APIRouter(prefix="/me/cohorts", tags=["cohorts"])
Db = Annotated[Session, Depends(get_db)]


@router.get("", response_model=CohortList)
def list_cohorts(db: Db, user: CurrentUser):
    return cohort_service.listing(db, user.id)


@router.post("", response_model=OwnedCohort, status_code=status.HTTP_201_CREATED)
def create_cohort(payload: CohortFields, db: Db, user: CurrentUser):
    return cohort_service.create(db, user.id, payload)


@router.post("/preview", response_model=CohortPreview)
def preview_cohort(payload: CodeRequest, db: Db, user: CurrentUser):
    return cohort_service.preview(db, user.id, payload.code)


@router.post("/join", response_model=CohortList)
def join_cohort(payload: JoinRequest, db: Db, user: CurrentUser):
    return cohort_service.join(db, user.id, payload)


@router.get("/{cohort_id}", response_model=CohortReport)
def get_cohort(cohort_id: UUID, db: Db, user: CurrentUser):
    return cohort_service.report(db, user.id, cohort_id)


@router.delete("/{cohort_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cohort(cohort_id: UUID, db: Db, user: CurrentUser) -> None:
    cohort_service.delete(db, user.id, cohort_id)


@router.delete("/{cohort_id}/membership", status_code=status.HTTP_204_NO_CONTENT)
def leave_cohort(cohort_id: UUID, db: Db, user: CurrentUser) -> None:
    cohort_service.leave(db, user.id, cohort_id)


@router.delete("/{cohort_id}/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_member(cohort_id: UUID, member_id: UUID, db: Db, user: CurrentUser) -> None:
    cohort_service.remove(db, user.id, cohort_id, member_id)
