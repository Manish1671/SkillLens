"""Study plan, problem sheet and revision."""

from collections import deque
from datetime import UTC, date, datetime, timedelta
from uuid import UUID

from app.core.catalog_errors import NotFoundError
from app.core.enums import ActivityKind
from app.core.exceptions import AppError
from app.domain.assessment_session import SKILL_PRIORITY
from app.domain.insights import SKILL_GUIDE
from app.domain.revision import next_schedule
from app.domain.study_plan import (
    PlanInput,
    SkillQueue,
    Task,
    build_phases,
    build_plan,
    study_dates,
)
from app.models.planner import PlanTask, ReviewItem, StudyPlan
from app.models.problem import Problem, ProblemSkill
from app.repositories.planner_repository import PlannerRepository
from app.repositories.skill_repository import SkillRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.schemas.insights import (
    PhaseResponse,
    PlanLoad,
    PlanResponse,
    PlanSettings,
    PlanTaskResponse,
    ReviewListResponse,
    ReviewRow,
    SheetResponse,
    SheetRow,
    SheetUpdate,
)
from app.seed.interview_bank import INTERVIEW_QUESTIONS
from app.seed.lessons import LESSONS
from app.seed.mock_bank import MOCK_BY_KEY
from app.seed.sheet import SHEET, SHEET_BY_PRACTICE, SHEET_BY_SLUG
from app.services.insight_service import DEFAULT_TARGET, QUIZ_AREAS, InsightService, Picture
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

HORIZON_DAYS = 7
PAST_DAYS = 7
MAX_PLAN_DAYS = 730
REWRITE_MINUTES = 8
DIFFICULTY_ORDER = {"easy": 0, "medium": 1, "hard": 2}
DRILL_MINUTES = 8
DRILLS_PER_SKILL = 3
INTERVIEW_MINUTES = 10
BUILD_MINUTES = 15
MINUTES_PER_PROBLEM = 25
HOURS_PER_THEORY_SKILL = 2.5
LATER_LIMIT = 30


class PlannerService:
    def __init__(
        self,
        planner: PlannerRepository,
        workspace: WorkspaceRepository,
        skills: SkillRepository,
        insights: InsightService,
    ) -> None:
        self._repo = planner
        self._workspace = workspace
        self._skills = skills
        self._insights = insights

    # Plan

    def get_plan(
        self, session: Session, user_id: UUID, *, rebuilding: bool = False
    ) -> PlanResponse:
        """The current week, filled in where it is empty and ticked where work is done."""
        plan = self._repo.get_plan(session, user_id)
        if plan is None:
            return PlanResponse(
                settings=None,
                days_left=None,
                phases=[],
                tasks=[],
                load=None,
                done_last_week=0,
                planned_last_week=0,
            )
        today = datetime.now(UTC).date()
        self._fill(session, plan, today, rebuilding=rebuilding)
        self._tick(session, user_id, today)
        session.commit()
        rows = self._repo.list_tasks(
            session,
            user_id,
            today - timedelta(days=PAST_DAYS),
            today + timedelta(days=HORIZON_DAYS),
        )
        past = [row for row in rows if row.day < today]
        settings = PlanSettings(
            target_date=plan.target_date,
            minutes_per_day=plan.minutes_per_day,
            study_days=plan.study_days,
        )
        return PlanResponse(
            settings=settings,
            days_left=max(0, (plan.target_date - today).days),
            phases=[
                PhaseResponse.model_validate(phase)
                for phase in build_phases(plan.created_at.date(), plan.target_date)
            ],
            tasks=[PlanTaskResponse.model_validate(row) for row in rows],
            load=self._load(self._insights.picture(session, user_id), plan, today),
            done_last_week=sum(row.done_at is not None for row in past),
            planned_last_week=len(past),
        )

    def save_plan(self, session: Session, user_id: UUID, payload: PlanSettings) -> PlanResponse:
        today = datetime.now(UTC).date()
        if not today < payload.target_date <= today + timedelta(days=MAX_PLAN_DAYS):
            raise AppError(
                detail="Choose a date after today and within two years.",
                code="invalid_target_date",
                status_code=422,
            )
        plan = self._repo.get_plan(session, user_id)
        if plan is None:
            plan = StudyPlan(user_id=user_id)
            session.add(plan)
        for name, value in payload.model_dump().items():
            setattr(plan, name, value)
        session.flush()
        return self.rebuild(session, user_id)

    def rebuild(self, session: Session, user_id: UUID) -> PlanResponse:
        if self._repo.get_plan(session, user_id) is None:
            raise NotFoundError("Create a plan first.", "plan_not_found")
        self._repo.drop_open_tasks(session, user_id, datetime.now(UTC).date())
        session.flush()
        return self.get_plan(session, user_id, rebuilding=True)

    def set_done(
        self, session: Session, user_id: UUID, task_id: UUID, done: bool
    ) -> PlanTaskResponse:
        task = self._repo.get_task(session, user_id, task_id)
        if task is None:
            raise NotFoundError("That task is no longer in your plan.", "task_not_found")
        task.done_at = datetime.now(UTC) if done else None
        task.auto_done = False
        session.commit()
        return PlanTaskResponse.model_validate(task)

    def _fill(self, session: Session, plan: StudyPlan, today: date, *, rebuilding: bool) -> None:
        # The lock stops two open tabs from filling the same day twice.
        session.refresh(plan, with_for_update=True)
        end = today + timedelta(days=HORIZON_DAYS - 1)
        existing = self._repo.list_tasks(session, plan.user_id, today, end)
        spent: dict[date, int] = {}
        for row in existing:
            spent[row.day] = spent.get(row.day, 0) + row.minutes
        # A day that already has tasks is left alone, so finishing early does not add more.
        # Rebuilding tops up days where only finished tasks remain.
        days = [
            day
            for day in study_dates(today, HORIZON_DAYS, plan.study_days)
            if day <= plan.target_date
            and (day not in spent or rebuilding)
            and plan.minutes_per_day - spent.get(day, 0) >= BUILD_MINUTES
        ]
        if not days:
            return
        source = self._plan_input(session, plan.user_id, today)
        source.mock_weekday = max(plan.study_days)
        for day, tasks in build_plan(days, plan.minutes_per_day, source, days[0].toordinal()):
            left = plan.minutes_per_day - spent.get(day, 0)
            start = sum(row.day == day for row in existing)
            for position, task in enumerate(tasks, start=start):
                if position and task.minutes > left:
                    continue
                left -= task.minutes
                session.add(
                    PlanTask(
                        user_id=plan.user_id,
                        day=day,
                        position=position,
                        kind=task.kind,
                        area=task.area,
                        title=task.title,
                        detail=task.detail,
                        minutes=task.minutes,
                        href=task.href,
                        ref=task.ref,
                    )
                )
        session.flush()

    def _plan_input(self, session: Session, user_id: UUID, today: date) -> PlanInput:
        picture = self._insights.picture(session, user_id)
        used = self._repo.task_refs(session, user_id, today)
        solved = self._workspace.solved_problem_slugs(session, user_id)
        solved |= {
            SHEET_BY_SLUG[slug]["practice_slug"]
            for slug, row in self._repo.sheet_rows(session, user_id).items()
            if row.status == "solved" and slug in SHEET_BY_SLUG
        }
        coding: dict[str, list[Problem]] = {}
        for problem, skill_slug in self._coding_problems(session):
            coding.setdefault(skill_slug, []).append(problem)

        ranked = []
        for line in picture.lines:
            if line.key not in QUIZ_AREAS:
                continue
            target = line.target or DEFAULT_TARGET
            for station in line.stations:
                # An unknown skill is worth checking, but less urgent than a known weakness.
                missing = target * 0.8 if station.score is None else target - station.score
                if missing <= 0:
                    continue
                order = (
                    SKILL_PRIORITY.index(station.key)
                    if station.key in SKILL_PRIORITY
                    else len(SKILL_PRIORITY)
                )
                ranked.append((-(line.weight or 0.1) * missing, order, station, line.key))
        ranked.sort(key=lambda item: item[:2])

        skills = []
        for _, _, station, area in self._interleave(ranked):
            tasks: list[Task] = [
                Task(
                    "learn",
                    area,
                    f"Learn: {station.name}",
                    "Read the lesson and rewrite the example from memory.",
                    LESSONS[station.key]["minutes"] + REWRITE_MINUTES,
                    f"/skills/{station.key}",
                    f"learn:{station.key}",
                )
            ]
            practice = [
                Task(
                    "solve",
                    area,
                    f"Solve: {problem.title}",
                    f"{problem.difficulty.value.capitalize()}, {self._language(problem)}",
                    problem.estimated_minutes,
                    f"/practice/{problem.slug}",
                    f"problem:{problem.slug}",
                )
                for problem in sorted(
                    coding.get(station.key, []),
                    # Problems every company asks come before our extra ones.
                    key=lambda row: (
                        DIFFICULTY_ORDER[row.difficulty.value],
                        row.slug not in SHEET_BY_PRACTICE,
                    ),
                )
                if problem.slug not in solved
            ]
            drills = [
                Task(
                    "drill",
                    area,
                    f"Drill: {station.name}",
                    "Six quick questions. The result updates your score.",
                    DRILL_MINUTES,
                    f"/mocks?skill={station.key}",
                    f"drill:{station.key}:{number}",
                )
                for number in range(1, DRILLS_PER_SKILL + 1)
            ]
            # Learn, check, then practise, with another check after every few problems.
            tasks.append(drills.pop(0))
            while practice or drills:
                tasks.extend(practice[:3])
                practice = practice[3:]
                if drills:
                    tasks.append(drills.pop(0))
            skills.append(
                SkillQueue(
                    station.key,
                    station.name,
                    area,
                    deque(task for task in tasks if task.ref not in used),
                )
            )

        answered = {
            row.question_slug
            for row in self._workspace.list_answers(session, user_id)
            if row.rating is not None
        }
        interview = deque(
            Task(
                "interview",
                "interview",
                f"Answer aloud: {item['question']}"[:200],
                item["looking_for"],
                INTERVIEW_MINUTES,
                f"/interview?topic={item['category']}",
                f"interview:{item['slug']}",
            )
            for item in INTERVIEW_QUESTIONS
            if item["slug"] not in answered and f"interview:{item['slug']}" not in used
        )
        build = deque(
            Task(
                "build",
                line.key,
                f"{line.name}: {station.name}",
                "Tick it off there once it is true.",
                BUILD_MINUTES,
                station.href,
                f"build:{line.key}:{station.key}",
            )
            for line in (picture.line("projects"), picture.line("profile"))
            if line.weight > 0
            for station in line.stations
            if station.state != "done" and f"build:{line.key}:{station.key}" not in used
        )
        return PlanInput(skills=skills, interview=interview, build=build, used=used)

    @staticmethod
    def _interleave(ranked: list) -> list:
        """Best skill of each area first, so one heavy area does not crowd out the rest."""
        piles: dict[str, deque] = {}
        for item in ranked:
            piles.setdefault(item[3], deque()).append(item)
        order = []
        while any(piles.values()):
            # Two from the area that matters most, then one from each other area.
            for position, pile in enumerate(piles.values()):
                for _ in range(2 if position == 0 else 1):
                    if pile:
                        order.append(pile.popleft())
        return order

    @staticmethod
    def _coding_problems(session: Session) -> list[tuple[Problem, str]]:
        rows = session.scalars(
            select(Problem)
            .where(Problem.activity_kind == ActivityKind.CODING, Problem.is_published.is_(True))
            .options(selectinload(Problem.problem_skills).selectinload(ProblemSkill.skill))
            .order_by(Problem.estimated_minutes, Problem.slug)
        )
        return [
            (row, link.skill.slug)
            for row in rows
            for link in row.problem_skills
            if link.weight >= 1
        ]

    def _tick(self, session: Session, user_id: UUID, today: date) -> None:
        """Finish tasks whose work already shows up elsewhere."""
        rows = [
            row
            for row in self._repo.list_tasks(
                session,
                user_id,
                today - timedelta(days=PAST_DAYS),
                today + timedelta(days=HORIZON_DAYS),
            )
            if row.done_at is None
        ]
        if not rows:
            return
        solved = self._workspace.solved_problem_slugs(session, user_id)
        solved |= {
            SHEET_BY_SLUG[slug]["practice_slug"]
            for slug, row in self._repo.sheet_rows(session, user_id).items()
            if row.status != "todo" and slug in SHEET_BY_SLUG
        }
        rated = {
            row.question_slug
            for row in self._workspace.list_answers(session, user_id)
            if row.rating is not None
        }
        tests = self._workspace.completed_assessments(session, user_id)
        for row in rows:
            kind, _, rest = row.ref.partition(":")
            done = (
                (kind == "problem" and rest in solved)
                or (kind == "interview" and rest in rated)
                or (
                    kind == "mock"
                    and any(
                        test.kind in MOCK_BY_KEY and test.completed_at.date() == row.day
                        for test in tests
                    )
                )
                or (
                    kind == "drill"
                    and any(
                        test.kind == "drill"
                        and test.focus == rest.split(":")[0]
                        and test.completed_at.date() == row.day
                        for test in tests
                    )
                )
            )
            if done:
                row.done_at, row.auto_done = datetime.now(UTC), True

    @staticmethod
    def _load(picture: Picture, plan: StudyPlan, today: date) -> PlanLoad:
        hours = 0.0
        for line in picture.lines:
            if line.weight <= 0:
                continue
            for station in line.stations:
                if station.state == "done":
                    continue
                if station.key in SKILL_GUIDE:
                    left = max(0, (station.guide or 0) - (station.solved or 0))
                    hours += left * MINUTES_PER_PROBLEM / 60
                elif line.key in QUIZ_AREAS:
                    hours += HOURS_PER_THEORY_SKILL
                else:
                    hours += BUILD_MINUTES * 2 / 60
        total_days = max(0, (plan.target_date - today).days)
        days = len(study_dates(today, total_days, plan.study_days))
        return PlanLoad(
            needed_hours=round(hours), available_hours=round(days * plan.minutes_per_day / 60)
        )

    # Problem sheet

    def get_sheet(self, session: Session, user_id: UUID) -> SheetResponse:
        progress = self._repo.sheet_rows(session, user_id)
        solved = self._workspace.solved_problem_slugs(session, user_id)
        names = {skill.slug: skill.name for skill in self._skills.list_all(session)}
        return SheetResponse(
            items=[
                self._sheet_row(item, names, progress.get(item["slug"]), solved) for item in SHEET
            ]
        )

    def save_sheet(
        self, session: Session, user_id: UUID, slug: str, payload: SheetUpdate
    ) -> SheetRow:
        if slug not in SHEET_BY_SLUG:
            raise NotFoundError("That problem is not on the sheet.", "sheet_problem_not_found")
        solved = self._workspace.solved_problem_slugs(session, user_id)
        row = self._repo.save_sheet(
            session,
            user_id,
            slug,
            payload.status,
            payload.note.strip(),
            datetime.now(UTC).date(),
            before="solved" if SHEET_BY_SLUG[slug]["practice_slug"] in solved else "todo",
        )
        session.commit()
        names = {skill.slug: skill.name for skill in self._skills.list_all(session)}
        return self._sheet_row(SHEET_BY_SLUG[slug], names, row, solved)

    @staticmethod
    def _language(problem: Problem) -> str:
        return "in SQL" if problem.slug.startswith("sql-") else "with real tests"

    @staticmethod
    def _sheet_row(item: dict, names: dict[str, str], row, solved: set[str]) -> SheetRow:
        """A problem solved here counts, unless the learner has said otherwise."""
        return SheetRow(
            **item,
            skill_name=names.get(item["skill_slug"], item["skill_slug"]),
            url=f"https://leetcode.com/problems/{item['slug']}/",
            status=row.status if row else ("solved" if item["practice_slug"] in solved else "todo"),
            note=row.note if row else "",
        )

    # Revision

    def get_reviews(self, session: Session, user_id: UUID) -> ReviewListResponse:
        today = datetime.now(UTC).date()
        items = self._repo.list_reviews(session, user_id)
        problems = {
            row.slug: row
            for row in session.scalars(
                select(Problem)
                .where(Problem.slug.in_([item.ref for item in items]))
                .options(selectinload(Problem.problem_skills).selectinload(ProblemSkill.skill))
            )
        }
        due, later = [], []
        for item in items:
            row = self._review_row(item, problems)
            if row is not None:
                (due if item.due_on <= today else later).append(row)
        return ReviewListResponse(due=due, later=later[:LATER_LIMIT])

    @staticmethod
    def _review_row(item: ReviewItem, problems: dict[str, Problem]) -> ReviewRow | None:
        problem = problems.get(item.ref)
        if problem is None:
            return None
        main = max(problem.problem_skills, key=lambda link: link.weight, default=None)
        return ReviewRow(
            id=item.id,
            kind=item.kind,
            title=problem.title,
            skill_name=main.skill.name if main else "",
            difficulty=problem.difficulty.value,
            href=f"/practice/{item.ref}",
            due_on=item.due_on,
            interval_days=item.interval_days,
            lapses=item.lapses,
        )

    def grade_review(
        self, session: Session, user_id: UUID, item_id: UUID, grade: str
    ) -> ReviewListResponse:
        item = self._repo.get_review(session, user_id, item_id)
        if item is None:
            raise NotFoundError("That item is no longer in revision.", "review_not_found")
        schedule = next_schedule(item.interval_days, float(item.ease), item.reviews, grade)
        item.interval_days, item.ease = schedule.interval_days, schedule.ease
        item.due_on = datetime.now(UTC).date() + timedelta(days=schedule.interval_days)
        item.reviews += 1
        item.lapses += int(schedule.lapsed)
        session.commit()
        return self.get_reviews(session, user_id)

    def drop_review(self, session: Session, user_id: UUID, item_id: UUID) -> None:
        item = self._repo.get_review(session, user_id, item_id)
        if item is not None:
            session.delete(item)
            session.commit()
