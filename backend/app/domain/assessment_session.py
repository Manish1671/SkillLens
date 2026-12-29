"""Choose the questions for a placement assessment. Pure: no framework or database imports.

A skill needs two direct results before it gets a score, so the plan always asks
two questions per skill rather than one question on many skills.
"""

from dataclasses import dataclass
from random import Random

from app.core.enums import Difficulty, MasteryStatus, ReadinessDimension

QUESTIONS_PER_SKILL = 2
MIXED_SKILLS: dict[ReadinessDimension, int] = {
    ReadinessDimension.DSA: 4,
    ReadinessDimension.CORE_CS: 3,
    ReadinessDimension.APTITUDE: 3,
}
FOCUS_SKILLS = 5
WEAK_SCORE = 0.55

# Broad, commonly asked skills come first when nothing is known about a learner.
SKILL_PRIORITY: tuple[str, ...] = (
    "arrays",
    "hashing",
    "trees",
    "dynamic-programming",
    "two-pointers",
    "graphs",
    "binary-search",
    "linked-lists",
    "stack",
    "sql-basics",
    "operating-systems",
    "oop",
    "computer-networks",
    "sql-joins",
    "transactions",
    "quantitative",
    "logical-reasoning",
    "verbal-ability",
)
DIFFICULTY_ORDER = {Difficulty.EASY: 0, Difficulty.MEDIUM: 1, Difficulty.HARD: 2}


@dataclass(frozen=True)
class SkillState:
    slug: str
    name: str
    dimension: ReadinessDimension
    sort_order: int
    status: MasteryStatus
    score: float | None


@dataclass(frozen=True)
class QuizCandidate:
    problem_id: str
    slug: str
    skill_slug: str
    difficulty: Difficulty
    attempted: bool


@dataclass(frozen=True)
class PlannedQuestion:
    problem_id: str
    slug: str
    skill_slug: str
    skill_name: str
    dimension: ReadinessDimension


def _skill_key(skill: SkillState) -> tuple:
    if skill.status != MasteryStatus.ASSESSED or skill.score is None:
        need = 0
    elif skill.score < WEAK_SCORE:
        need = 1
    else:
        need = 2
    priority = (
        SKILL_PRIORITY.index(skill.slug) if skill.slug in SKILL_PRIORITY else len(SKILL_PRIORITY)
    )
    return (need, priority, skill.sort_order, skill.slug)


def plan_questions(
    skills: list[SkillState],
    quizzes: list[QuizCandidate],
    focus: ReadinessDimension | None = None,
) -> list[PlannedQuestion]:
    """Two questions each for the least-known skills, grouped by area then skill."""
    quotas = {focus: FOCUS_SKILLS} if focus else MIXED_SKILLS
    planned: list[PlannedQuestion] = []
    for dimension, quota in quotas.items():
        taken = 0
        for skill in sorted((s for s in skills if s.dimension == dimension), key=_skill_key):
            if taken >= quota:
                break
            options = sorted(
                (quiz for quiz in quizzes if quiz.skill_slug == skill.slug),
                key=lambda quiz: (quiz.attempted, DIFFICULTY_ORDER[quiz.difficulty], quiz.slug),
            )
            if len(options) < QUESTIONS_PER_SKILL:
                continue
            taken += 1
            planned.extend(
                PlannedQuestion(
                    problem_id=quiz.problem_id,
                    slug=quiz.slug,
                    skill_slug=skill.slug,
                    skill_name=skill.name,
                    dimension=dimension,
                )
                for quiz in options[:QUESTIONS_PER_SKILL]
            )
    return planned


def pick_problems(
    problems: list[QuizCandidate],
    skills: list[SkillState],
    wanted: tuple[str, ...],
    levels: tuple[str, ...],
    rng: Random,
) -> list[PlannedQuestion]:
    """One coding problem for each level. Unsolved ones first, and no skill twice if avoidable."""
    known = {skill.slug: skill for skill in skills}
    picked: list[QuizCandidate] = []
    for level in levels:
        used = {item.slug for item in picked}
        used_skills = {item.skill_slug for item in picked}
        pool = [
            item
            for item in problems
            if item.difficulty.value == level
            and item.skill_slug in wanted
            and item.skill_slug in known
            and item.slug not in used
        ]
        rng.shuffle(pool)
        pool.sort(key=lambda item: (item.attempted, item.skill_slug in used_skills))
        picked += pool[:1]
    return [
        PlannedQuestion(
            problem_id=item.problem_id,
            slug=item.slug,
            skill_slug=item.skill_slug,
            skill_name=known[item.skill_slug].name,
            dimension=known[item.skill_slug].dimension,
        )
        for item in picked
    ]


CLOSE_MARGIN = 0.15


@dataclass(frozen=True)
class SectionScore:
    kind: str
    dimension: str
    marks: float
    total: int
    cutoff: float

    @property
    def share(self) -> float:
        return self.marks / self.total if self.total else 0.0


def verdict(sections: list[SectionScore]) -> str | None:
    """Rounds usually have a cut-off in every section, so the weakest one decides."""
    if not sections:
        return None
    margin = min(section.share - section.cutoff for section in sections)
    if margin >= 0:
        return "likely"
    return "close" if margin >= -CLOSE_MARGIN else "not_yet"


def pick_questions(
    skills: list[SkillState],
    quizzes: list[QuizCandidate],
    wanted: tuple[str, ...],
    count: int,
    rng: Random,
) -> list[PlannedQuestion]:
    """`count` questions spread evenly over the wanted skills, new ones first."""
    known = {skill.slug: skill for skill in skills if skill.slug in wanted}
    piles: dict[str, list[QuizCandidate]] = {}
    for slug in wanted:
        pile = [quiz for quiz in quizzes if quiz.skill_slug == slug and slug in known]
        rng.shuffle(pile)
        pile.sort(key=lambda quiz: quiz.attempted)
        if pile:
            piles[slug] = pile
    picked: list[tuple[str, QuizCandidate]] = []
    while piles and len(picked) < count:
        for slug in list(piles):
            if len(picked) >= count:
                break
            picked.append((slug, piles[slug].pop(0)))
            if not piles[slug]:
                del piles[slug]
    order = {slug: index for index, slug in enumerate(wanted)}
    picked.sort(key=lambda item: order[item[0]])
    return [
        PlannedQuestion(
            problem_id=quiz.problem_id,
            slug=quiz.slug,
            skill_slug=slug,
            skill_name=known[slug].name,
            dimension=known[slug].dimension,
        )
        for slug, quiz in picked
    ]
