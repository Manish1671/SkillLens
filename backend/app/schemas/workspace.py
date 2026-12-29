from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

Provider = Literal["github", "leetcode", "codeforces", "codechef", "hackerrank", "geeksforgeeks"]
ApplicationStatus = Literal["wishlist", "applied", "test", "interview", "offer", "rejected"]
Focus = Literal["dsa", "core_cs", "aptitude"]


def _web_url(value: str) -> str:
    """These become links on a page, so only plain web addresses are allowed."""
    value = value.strip()
    if value and not value.lower().startswith(("https://", "http://")):
        raise ValueError("Links must start with https://")
    return value


def _required(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("This cannot be empty")
    return value


def Url(length: int = 300):  # noqa: N802
    return Annotated[str, Field(max_length=length), AfterValidator(_web_url)]


Name = Annotated[str, Field(max_length=120), AfterValidator(_required)]
Tag = Annotated[str, Field(min_length=1, max_length=40)]
Key = Annotated[str, Field(max_length=40)]


class FromRow(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class CheckOption(BaseModel):
    key: str
    label: str


class ProfileFields(FromRow):
    headline: str = Field(default="", max_length=160)
    college: str = Field(default="", max_length=160)
    degree: str = Field(default="", max_length=120)
    graduation_year: int | None = Field(default=None, ge=1990, le=2100)
    linkedin_url: Url() = ""
    resume_url: Url(500) = ""
    resume_checks: list[Key] = Field(default_factory=list, max_length=20)
    weekly_goal: int = Field(default=5, ge=1, le=100)


class NotificationFields(FromRow):
    weekly_email: bool = False
    reminder_email: bool = False


class ProfileResponse(ProfileFields, NotificationFields):
    resume_check_options: list[CheckOption] = Field(default_factory=list)


class ConnectAccountRequest(BaseModel):
    handle: str = Field(min_length=1, max_length=200)
    # For sites with no public API the learner enters these.
    rating: int | None = Field(default=None, ge=0, le=5000)
    solved: int | None = Field(default=None, ge=0, le=20000)


class ConnectedAccountResponse(FromRow):
    provider: Provider
    handle: str
    url: str
    stats: dict
    is_live: bool
    synced_at: datetime | None


class ProjectFields(FromRow):
    name: Name
    summary: str = Field(default="", max_length=2000)
    tech: list[Tag] = Field(default_factory=list, max_length=20)
    repo_url: Url() = ""
    live_url: Url() = ""
    checks: list[Key] = Field(default_factory=list, max_length=20)


class ProjectResponse(ProjectFields):
    id: UUID
    score: float


class ProjectListResponse(BaseModel):
    items: list[ProjectResponse]
    check_options: list[CheckOption]


class InterviewAnswerRequest(BaseModel):
    answer_text: str = Field(default="", max_length=8000)
    rating: int | None = Field(default=None, ge=1, le=5)


class InterviewQuestionResponse(BaseModel):
    slug: str
    category: str
    question: str
    looking_for: str
    tips: list[str]
    answer_text: str = ""
    rating: int | None = None
    practice_count: int = 0
    coach_score: float | None = None


class InterviewResponse(BaseModel):
    categories: list[dict[str, str]]
    questions: list[InterviewQuestionResponse]


RoundResult = Literal["waiting", "cleared", "rejected"]


class RoundFields(BaseModel):
    """One real round. Outcomes are what lets the score be checked against reality."""

    id: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=60)
    result: RoundResult = "waiting"
    day: date | None = None


class RoundResponse(RoundFields):
    # The learner's rating when the round was first recorded.
    score: float | None = None


class ApplicationFields(FromRow):
    company: Name
    role: Name
    status: ApplicationStatus = "wishlist"
    next_step: str = Field(default="", max_length=160)
    next_date: date | None = None
    link: Url(500) = ""
    package: str = Field(default="", max_length=60)
    notes: str = Field(default="", max_length=4000)
    rounds: list[RoundFields] = Field(default_factory=list, max_length=12)


class ApplicationResponse(ApplicationFields):
    rounds: list[RoundResponse] = Field(default_factory=list)
    id: UUID
    updated_at: datetime


class DashboardAction(BaseModel):
    kind: str
    title: str
    why: str
    minutes: int
    dimension: str
    problem_slug: str | None = None


class DashboardPoint(BaseModel):
    day: date
    score: float
    proven: float | None = None


class StartAssessmentRequest(BaseModel):
    focus: Focus | None = None
    skill: str | None = Field(default=None, max_length=80)
    mock: str | None = Field(default=None, max_length=40)


class AnswerRequest(BaseModel):
    """`option` for a question, or `code` with the tests it passed for a coding problem."""

    slug: str = Field(max_length=120)
    option: str | None = Field(default=None, max_length=8)
    code: str | None = Field(default=None, max_length=20000)
    language: Literal["python", "java", "cpp", "javascript", "sql"] | None = None
    passed: int = Field(default=0, ge=0, le=100)
    seconds: int = Field(default=0, ge=0, le=7200)

    @model_validator(mode="after")
    def _one_kind(self) -> "AnswerRequest":
        if (self.option is None) == (self.code is None):
            raise ValueError("Send either an option or code")
        if self.code is not None and self.language is None:
            raise ValueError("Say which language the code is in")
        return self


class AssessmentQuestion(BaseModel):
    slug: str
    kind: Literal["quiz", "coding"] = "quiz"
    title: str = ""
    difficulty: str = ""
    prompt_md: str
    options: list[dict[str, str]]
    code_spec: dict | None = None
    # Coding problems: the best run so far, and how many tests there are.
    code: str | None = None
    language: str | None = None
    passed: int = 0
    total: int = 0
    dimension: str
    skill_slug: str
    skill_name: str
    selected: str | None = None
    seconds: int = 0
    # Present only after the assessment is finished.
    correct: str | None = None
    explanation: str | None = None


class SectionResult(BaseModel):
    kind: Literal["quiz", "coding"]
    dimension: str
    marks: float
    total: int
    cutoff: float


Verdict = Literal["likely", "close", "not_yet"]


class AssessmentSkillResult(BaseModel):
    skill_slug: str
    skill_name: str
    dimension: str
    correct: int
    asked: int


class AssessmentResponse(BaseModel):
    id: UUID
    status: str
    kind: str
    title: str
    focus: str | None
    created_at: datetime
    ends_at: datetime | None
    completed_at: datetime | None
    questions: list[AssessmentQuestion]
    skills: list[AssessmentSkillResult] = Field(default_factory=list)
    # Timed tests only, once finished.
    sections: list[SectionResult] = Field(default_factory=list)
    verdict: Verdict | None = None
    company: str | None = None


class CurrentAssessmentResponse(BaseModel):
    active: AssessmentResponse | None
    latest: AssessmentResponse | None
