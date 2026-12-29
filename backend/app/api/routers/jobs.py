"""Called by a scheduler, not by people."""

import hmac
from typing import Annotated

from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import AppError
from app.core.services import report_service

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("/digest")
def send_digest(
    db: Annotated[Session, Depends(get_db)],
    x_jobs_secret: Annotated[str, Header()] = "",
) -> dict[str, int]:
    expected = settings.jobs_secret
    if len(expected) < 16 or not hmac.compare_digest(expected.encode(), x_jobs_secret.encode()):
        raise AppError("Not found", "not_found", 404)
    return report_service.send_due(db)
