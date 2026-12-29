from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from app.schemas.workspace import (
    ApplicationResponse,
    ConnectedAccountResponse,
    DashboardAction,
    DashboardPoint,
    FromRow,
    Verdict,
)
from pydantic import BaseModel, Field, model_validator

StationState = Literal["done", "started", "open"]


class Station(BaseModel):
    """One stop on an area's line: a skill, a checklist item or an interview topic."""

    key: str
    name: str
    state: StationState
    score: float | None = None
    estimated: bool = False
    href: str
    solved: int | None = None
    guide: int | None = None
    results: int = 0


class AreaLine(BaseModel):
    key: str
    name: str
    score: float | None
    target: float | None
    weight: float
    points: float
    points_open: float
    is_critical: bool
    self_reported: bool
    # The part of `points` that comes from work done here, not from ticking or estimating.
    proven: float
    estimated_count: int
    done: int
    total: int
    stations: list[Station]


class Gap(BaseModel):
    key: str
    area: str
    title: str
    why: str
    fix: str
    href: str
    severity: Literal["high", "medium", "low"]
    points: float
    current: float | None = None
    target: float | None = None
    unit: str = "%"


class Strength(BaseModel):
    title: str
    detail: str


class PracticeTotals(BaseModel):
    solved: int
    solved_here: int
    easy: int
    medium: int
    hard: int
    guide: int
    active_days_30: int
    streak: int
    longest_streak: int


class RatingLine(BaseModel):
    provider: str
    rating: int
    best: int | None
    guide: int | None
    points: list[tuple[date, int]]


class Contest(BaseModel):
    site: str
    name: str
    url: str
    starts_at: datetime
    minutes: int


class ContestListResponse(BaseModel):
    items: list[Contest]
    unavailable: list[str]


class TargetRef(BaseModel):
    slug: str
    name: str


class PlanTaskResponse(FromRow):
    id: UUID
    day: date
    kind: str
    area: str
    title: str
    detail: str
    minutes: int
    href: str
    done_at: datetime | None
    auto_done: bool


class DashboardResponse(BaseModel):
    target: TargetRef | None
    score: float | None
    proven: float
    potential: float
    state: str
    lines: list[AreaLine]
    gaps: list[Gap]
    actions: list[DashboardAction]
    history: list[DashboardPoint]
    activity: dict[str, dict[date, int]]
    totals: PracticeTotals
    ratings: list[RatingLine]
    week_count: int
    weekly_goal: int
    accounts: list[ConnectedAccountResponse]
    upcoming: list[ApplicationResponse]
    application_counts: dict[str, int]
    active_assessment: bool
    has_plan: bool
    days_left: int | None
    today: list[PlanTaskResponse]
    reviews_due: int


class AnalysisResponse(BaseModel):
    target: TargetRef | None
    score: float | None
    proven: float
    potential: float
    lines: list[AreaLine]
    gaps: list[Gap]
    strengths: list[Strength]
    totals: PracticeTotals
    ratings: list[RatingLine]
    connected: bool


class ReportTest(BaseModel):
    title: str
    percent: int
    verdict: Verdict | None


class WeeklyReport(BaseModel):
    start: date
    end: date
    score: float | None
    proven: float
    # Against the first score recorded this week.
    change: float | None
    active_days: int
    solved: int
    planned: int
    done: int
    interviews: int
    tests: list[ReportTest]
    focus: list[Gap]
    reviews_due: int


class CompanyRound(BaseModel):
    name: str
    detail: str


class CompanySkill(BaseModel):
    key: str
    area: str
    name: str
    weight: int
    score: float | None
    estimated: bool = False
    href: str


class CompanyFit(BaseModel):
    slug: str
    name: str
    kind: str
    summary: str
    fit: int
    measured: int
    total: int
    rounds: list[CompanyRound]
    skills: list[CompanySkill]
    tips: list[str]
    tracked: bool


class CompanyListResponse(BaseModel):
    note: str
    items: list[CompanyFit]


class PlanSettings(BaseModel):
    target_date: date
    minutes_per_day: int = Field(ge=20, le=480)
    study_days: Annotated[list[Annotated[int, Field(ge=0, le=6)]], Field(min_length=1)]

    @model_validator(mode="after")
    def _unique_days(self) -> "PlanSettings":
        self.study_days = sorted(set(self.study_days))
        return self


class PhaseResponse(FromRow):
    key: str
    name: str
    goal: str
    start: date
    end: date


class PlanLoad(BaseModel):
    """Study hours the gaps need against the hours the plan has."""

    needed_hours: int
    available_hours: int


class PlanResponse(BaseModel):
    settings: PlanSettings | None
    days_left: int | None
    phases: list[PhaseResponse]
    tasks: list[PlanTaskResponse]
    load: PlanLoad | None
    done_last_week: int
    planned_last_week: int


class TaskDoneRequest(BaseModel):
    done: bool


SheetStatus = Literal["todo", "solved", "revise"]


class SheetRow(BaseModel):
    slug: str
    title: str
    difficulty: str
    skill_slug: str
    skill_name: str
    practice_slug: str
    url: str
    status: SheetStatus
    note: str


class SheetUpdate(BaseModel):
    status: SheetStatus
    note: str = Field(default="", max_length=4000)


class SheetResponse(BaseModel):
    items: list[SheetRow]


class ReviewRow(BaseModel):
    id: UUID
    kind: str
    title: str
    skill_name: str
    difficulty: str
    href: str
    due_on: date
    interval_days: int
    lapses: int


class ReviewListResponse(BaseModel):
    due: list[ReviewRow]
    later: list[ReviewRow]


class GradeRequest(BaseModel):
    grade: Literal["again", "hard", "good", "easy"]


class MockSection(BaseModel):
    kind: Literal["quiz", "coding"]
    dimension: str
    count: int
    cutoff: float


class MockSummary(BaseModel):
    key: str
    name: str
    minutes: int
    summary: str
    sections: list[MockSection]
    company: str | None


class SessionSummary(BaseModel):
    id: UUID
    kind: str
    title: str
    completed_at: datetime
    correct: float
    asked: int
    answered: int
    seconds: int
    verdict: Verdict | None
    areas: dict[str, tuple[int, int]]


class MockListResponse(BaseModel):
    mocks: list[MockSummary]
    history: list[SessionSummary]


class LessonLink(BaseModel):
    label: str
    url: str


class LessonPart(BaseModel):
    title: str
    text: str
    code: str | None


class LessonExample(BaseModel):
    ask: str
    steps: list[str]
    answer: str


class LessonCheck(BaseModel):
    question: str
    answer: str


class LessonResponse(BaseModel):
    skill_slug: str
    idea: str
    when: list[str]
    code: str
    language: str
    cost: str
    pitfalls: list[str]
    asked: list[str]
    parts: list[LessonPart]
    example: LessonExample
    check: list[LessonCheck]
    minutes: int
    link: LessonLink | None
