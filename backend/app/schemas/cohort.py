from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class CohortFields(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    college: str = Field(default="", max_length=160)

    @field_validator("name")
    @classmethod
    def _named(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Give the batch a name")
        return value.strip()


class CodeRequest(BaseModel):
    code: str = Field(min_length=4, max_length=20)


class JoinRequest(CodeRequest):
    roll_number: str = Field(default="", max_length=40)


class CohortPreview(BaseModel):
    """Shown before joining, so a student knows who will see their progress."""

    name: str
    college: str
    owner_name: str


class OwnedCohort(BaseModel):
    id: UUID
    name: str
    college: str
    join_code: str
    members: int


class JoinedCohort(CohortPreview):
    id: UUID
    roll_number: str
    joined_at: datetime


class CohortList(BaseModel):
    owned: list[OwnedCohort]
    joined: list[JoinedCohort]


class MemberRow(BaseModel):
    """Everything a batch owner can see about a student. Nothing else is ever sent."""

    id: UUID
    name: str
    roll_number: str
    score: float | None
    proven: float | None
    areas: dict[str, float | None]
    as_of: date | None
    last_practice: date | None
    tests: int


class CohortReport(OwnedCohort):
    rows: list[MemberRow]
