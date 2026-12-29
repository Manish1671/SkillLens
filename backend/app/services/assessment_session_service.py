import random
from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.core.catalog_errors import NotFoundError
from app.core.enums import (
    ActivityKind,
    AttemptEventType,
    AttemptStatus,
    MasteryStatus,
    ReadinessDimension,
)
from app.core.exceptions import AppError
from app.domain.assessment_session import (
    QuizCandidate,
    SectionScore,
    SkillState,
    pick_problems,
    pick_questions,
    plan_questions,
    verdict,
)
from app.domain.quiz import (
    encode_quiz_response,
    evaluate_quiz_selection,
    public_quiz_options,
    valid_option_ids,
)
from app.domain.readiness import DIMENSION_DISPLAY_NAMES
from app.models.problem import Problem
from app.models.user import User
from app.models.workspace import AssessmentSession
from app.repositories.assessment_repository import MasteryRepository
from app.repositories.attempt_repository import AttemptRepository
from app.repositories.problem_repository import ProblemRepository
from app.repositories.readiness_repository import DimensionSkillRepository
from app.repositories.skill_repository import SkillRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.schemas.insights import SessionSummary
from app.schemas.workspace import (
    AnswerRequest,
    AssessmentQuestion,
    AssessmentResponse,
    AssessmentSkillResult,
    CurrentAssessmentResponse,
    SectionResult,
    StartAssessmentRequest,
)
from app.seed.mock_bank import MOCK_BY_KEY
from app.services.assessment_service import AssessmentService
from app.services.placement_action_service import PlacementActionService
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

DRILL_QUESTIONS = 6
ANSWER_GRACE = timedelta(seconds=45)
QUIZ_DIMENSIONS = {
    ReadinessDimension.DSA.value,
    ReadinessDimension.CORE_CS.value,
    ReadinessDimension.APTITUDE.value,
}


def mark_count(problem: Problem) -> int:
    """A query is right or wrong as a whole; code has one mark for each test."""
    spec = problem.code_spec or {}
    return 1 if spec.get("language") == "sql" else len(spec.get("tests", []))


def marks(problem: Problem, answer: dict | None) -> float:
    """0 to 1 for one question. Coding problems give part marks."""
    if answer is None:
        return 0.0
    if problem.activity_kind == ActivityKind.CODING:
        total = mark_count(problem)
        return min(answer["passed"], total) / total if total else 0.0
    return float(answer["option"] == (problem.quiz_spec or {}).get("correct_option_id"))


class AssessmentStateError(AppError):
    def __init__(self, detail: str, code: str) -> None:
        super().__init__(detail=detail, code=code, status_code=409)


class AssessmentSessionService:
    """A saved test. Answers are cheap writes; scoring happens once, at the end."""

    def __init__(
        self,
        workspace: WorkspaceRepository,
        skills: SkillRepository,
        problems: ProblemRepository,
        mastery: MasteryRepository,
        dimension_skills: DimensionSkillRepository,
        attempts: AttemptRepository,
        assessment: AssessmentService,
        placement_actions: PlacementActionService,
    ) -> None:
        self._workspace = workspace
        self._skills = skills
        self._problems = problems
        self._mastery = mastery
        self._dimension_skills = dimension_skills
        self._attempts = attempts
        self._assessment = assessment
        self._placement_actions = placement_actions

    def current(self, session: Session, user_id: UUID) -> CurrentAssessmentResponse:
        active = self._workspace.active_assessment(session, user_id)
        latest = self._workspace.latest_completed_assessment(session, user_id)
        return CurrentAssessmentResponse(
            active=self._to_response(session, active) if active else None,
            latest=self._to_response(session, latest) if latest else None,
        )

    def start(
        self, session: Session, user_id: UUID, payload: StartAssessmentRequest
    ) -> AssessmentResponse:
        """Resume the active test, or create one. Only one can be active per learner."""
        wanted = self._describe(session, payload)
        active = self._workspace.active_assessment(session, user_id)
        if active is not None and wanted["kind"] != "assessment":
            if (active.kind, active.focus) != (wanted["kind"], wanted["focus"]):
                raise AssessmentStateError(
                    f"You have a test in progress: {active.title}. Finish or discard it first.",
                    "assessment_active",
                )
        if active is None:
            questions = self._plan(session, user_id, payload)
            if not questions:
                raise AssessmentStateError(
                    "There are not enough questions for this yet.", "assessment_unavailable"
                )
            active = AssessmentSession(user_id=user_id, items=questions, answers={}, **wanted)
            session.add(active)
            try:
                session.commit()
            except IntegrityError:  # Two tabs started at the same moment.
                session.rollback()
                active = self._workspace.active_assessment(session, user_id)
                if active is None:
                    raise
        return self._to_response(session, active)

    def _describe(self, session: Session, payload: StartAssessmentRequest) -> dict:
        if payload.mock:
            mock = MOCK_BY_KEY.get(payload.mock)
            if mock is None:
                raise NotFoundError("That mock test does not exist.", "mock_not_found")
            return {
                "kind": mock["key"],
                "title": mock["name"],
                "focus": None,
                "duration_seconds": mock["minutes"] * 60,
            }
        if payload.skill:
            skill = next(
                (row for row in self._skills.list_all(session) if row.slug == payload.skill), None
            )
            if skill is None:
                raise NotFoundError("That skill does not exist.", "skill_not_found")
            return {
                "kind": "drill",
                "title": f"{skill.name} drill",
                "focus": skill.slug,
                "duration_seconds": None,
            }
        area = ReadinessDimension(payload.focus) if payload.focus else None
        return {
            "kind": "assessment",
            "title": f"{DIMENSION_DISPLAY_NAMES[area]} check" if area else "Placement assessment",
            "focus": payload.focus,
            "duration_seconds": None,
        }

    def history(self, session: Session, user_id: UUID) -> list[SessionSummary]:
        rows = self._workspace.completed_assessments(session, user_id)
        slugs = {item["slug"] for row in rows for item in row.items}
        problems = {
            row.slug: row for row in session.scalars(select(Problem).where(Problem.slug.in_(slugs)))
        }
        summaries = []
        for row in rows:
            areas: dict[str, tuple[int, int]] = {}
            earned = 0.0
            for item in row.items:
                problem = problems.get(item["slug"])
                mark = marks(problem, row.answers.get(item["slug"])) if problem else 0.0
                earned += mark
                correct, asked = areas.get(item["dimension"], (0, 0))
                areas[item["dimension"]] = (correct + int(mark == 1), asked + 1)
            summaries.append(
                SessionSummary(
                    id=row.id,
                    kind=row.kind,
                    title=row.title,
                    completed_at=row.completed_at,
                    correct=round(earned, 2),
                    asked=len(row.items),
                    answered=len(row.answers),
                    seconds=sum(answer["seconds"] for answer in row.answers.values()),
                    areas=areas,
                    verdict=verdict(self._sections(row, problems)),
                )
            )
        return summaries

    @staticmethod
    def _sections(row: AssessmentSession, problems: dict[str, Problem]) -> list[SectionScore]:
        """Marks against the cut-off in each part of a timed test. Skipped counts as zero."""
        mock = MOCK_BY_KEY.get(row.kind)
        if mock is None:
            return []
        cutoffs = {(part["kind"], part["dimension"]): part["cutoff"] for part in mock["sections"]}
        earned: dict[tuple[str, str], list[float]] = {}
        for item in row.items:
            key = (item.get("kind", "quiz"), item["dimension"])
            problem = problems.get(item["slug"])
            if problem is not None and key in cutoffs:
                earned.setdefault(key, []).append(marks(problem, row.answers.get(item["slug"])))
        return [
            SectionScore(kind, dimension, round(sum(got), 2), len(got), cutoffs[kind, dimension])
            for (kind, dimension), got in earned.items()
        ]

    def answer(self, session: Session, user_id: UUID, payload: AnswerRequest) -> None:
        active = self._require_active(session, user_id)
        ends_at = self._ends_at(active)
        if ends_at and datetime.now(UTC) > ends_at + ANSWER_GRACE:
            raise AssessmentStateError("Time is up. Submit the test to see results.", "time_up")
        if payload.slug not in {item["slug"] for item in active.items}:
            raise NotFoundError("That question is not part of this assessment.", "not_in_test")
        problem = self._problems.find_published_by_slug(session, payload.slug)
        if problem is None:
            raise NotFoundError("That question is no longer available.", "not_in_test")
        if payload.code is not None:
            # Code runs in the learner's browser, so the count is theirs. Cap it at the real total.
            if problem.activity_kind != ActivityKind.CODING:
                raise NotFoundError("That question is not a coding problem.", "invalid_answer")
            answer = {
                "code": payload.code,
                "language": payload.language,
                "passed": min(payload.passed, mark_count(problem)),
                "seconds": payload.seconds,
            }
        elif payload.option in valid_option_ids(problem.quiz_spec):
            answer = {"option": payload.option, "seconds": payload.seconds}
        else:
            raise NotFoundError("That answer is not one of the choices.", "invalid_quiz_option")
        # Reassign: in-place changes to a JSON column are not tracked.
        active.answers = {**active.answers, payload.slug: answer}
        session.commit()

    def discard(self, session: Session, user_id: UUID) -> None:
        self._require_active(session, user_id).status = "abandoned"
        session.commit()

    def finish(self, session: Session, user: User) -> AssessmentResponse:
        """Turn answers into evidence. Skipped questions are left out, not marked wrong."""
        active = self._require_active(session, user.id)
        if not active.answers:
            raise AssessmentStateError(
                "Answer at least one question before finishing.", "assessment_empty"
            )
        problems = self._problems_by_slug(session, active)
        now = datetime.now(UTC)
        last_attempt_id: UUID | None = None
        for item in active.items:
            answer = active.answers.get(item["slug"])
            problem = problems.get(item["slug"])
            if answer is None or problem is None:
                continue
            attempt = self._attempts.find_in_progress_for_problem(session, user.id, problem.id)
            if attempt is None:
                attempt = self._attempts.create_attempt(
                    session,
                    user_id=user.id,
                    problem_id=problem.id,
                    client_attempt_id=f"as:{active.id.hex}:{problem.id.hex[:24]}",
                )
                self._attempts.add_event(session, attempt.id, AttemptEventType.STARTED, {})
            attempt.status = AttemptStatus.SUBMITTED
            attempt.submitted_at = now
            attempt.time_spent_seconds = answer["seconds"]
            coding = problem.activity_kind == ActivityKind.CODING
            if coding:
                attempt.is_correct = marks(problem, answer) == 1
                attempt.code_text = answer["code"]
                given = {"tests_passed": answer["passed"], "tests_total": mark_count(problem)}
            else:
                attempt.is_correct = evaluate_quiz_selection(problem.quiz_spec, answer["option"])
                attempt.code_text = encode_quiz_response(answer["option"])
                given = {"selected_option": answer["option"]}
            self._attempts.add_event(
                session,
                attempt.id,
                AttemptEventType.SUBMITTED,
                {
                    "is_correct": attempt.is_correct,
                    "time_spent_seconds": attempt.time_spent_seconds,
                    "activity_kind": problem.activity_kind.value,
                    **given,
                },
            )
            self._assessment.process_submission(session, user, attempt, problem, recommend=False)
            last_attempt_id = attempt.id
        active.status = "completed"
        active.completed_at = now
        session.flush()
        if last_attempt_id is not None:
            self._placement_actions.refresh_after_submission(session, user.id, last_attempt_id)
        session.commit()
        return self._to_response(session, active)

    def _require_active(self, session: Session, user_id: UUID) -> AssessmentSession:
        active = self._workspace.active_assessment(session, user_id, lock=True)
        if active is None:
            raise AssessmentStateError("There is no assessment in progress.", "no_assessment")
        return active

    @staticmethod
    def _ends_at(row: AssessmentSession) -> datetime | None:
        if row.duration_seconds is None:
            return None
        return row.created_at + timedelta(seconds=row.duration_seconds)

    def _plan(self, session: Session, user_id: UUID, payload: StartAssessmentRequest) -> list[dict]:
        dimension_by_skill = {
            link.skill_id: ReadinessDimension(link.dimension)
            for link in self._dimension_skills.list_all(session)
            if link.dimension in QUIZ_DIMENSIONS
        }
        masteries = {row.skill_id: row for row in self._mastery.list_for_user(session, user_id)}
        skills: list[SkillState] = []
        for skill in self._skills.list_all(session):
            dimension = dimension_by_skill.get(skill.id)
            if dimension is None:
                continue
            mastery = masteries.get(skill.id)
            assessed = mastery is not None and mastery.status == MasteryStatus.ASSESSED
            skills.append(
                SkillState(
                    slug=skill.slug,
                    name=skill.name,
                    dimension=dimension,
                    sort_order=skill.sort_order,
                    status=mastery.status if mastery else MasteryStatus.INSUFFICIENT,
                    score=float(mastery.score) if assessed else None,
                )
            )
        rows = list(
            session.scalars(
                select(Problem)
                .where(Problem.is_published.is_(True))
                .options(selectinload(Problem.problem_skills))
            )
        )
        states = self._problems.get_learner_states(session, user_id, [row.id for row in rows])
        slug_by_id = {skill.id: skill.slug for skill in self._skills.list_all(session)}
        candidates = [
            QuizCandidate(
                problem_id=str(row.id),
                slug=row.slug,
                skill_slug=slug_by_id[link.skill_id],
                difficulty=row.difficulty,
                attempted=bool(states.get(row.id) and states[row.id].attempted),
            )
            for row in rows
            for link in row.problem_skills
            if link.weight >= 1
        ]
        coding = {str(row.id) for row in rows if row.activity_kind == ActivityKind.CODING}
        quizzes = [item for item in candidates if item.problem_id not in coding]
        problems = [item for item in candidates if item.problem_id in coding]
        rng = random.Random()
        if payload.mock:
            planned = []
            for part in MOCK_BY_KEY[payload.mock]["sections"]:
                if part["kind"] == "coding":
                    planned += pick_problems(problems, skills, part["skills"], part["levels"], rng)
                else:
                    planned += pick_questions(skills, quizzes, part["skills"], part["count"], rng)
        elif payload.skill:
            planned = pick_questions(skills, quizzes, (payload.skill,), DRILL_QUESTIONS, rng)
        else:
            focus = ReadinessDimension(payload.focus) if payload.focus else None
            planned = plan_questions(skills, quizzes, focus)
        return [
            {
                "slug": item.slug,
                "skill_slug": item.skill_slug,
                "skill_name": item.skill_name,
                "dimension": item.dimension.value,
                "kind": "coding" if item.problem_id in coding else "quiz",
            }
            for item in planned
        ]

    def _problems_by_slug(self, session: Session, row: AssessmentSession) -> dict[str, Problem]:
        slugs = [item["slug"] for item in row.items]
        found = session.scalars(
            select(Problem)
            .where(Problem.slug.in_(slugs))
            .options(selectinload(Problem.problem_skills))
        )
        return {problem.slug: problem for problem in found}

    def _to_response(self, session: Session, row: AssessmentSession) -> AssessmentResponse:
        problems = self._problems_by_slug(session, row)
        finished = row.status == "completed"
        questions: list[AssessmentQuestion] = []
        tallies: dict[str, AssessmentSkillResult] = {}
        for item in row.items:
            problem = problems.get(item["slug"])
            if problem is None:
                continue
            spec = problem.quiz_spec or {}
            options = public_quiz_options(spec)
            # Same order every time for this test, but not the order in the question bank.
            random.Random(f"{row.id}{problem.slug}").shuffle(options)
            answer = row.answers.get(problem.slug)
            coding = problem.activity_kind == ActivityKind.CODING
            questions.append(
                AssessmentQuestion(
                    slug=problem.slug,
                    kind="coding" if coding else "quiz",
                    title=problem.title if coding or finished else "",
                    difficulty=problem.difficulty.value,
                    code_spec=problem.code_spec if coding else None,
                    code=answer.get("code") if answer else None,
                    language=answer.get("language") if answer else None,
                    passed=answer.get("passed", 0) if answer else 0,
                    total=mark_count(problem) if coding else 0,
                    prompt_md=problem.prompt_md,
                    options=options,
                    dimension=item["dimension"],
                    skill_slug=item["skill_slug"],
                    skill_name=item["skill_name"],
                    selected=answer.get("option") if answer else None,
                    seconds=answer["seconds"] if answer else 0,
                    correct=spec.get("correct_option_id") if finished else None,
                    explanation=(
                        (problem.solution_outline_md if coding else spec.get("explanation"))
                        if finished
                        else None
                    ),
                )
            )
            if finished and answer:
                tally = tallies.setdefault(
                    item["skill_slug"],
                    AssessmentSkillResult(
                        skill_slug=item["skill_slug"],
                        skill_name=item["skill_name"],
                        dimension=item["dimension"],
                        correct=0,
                        asked=0,
                    ),
                )
                tally.asked += 1
                tally.correct += int(marks(problem, answer) == 1)
        sections = self._sections(row, problems) if finished else []
        return AssessmentResponse(
            id=row.id,
            status=row.status,
            kind=row.kind,
            title=row.title,
            focus=row.focus,
            created_at=row.created_at,
            ends_at=self._ends_at(row),
            completed_at=row.completed_at,
            questions=questions,
            skills=list(tallies.values()),
            sections=[
                SectionResult(
                    kind=part.kind,
                    dimension=part.dimension,
                    marks=part.marks,
                    total=part.total,
                    cutoff=part.cutoff,
                )
                for part in sections
            ],
            verdict=verdict(sections),
            company=(MOCK_BY_KEY.get(row.kind) or {}).get("company"),
        )
