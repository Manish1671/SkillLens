"""Turn gaps into daily tasks that fit the time a learner has. Pure and deterministic."""

from collections import deque
from dataclasses import dataclass, field
from datetime import date, timedelta

ROTATION = 4  # skills in play at once: enough variety, still repeated within a week
MOCK_MINUTES = 30
MIN_MOCK_BUDGET = 45
SMALL_TASK = 10


@dataclass(frozen=True)
class Task:
    kind: str  # learn, solve, drill, mock, interview, build, revise
    area: str
    title: str
    detail: str
    minutes: int
    href: str
    ref: str = ""


@dataclass
class SkillQueue:
    """Everything still open for one skill, in the order to do it."""

    slug: str
    name: str
    area: str
    tasks: deque[Task]


@dataclass
class PlanInput:
    skills: list[SkillQueue]  # most valuable first
    interview: deque[Task] = field(default_factory=deque)
    build: deque[Task] = field(default_factory=deque)
    mock_weekday: int = 6  # the last study day of the week
    used: set[str] = field(default_factory=set)


def study_dates(start: date, count: int, study_days: list[int]) -> list[date]:
    """Study days among the next `count` calendar days."""
    days = (start + timedelta(days=offset) for offset in range(count))
    return [day for day in days if day.weekday() in study_days]


def build_day(day: date, index: int, budget: int, plan: PlanInput) -> list[Task]:
    tasks: list[Task] = []
    left = budget

    def take(task: Task) -> None:
        nonlocal left
        tasks.append(task)
        left -= task.minutes

    mock_ref = f"mock:{day.isoformat()}"
    if (
        day.weekday() == plan.mock_weekday
        and budget >= MIN_MOCK_BUDGET
        and mock_ref not in plan.used
    ):
        take(
            Task(
                kind="mock",
                area="all",
                title="Take a timed mock test",
                detail="Sit it in one go. The result updates your score and next week's plan.",
                minutes=MOCK_MINUTES,
                href="/mocks",
                ref=mock_ref,
            )
        )

    # One small non-coding task a day, so interviews and projects are not left to the end.
    side = plan.interview if index % 2 == 0 else plan.build
    side = side or plan.build or plan.interview
    if side and side[0].minutes <= max(SMALL_TASK, budget // 3):
        take(side.popleft())

    # Two skills a day, and a third only when plenty of time is left over. One drill per
    # skill: a second set of quick questions on the same day teaches little.
    open_skills = [skill for skill in plan.skills if skill.tasks][:ROTATION]
    if open_skills:
        shift = index % len(open_skills)
        for position, skill in enumerate(open_skills[shift:] + open_skills[:shift]):
            if position >= 3 or (position == 2 and left < budget / 4):
                break
            drilled = False
            for _ in range(3):
                if not skill.tasks or skill.tasks[0].minutes > left:
                    break
                if skill.tasks[0].kind == "drill":
                    if drilled:
                        break
                    drilled = True
                take(skill.tasks.popleft())
        # Always give at least one skill task, even on a very short day.
        if not any(task.area == skill.area for skill in open_skills for task in tasks):
            chosen = open_skills[shift]
            if chosen.tasks:
                take(chosen.tasks.popleft())
    return tasks


def build_plan(
    days: list[date], budget: int, plan: PlanInput, start_index: int = 0
) -> list[tuple[date, list[Task]]]:
    return [
        (day, build_day(day, start_index + offset, budget, plan)) for offset, day in enumerate(days)
    ]


@dataclass(frozen=True)
class Phase:
    key: str
    name: str
    goal: str
    start: date
    end: date


PHASES = (
    ("basics", "Close the gaps", "Learn each weak skill, then solve its easy problems", 0.45),
    ("depth", "Build depth", "Medium problems, projects and interview answers", 0.35),
    ("mocks", "Practise under time", "Timed mocks, revision and company rounds", 0.20),
)


def build_phases(start: date, target: date) -> list[Phase]:
    total = (target - start).days
    if total < 14:
        return [
            Phase(
                "mocks", "Final stretch", "Revise, take mocks and rehearse answers", start, target
            )
        ]
    phases: list[Phase] = []
    cursor = start
    for index, (key, name, goal, share) in enumerate(PHASES):
        last = index == len(PHASES) - 1
        end = target if last else cursor + timedelta(days=max(1, round(total * share)) - 1)
        phases.append(Phase(key, name, goal, cursor, end))
        cursor = end + timedelta(days=1)
    return phases
