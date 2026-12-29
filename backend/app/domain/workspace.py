"""Scoring for the areas a quiz cannot measure: projects, interviews and profile.

These are checklists the learner fills in, so every result is marked self-reported.
"""

from app.core.enums import DimensionStatus, ReadinessDimension
from app.domain.readiness import (
    DIMENSION_DISPLAY_NAMES,
    NEAR_READY_SCORE,
    READY_SCORE,
    DimensionReadinessResult,
)

PROJECT_CHECKS: tuple[tuple[str, str], ...] = (
    ("problem", "I can say what problem it solves in one sentence"),
    ("readme", "The README has setup steps and a screenshot"),
    ("deployed", "It is live at a link that works"),
    ("own_work", "I built the core of it myself and can walk through the code"),
    ("architecture", "I can draw its architecture from memory"),
    ("tradeoff", "I can defend one technical decision and its alternative"),
    ("tests", "It has tests for the parts that matter"),
    ("impact", "I can quote a number: users, speed, data size or accuracy"),
)

RESUME_CHECKS: tuple[tuple[str, str], ...] = (
    ("one_page", "It fits on one page"),
    ("impact_bullets", "Bullets start with a verb and include a result"),
    ("skills_true", "I can answer questions on every skill I list"),
    ("links_work", "Email, phone and every link are correct"),
    ("proofread", "Someone else has proofread it"),
    ("tailored", "I have a version matched to my target role"),
)

# Short forms for charts and lists.
PROJECT_SHORT_NAMES = {
    "problem": "Clear purpose",
    "readme": "README",
    "deployed": "Live link",
    "own_work": "Own code",
    "architecture": "Architecture",
    "tradeoff": "Trade-offs",
    "tests": "Tests",
    "impact": "Measured impact",
}
RESUME_SHORT_NAMES = {
    "one_page": "One page",
    "impact_bullets": "Bullets with results",
    "skills_true": "Honest skills list",
    "links_work": "Working links",
    "proofread": "Proofread",
    "tailored": "Tailored version",
}
PROFILE_LINKS: tuple[tuple[str, str], ...] = (
    ("github", "GitHub connected"),
    ("coding", "Coding profile"),
    ("linkedin", "LinkedIn"),
    ("resume", "Resume link"),
)

PROFILE_ITEMS = len(RESUME_CHECKS) + 4  # plus GitHub, coding profile, LinkedIn, resume link
COUNTED_PROJECTS = 2
COUNTED_INTERVIEW_ANSWERS = 8
MIN_INTERVIEW_ANSWERS = 3
# Your own rating only counts up to 70%. The rest has to be shown to an interviewer.
SELF_RATING_LIMIT = 3.5


def answer_rating(own: int | None, coach: float | None) -> float | None:
    """An answer out of 5: the interviewer's rating if there is one, else the learner's own."""
    if coach is not None:
        return float(coach)
    return min(float(own), SELF_RATING_LIMIT) if own is not None else None


def known_checks(selected: list[str], catalog: tuple[tuple[str, str], ...]) -> list[str]:
    """Keep only recognised keys, once each, in catalog order."""
    wanted = set(selected)
    return [key for key, _ in catalog if key in wanted]


def project_score(checks: list[str]) -> float:
    return round(len(known_checks(checks, PROJECT_CHECKS)) / len(PROJECT_CHECKS), 4)


def _result(
    key: ReadinessDimension, *, done: int, total: int, score: float | None
) -> DimensionReadinessResult:
    if done <= 0:
        status, score = DimensionStatus.NOT_ASSESSED, None
    elif score is None:
        status = DimensionStatus.EARLY
    elif score >= READY_SCORE:
        status = DimensionStatus.READY
    elif score >= NEAR_READY_SCORE:
        status = DimensionStatus.NEAR_READY
    else:
        status = DimensionStatus.DEVELOPING
    return DimensionReadinessResult(
        key=key,
        display_name=DIMENSION_DISPLAY_NAMES[key],
        status=status,
        score=round(score, 4) if score is not None else None,
        confidence=None,
        coverage=round(min(done, total) / total, 4),
        assessed_count=min(done, total),
        in_scope_count=total,
        bottleneck_applied=False,
        bottleneck_skill_slug=None,
        self_reported=True,
    )


def projects_dimension(project_checks: list[list[str]]) -> DimensionReadinessResult:
    """Average of the two strongest projects; a missing second project counts as zero."""
    best = sorted((project_score(checks) for checks in project_checks), reverse=True)
    counted = best[:COUNTED_PROJECTS]
    return _result(
        ReadinessDimension.PROJECTS,
        done=len(counted),
        total=COUNTED_PROJECTS,
        score=sum(counted) / COUNTED_PROJECTS,
    )


def interview_dimension(ratings: list[float]) -> DimensionReadinessResult:
    """Best eight answers, each out of five; unanswered slots count as zero."""
    best = sorted(ratings, reverse=True)[:COUNTED_INTERVIEW_ANSWERS]
    enough = len(best) >= MIN_INTERVIEW_ANSWERS
    return _result(
        ReadinessDimension.INTERVIEW,
        done=len(best),
        total=COUNTED_INTERVIEW_ANSWERS,
        score=sum(best) / (5 * COUNTED_INTERVIEW_ANSWERS) if enough else None,
    )


def profile_dimension(
    *, resume_checks: list[str], has_resume: bool, has_linkedin: bool, providers: set[str]
) -> DimensionReadinessResult:
    done = (
        len(known_checks(resume_checks, RESUME_CHECKS))
        + int(has_resume)
        + int(has_linkedin)
        + int("github" in providers)
        + int(bool(providers - {"github"}))
    )
    return _result(
        ReadinessDimension.PROFILE, done=done, total=PROFILE_ITEMS, score=done / PROFILE_ITEMS
    )


def proven_share(parts: list[tuple[float, bool]]) -> float:
    """How much of a score was shown rather than claimed. Parts are (score, was it shown)."""
    total = sum(score for score, _ in parts)
    return sum(score for score, shown in parts if shown) / total if total > 0 else 0.0


def placement_score(areas: list[tuple[float, float | None]]) -> float:
    """0-100 progress towards the target. Areas are (weight, score); unmeasured counts as 0."""
    total = sum(weight for weight, _ in areas)
    if total <= 0:
        return 0.0
    return round(100 * sum(weight * (score or 0) for weight, score in areas) / total, 1)
