from datetime import datetime
from typing import Literal
from uuid import UUID

from app.schemas.workspace import FromRow
from pydantic import BaseModel, Field, field_validator

Topic = Literal["mixed", "hr", "project", "technical", "design"]


class StartCoachRequest(BaseModel):
    topic: Topic = "mixed"
    project_id: UUID | None = None
    # The learner agreed to send answers to the AI service for this interview.
    use_ai: bool = False


class CoachAnswerRequest(BaseModel):
    turn: int = Field(ge=0, le=40)
    answer: str = Field(min_length=1, max_length=6000)
    seconds: int = Field(default=0, ge=0, le=1800)
    spoken: bool = False

    @field_validator("answer")
    @classmethod
    def _has_words(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Say or type an answer first")
        return value


class CoachFeedback(BaseModel):
    source: Literal["ai", "rules"]
    strengths: list[str]
    improve: list[str]
    better: str = ""
    ratings: dict[str, int] | None = None
    score: float | None = None
    notice: str | None = None


class CoachTurn(BaseModel):
    kind: Literal["main", "follow_up"]
    category: str
    question: str
    looking_for: str = ""
    answer: str = ""
    seconds: int = 0
    feedback: CoachFeedback | None = None


class CoachSession(BaseModel):
    id: UUID
    topic: Topic
    status: str
    use_ai: bool
    turns: list[CoachTurn]
    question: int
    questions: int
    score: float | None
    completed_at: datetime | None


class CoachHistoryItem(FromRow):
    id: UUID
    topic: Topic
    score: float | None
    completed_at: datetime


class CoachResponse(BaseModel):
    ai_available: bool
    ai_left: int
    active: CoachSession | None
    latest: CoachSession | None
    history: list[CoachHistoryItem]
