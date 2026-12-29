from collections import defaultdict
from decimal import Decimal

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from app.core.enums import ActivityKind
from app.models import Hint, Problem, ProblemSkill, Skill, SkillDependency, Topic
from app.models.readiness import DimensionSkill, TargetProfile, TargetRequirement
from app.seed.coding_bank import CODE_SPECS, EXTRA_PROBLEMS
from app.seed.coding_bank_more import MORE_PROBLEMS, MORE_SPECS
from app.seed.coding_bank_sheet import SHEET_PROBLEMS, SHEET_SPECS
from app.seed.core_cs_data import (
    CORE_CS_DEPENDENCIES,
    CORE_CS_PROBLEMS,
    CORE_CS_SKILL_SLUGS,
    CORE_CS_SKILLS,
    CORE_CS_TOPIC,
)
from app.seed.data import PROBLEMS, SKILL_DEPENDENCIES, SKILLS, TOPICS
from app.seed.quiz_bank import (
    APTITUDE_SKILLS,
    CORE_CS_EXTRA_SKILLS,
    EXTRA_TOPICS,
    QUIZ_BANK,
    SQL_EXPLANATIONS,
)
from app.seed.quiz_bank_more import MORE_QUIZZES
from app.seed.readiness_data import TARGET_PROFILES
from app.seed.sql_bank import SQL_PROBLEMS, SQL_SPECS
from app.seed.sql_bank_more import MORE_SQL_PROBLEMS, MORE_SQL_SPECS

ALL_TOPICS = [*TOPICS, CORE_CS_TOPIC, *EXTRA_TOPICS]
ALL_SKILLS = [*SKILLS, *CORE_CS_SKILLS, *CORE_CS_EXTRA_SKILLS, *APTITUDE_SKILLS]
ALL_PROBLEMS = [
    *PROBLEMS,
    *EXTRA_PROBLEMS,
    *MORE_PROBLEMS,
    *SHEET_PROBLEMS,
    *SQL_PROBLEMS,
    *MORE_SQL_PROBLEMS,
    *CORE_CS_PROBLEMS,
    *QUIZ_BANK,
    *MORE_QUIZZES,
]
ALL_CODE_SPECS = {
    **CODE_SPECS,
    **MORE_SPECS,
    **SHEET_SPECS,
    **SQL_SPECS,
    **MORE_SQL_SPECS,
}
ALL_DEPENDENCIES = [*SKILL_DEPENDENCIES, *CORE_CS_DEPENDENCIES]


def validate_skill_graph_is_acyclic(dependencies: list[tuple[str, str]]) -> None:
    graph: dict[str, list[str]] = defaultdict(list)
    for prereq, skill in dependencies:
        if prereq == skill:
            raise ValueError(f"Self dependency detected for skill '{skill}'")
        graph[prereq].append(skill)

    visited: set[str] = set()
    visiting: set[str] = set()

    def dfs(node: str) -> None:
        if node in visiting:
            raise ValueError(f"Cycle detected involving skill '{node}'")
        if node in visited:
            return
        visiting.add(node)
        for neighbor in graph[node]:
            dfs(neighbor)
        visiting.remove(node)
        visited.add(node)

    nodes = set(graph.keys())
    for neighbor_list in graph.values():
        nodes.update(neighbor_list)
    for node in nodes:
        dfs(node)


def _upsert_all(session: Session, model, values_by_slug: dict[str, dict]) -> dict:
    """Update rows that share a slug and create the rest. Row ids never change."""
    rows = {row.slug: row for row in session.scalars(select(model))}
    for slug, values in values_by_slug.items():
        row = rows.get(slug)
        if row is None:
            rows[slug] = model(slug=slug, **values)
            session.add(rows[slug])
            continue
        for name, value in values.items():
            if getattr(row, name) != value:
                setattr(row, name, value)
    session.flush()
    return {slug: rows[slug] for slug in values_by_slug}


def _sync_hints(session: Session, problem_by_slug: dict[str, Problem]) -> None:
    existing = {(hint.problem_id, hint.ordinal): hint for hint in session.scalars(select(Hint))}
    for item in ALL_PROBLEMS:
        problem_id = problem_by_slug[item["slug"]].id
        for ordinal, body in enumerate(item["hints"], start=1):
            hint = existing.pop((problem_id, ordinal), None)
            if hint is None:
                session.add(Hint(problem_id=problem_id, ordinal=ordinal, body_md=body))
            elif hint.body_md != body:
                hint.body_md = body
    current = {problem.id for problem in problem_by_slug.values()}
    for hint in existing.values():
        if hint.problem_id in current:
            session.delete(hint)


def _quiz_spec(problem_data: dict) -> dict | None:
    spec = problem_data.get("quiz_spec")
    if spec is None:
        return None
    explanation = SQL_EXPLANATIONS.get(problem_data["slug"])
    return {**spec, "explanation": explanation} if explanation else spec


def seed_catalog(session: Session, commit: bool = True) -> dict[str, int]:
    """Bring the catalog in line with the files in this package.

    Safe on a live database: rows are matched by slug and updated in place, and content
    that has been removed is unpublished rather than deleted, so attempts stay valid.
    """
    validate_skill_graph_is_acyclic(ALL_DEPENDENCIES)

    topic_by_slug = _upsert_all(
        session,
        Topic,
        {
            item["slug"]: {"name": item["name"], "sort_order": item["sort_order"]}
            for item in ALL_TOPICS
        },
    )
    skill_by_slug = _upsert_all(
        session,
        Skill,
        {
            item["slug"]: {
                "name": item["name"],
                "topic_id": topic_by_slug[item["topic_slug"]].id,
                "description": item["description"],
                "is_foundational": item["is_foundational"],
                "sort_order": item["sort_order"],
            }
            for item in ALL_SKILLS
        },
    )
    problem_by_slug = _upsert_all(
        session,
        Problem,
        {
            item["slug"]: {
                "title": item["title"],
                "prompt_md": item["prompt_md"],
                "difficulty": item["difficulty"],
                "estimated_minutes": 1 if item.get("quiz_spec") else item["estimated_minutes"],
                "topic_id": topic_by_slug[item["topic_slug"]].id,
                "is_published": True,
                "solution_outline_md": item["solution_outline_md"],
                "activity_kind": item.get("activity_kind", ActivityKind.CODING),
                "quiz_spec": _quiz_spec(item),
                "code_spec": ALL_CODE_SPECS.get(item["slug"]),
            }
            for item in ALL_PROBLEMS
        },
    )

    # Link rows carry no learner data, so they are rebuilt from scratch.
    session.execute(delete(SkillDependency))
    session.execute(delete(ProblemSkill))
    session.add_all(
        SkillDependency(
            prerequisite_skill_id=skill_by_slug[prereq_slug].id,
            skill_id=skill_by_slug[skill_slug].id,
        )
        for prereq_slug, skill_slug in ALL_DEPENDENCIES
    )
    session.add_all(
        ProblemSkill(
            problem_id=problem_by_slug[item["slug"]].id,
            skill_id=skill_by_slug[link["skill_slug"]].id,
            weight=Decimal(str(link["weight"])),
        )
        for item in ALL_PROBLEMS
        for link in item["skills"]
    )
    _sync_hints(session, problem_by_slug)

    session.execute(
        update(Problem)
        .where(Problem.slug.not_in([item["slug"] for item in ALL_PROBLEMS]))
        .values(is_published=False)
    )
    session.flush()

    seed_readiness_config(session, skill_by_slug)

    if commit:
        session.commit()
    # Relationship collections loaded earlier would still show the old links.
    session.expire_all()

    return {
        "topics": session.scalar(select(func.count()).select_from(Topic)) or 0,
        "skills": session.scalar(select(func.count()).select_from(Skill)) or 0,
        "problems": session.scalar(select(func.count()).select_from(Problem)) or 0,
        "dependencies": session.scalar(select(func.count()).select_from(SkillDependency)) or 0,
        "hints": session.scalar(select(func.count()).select_from(Hint)) or 0,
        "target_profiles": session.scalar(select(func.count()).select_from(TargetProfile)) or 0,
        "dimension_skills": session.scalar(select(func.count()).select_from(DimensionSkill)) or 0,
    }


def seed_readiness_config(session: Session, skill_by_slug: dict[str, Skill]) -> None:
    session.execute(delete(DimensionSkill))
    core_cs = {*CORE_CS_SKILL_SLUGS, *(item["slug"] for item in CORE_CS_EXTRA_SKILLS)}
    aptitude = {item["slug"] for item in APTITUDE_SKILLS}
    for skill in skill_by_slug.values():
        if skill.slug in core_cs:
            dimension = "core_cs"
        elif skill.slug in aptitude:
            dimension = "aptitude"
        else:
            dimension = "dsa"
        session.add(DimensionSkill(dimension=dimension, skill_id=skill.id))
    session.flush()

    for profile_data in TARGET_PROFILES:
        profile = session.scalar(
            select(TargetProfile).where(TargetProfile.slug == profile_data["slug"])
        )
        if profile is None:
            profile = TargetProfile(
                slug=profile_data["slug"],
                name=profile_data["name"],
                description=profile_data["description"],
                is_system=profile_data["is_system"],
                sort_order=profile_data["sort_order"],
            )
            session.add(profile)
            session.flush()
        else:
            profile.name = profile_data["name"]
            profile.description = profile_data["description"]
            profile.is_system = profile_data["is_system"]
            profile.sort_order = profile_data["sort_order"]
            session.execute(
                delete(TargetRequirement).where(TargetRequirement.profile_id == profile.id)
            )
            session.flush()

        for requirement in profile_data["requirements"]:
            skill_slug = requirement["skill_slug"]
            skill_id = skill_by_slug[skill_slug].id if skill_slug else None
            session.add(
                TargetRequirement(
                    profile_id=profile.id,
                    dimension=requirement["dimension"],
                    skill_id=skill_id,
                    min_score=Decimal(requirement["min_score"]),
                    min_confidence=Decimal(requirement["min_confidence"]),
                    weight=Decimal(requirement["weight"]),
                    is_critical=requirement["is_critical"],
                )
            )
    session.flush()


def run_seed(session: Session, commit: bool = True) -> dict[str, int]:
    return seed_catalog(session, commit=commit)
