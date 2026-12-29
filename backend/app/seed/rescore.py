"""Recalculate saved skill scores from stored evidence.

Scores are a cache of the evidence, so a change to the formula would otherwise leave
old and new scores side by side until each learner next practised each skill.
Every score is worked out as of that learner's last attempt, so running this again,
for example on each server restart, changes nothing.
"""

from collections import defaultdict
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.mastery import EvidenceInput, compute_mastery
from app.models.assessment import EvidenceItem, SkillMastery
from app.models.skill import SkillDependency


def _prerequisites_first(skills: set, prerequisites: dict) -> list:
    ordered: list = []
    seen: set = set()

    def visit(skill) -> None:
        if skill in seen:
            return
        seen.add(skill)
        for prerequisite in prerequisites[skill]:
            visit(prerequisite)
        if skill in skills:
            ordered.append(skill)

    for skill in sorted(skills, key=str):
        visit(skill)
    return ordered


def rescore_mastery(session: Session) -> int:
    """Returns how many saved scores changed. The caller commits."""
    rows = {(row.user_id, row.skill_id): row for row in session.scalars(select(SkillMastery))}
    if not rows:
        return 0

    evidence = defaultdict(list)
    for item in session.scalars(select(EvidenceItem)):
        evidence[item.user_id, item.skill_id].append(
            EvidenceInput(
                polarity=item.polarity,
                strength=float(item.strength),
                created_at=item.created_at,
                evidence_type=item.evidence_type,
            )
        )
    prerequisites = defaultdict(list)
    for edge in session.scalars(select(SkillDependency)):
        prerequisites[edge.skill_id].append(edge.prerequisite_skill_id)

    changed = 0
    order = _prerequisites_first({skill for _, skill in rows}, prerequisites)
    for user in {user for user, _ in rows}:
        for skill in order:
            row = rows.get((user, skill))
            if row is None or row.last_attempt_at is None:
                continue
            limits = [
                float(rows[user, item].score)
                for item in prerequisites[skill]
                if (user, item) in rows
            ]
            result = compute_mastery(evidence[user, skill], row.last_attempt_at, limits)
            values = (
                Decimal(str(result.score)),
                Decimal(str(result.confidence)),
                result.status,
            )
            if values != (row.score, row.confidence, row.status):
                row.score, row.confidence, row.status = values
                changed += 1
    session.flush()
    return changed
