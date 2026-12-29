"""Everything that answers "where am I, and what do I lack?"."""

from collections import Counter
from datetime import UTC, date, datetime, timedelta
from uuid import UUID

from app.core.enums import PlacementActionKind
from app.domain.insights import (
    CONTEST_GUIDE,
    SKILL_GUIDE,
    activity_streaks,
    guide_for,
    practice_by_skill,
)
from app.domain.workspace import (
    COUNTED_INTERVIEW_ANSWERS,
    PROFILE_LINKS,
    PROJECT_CHECKS,
    PROJECT_SHORT_NAMES,
    RESUME_CHECKS,
    RESUME_SHORT_NAMES,
    answer_rating,
    placement_score,
    project_score,
    proven_share,
)
from app.models.workspace import APPLICATION_STATUSES, ConnectedAccount, LearnerProfile
from app.repositories.planner_repository import PlannerRepository
from app.repositories.workspace_repository import WorkspaceRepository
from app.schemas.insights import (
    AnalysisResponse,
    AreaLine,
    CompanyFit,
    CompanyListResponse,
    CompanyRound,
    CompanySkill,
    DashboardResponse,
    Gap,
    PracticeTotals,
    RatingLine,
    Station,
    Strength,
    TargetRef,
)
from app.schemas.workspace import DashboardAction, DashboardPoint
from app.seed.companies import COMPANIES, COMPANY_NOTE
from app.seed.interview_bank import INTERVIEW_BY_SLUG, INTERVIEW_CATEGORIES
from app.services.placement_action_service import PlacementActionService
from app.services.profile_sync import SITE_NAMES
from app.services.readiness_service import ReadinessService
from app.services.workspace_service import WorkspaceService
from sqlalchemy.orm import Session

HISTORY_DAYS = 120
ACTIVITY_DAYS = 365
CLOSED_STATUSES = {"offer", "rejected"}
QUIZ_AREAS = ("dsa", "core_cs", "aptitude")
DEFAULT_TARGET = 0.7
WEAK_SKILL_GAPS = 6
STEADY_DAYS = 12
# Added to the points a gap is worth, so must-pass areas come first among similar gains.
URGENCY = {"high": 4.0, "medium": 1.5, "low": 0.0}


def _names(items: list[str], limit: int = 3) -> str:
    shown = items[:limit]
    rest = len(items) - len(shown)
    if rest > 0:
        return f"{', '.join(shown)} and {rest} more"
    return shown[0] if len(shown) == 1 else f"{', '.join(shown[:-1])} and {shown[-1]}"


class Picture:
    """One learner's full position, computed once and shared by every page that needs it."""

    def __init__(self) -> None:
        self.target: TargetRef | None = None
        self.state = "not_assessed"
        self.score: float | None = None
        self.proven = 0.0
        self.potential = 0.0
        self.lines: list[AreaLine] = []
        self.accounts: list[ConnectedAccount] = []
        self.activity: dict[str, dict[date, int]] = {}
        self.totals: PracticeTotals
        self.ratings: list[RatingLine] = []

    def line(self, key: str) -> AreaLine:
        return next(item for item in self.lines if item.key == key)


class InsightService:
    def __init__(
        self,
        workspace: WorkspaceRepository,
        planner: PlannerRepository,
        readiness: ReadinessService,
        actions: PlacementActionService,
        workspace_service: WorkspaceService,
    ) -> None:
        self._repo = workspace
        self._planner = planner
        self._readiness = readiness
        self._actions = actions
        self._workspace = workspace_service

    # The full picture

    def picture(self, session: Session, user_id: UUID) -> Picture:
        result = Picture()
        profile, placement = self._readiness.compute_placement(session, user_id)
        slug = profile.slug if profile else None
        result.target = TargetRef(slug=profile.slug, name=profile.name) if profile else None
        result.state = placement.state.value
        result.accounts = self._repo.list_accounts(session, user_id)
        inputs = self._readiness.skill_inputs(session, user_id, slug)
        practice = practice_by_skill([row.stats for row in result.accounts])
        areas = self._readiness.skills_by_area(session)
        checklists = self._checklist_stations(session, user_id, result.accounts)
        gaps = {gap.dimension: gap for gap in placement.gaps if gap.skill_slug is None}
        interview_proof = self._interview_proof(session, user_id)

        for item in placement.dimensions:
            gap = gaps.get(item.key)
            weight = gap.weight if gap else 0.0
            target = gap.required if gap else None
            key = item.key.value
            bar = target or DEFAULT_TARGET
            stations = checklists.get(key) or [
                Station(
                    key=skill,
                    name=inputs[skill].skill_name,
                    state=(
                        "open"
                        if inputs[skill].score is None
                        else "done"
                        if inputs[skill].score >= bar
                        else "started"
                    ),
                    score=inputs[skill].score,
                    estimated=inputs[skill].estimated,
                    href=f"/skills/{skill}",
                    solved=practice.get(skill, 0) if skill in SKILL_GUIDE else None,
                    guide=guide_for(skill, slug),
                    results=0 if inputs[skill].estimated else inputs[skill].evidence_count,
                )
                for skill in areas.get(key, [])
            ]
            score = item.score or 0.0
            points = round(100 * weight * score, 1)
            share = (
                proven_share([(row.score, not row.estimated) for row in stations if row.score])
                if key in QUIZ_AREAS
                else interview_proof
                if key == "interview"
                else 0.0
            )
            result.lines.append(
                AreaLine(
                    key=key,
                    name=item.display_name,
                    score=item.score,
                    target=target,
                    weight=weight,
                    points=points,
                    proven=round(points * share, 1),
                    points_open=round(100 * weight * max(0.0, (target or 0) - score), 1),
                    is_critical=bool(gap and gap.is_critical),
                    self_reported=item.self_reported and share < 1,
                    estimated_count=item.estimated_count,
                    done=sum(station.state == "done" for station in stations),
                    total=len(stations),
                    stations=stations,
                )
            )

        if profile is not None:
            result.score = placement_score([(line.weight, line.score) for line in result.lines])
            result.proven = round(sum(line.proven for line in result.lines), 1)
            result.potential = round(
                sum(line.points + line.points_open for line in result.lines), 1
            )
        self._add_practice(session, user_id, slug, result)
        return result

    def _interview_proof(self, session: Session, user_id: UUID) -> float:
        """The share of the counted interview answers that an interviewer rated."""
        rated = [
            (value, row.coach_score is not None)
            for row in self._repo.list_answers(session, user_id)
            if (value := answer_rating(row.rating, row.coach_score)) is not None
        ]
        return proven_share(sorted(rated, reverse=True)[:COUNTED_INTERVIEW_ANSWERS])

    def _checklist_stations(
        self, session: Session, user_id: UUID, accounts: list[ConnectedAccount]
    ) -> dict[str, list[Station]]:
        projects = self._repo.list_projects(session, user_id)
        best = max(projects, key=lambda row: project_score(row.checks), default=None)
        ticked = set(best.checks) if best else set()
        built = [
            Station(
                key=key,
                name=PROJECT_SHORT_NAMES[key],
                state="done" if key in ticked else "open",
                href="/projects",
            )
            for key, _ in PROJECT_CHECKS
        ]
        built.append(
            Station(
                key="second-project",
                name="Second project",
                state="done" if len(projects) > 1 else "open",
                href="/projects",
            )
        )

        ratings: dict[str, list[float]] = {}
        for row in self._repo.list_answers(session, user_id):
            question = INTERVIEW_BY_SLUG.get(row.question_slug)
            value = answer_rating(row.rating, row.coach_score)
            if question and value is not None:
                ratings.setdefault(question["category"], []).append(value)
        talks = []
        for category in INTERVIEW_CATEGORIES:
            given = ratings.get(category["key"], [])
            average = sum(given) / (5 * len(given)) if given else None
            strong = len(given) >= 2 and (average or 0) >= 0.7
            talks.append(
                Station(
                    key=category["key"],
                    name=category["name"],
                    state="done" if strong else "started" if given else "open",
                    score=round(average, 4) if average is not None else None,
                    href=f"/interview?topic={category['key']}",
                    results=len(given),
                )
            )

        learner = self._repo.get_profile(session, user_id)
        have = self._profile_links(learner, accounts)
        done = set(learner.resume_checks) if learner else set()
        presence = [
            Station(
                key=key,
                name=name,
                state="done" if have[key] else "open",
                href="/profiles" if key in {"github", "coding"} else "/resume",
            )
            for key, name in PROFILE_LINKS
        ] + [
            Station(
                key=key,
                name=RESUME_SHORT_NAMES[key],
                state="done" if key in done else "open",
                href="/resume",
            )
            for key, _ in RESUME_CHECKS
        ]
        return {"projects": built, "interview": talks, "profile": presence}

    @staticmethod
    def _profile_links(
        learner: LearnerProfile | None, accounts: list[ConnectedAccount]
    ) -> dict[str, bool]:
        providers = {row.provider for row in accounts}
        return {
            "github": "github" in providers,
            "coding": bool(providers - {"github"}),
            "linkedin": bool(learner and learner.linkedin_url),
            "resume": bool(learner and learner.resume_url),
        }

    def _add_practice(
        self, session: Session, user_id: UUID, slug: str | None, result: Picture
    ) -> None:
        here = self._repo.activity_by_day(session, user_id, ACTIVITY_DAYS)
        activity = {"skilllens": here} if here else {}
        sums: Counter[str] = Counter()
        guides = CONTEST_GUIDE.get(slug or "", {})
        for row in result.accounts:
            stats = row.stats
            days = {date.fromisoformat(day): n for day, n in (stats.get("activity") or {}).items()}
            if days:
                activity[row.provider] = days
            for key in ("solved", "easy", "medium", "hard"):
                sums[key] += stats.get(key) or 0
            if stats.get("rating"):
                result.ratings.append(
                    RatingLine(
                        provider=row.provider,
                        rating=stats["rating"],
                        best=stats.get("max_rating"),
                        guide=guides.get(row.provider),
                        points=stats.get("rating_history") or [],
                    )
                )
        today = datetime.now(UTC).date()
        active = {day for days in activity.values() for day in days}
        streak, longest = activity_streaks(active, today)
        solved_here = self._repo.solved_count(session, user_id)
        result.activity = activity
        result.totals = PracticeTotals(
            solved=sums["solved"] + solved_here,
            solved_here=solved_here,
            easy=sums["easy"],
            medium=sums["medium"],
            hard=sums["hard"],
            guide=sum(guide_for(skill, slug) or 0 for skill in SKILL_GUIDE),
            active_days_30=sum(day > today - timedelta(days=30) for day in active),
            streak=streak,
            longest_streak=longest,
        )

    # Gaps

    def gaps(self, picture: Picture) -> list[Gap]:
        if picture.target is None:
            return []
        found = [
            *self._area_gaps(picture),
            *self._skill_gaps(picture),
            *self._practice_gaps(picture),
            *self._checklist_gaps(picture),
        ]
        return sorted(found, key=lambda gap: (-gap.points - URGENCY[gap.severity], gap.key))

    def _area_gaps(self, picture: Picture) -> list[Gap]:
        found = []
        for line in picture.lines:
            if line.key not in QUIZ_AREAS or line.weight <= 0 or line.points_open <= 0:
                continue
            severity = "high" if line.is_critical else "medium"
            share = round(100 * line.weight)
            if line.score is None:
                found.append(
                    Gap(
                        key=f"area-{line.key}",
                        area=line.key,
                        title=f"{line.name} is not measured yet",
                        why=f"It decides {share} of your 100 points and counts as zero until "
                        "you have results in three skills.",
                        fix="Take a short check",
                        href=f"/mocks?focus={line.key}",
                        severity=severity,
                        points=line.points_open,
                        target=line.target,
                    )
                )
                continue
            weak = sorted(
                (item for item in line.stations if item.score is not None),
                key=lambda item: item.score or 0,
            )[:3]
            found.append(
                Gap(
                    key=f"area-{line.key}",
                    area=line.key,
                    title=f"{line.name} is below target",
                    why=f"You are at {line.score:.0%} and {picture.target.name} needs "
                    f"{line.target:.0%}. Weakest: {_names([item.name for item in weak])}.",
                    fix=f"Start with {weak[0].name}",
                    href=weak[0].href,
                    severity=severity,
                    points=line.points_open,
                    current=line.score,
                    target=line.target,
                )
            )
        return found

    def _skill_gaps(self, picture: Picture) -> list[Gap]:
        weak: list[Gap] = []
        found: list[Gap] = []
        for line in picture.lines:
            if line.key not in QUIZ_AREAS or line.weight <= 0:
                continue
            target = line.target or DEFAULT_TARGET
            measured = [item for item in line.stations if item.score is not None]
            for item in measured:
                if item.score >= target:
                    continue
                left = (item.guide or 0) - (item.solved or 0)
                why = (
                    f"Estimated at {item.score:.0%} from {item.solved} solved on other sites."
                    if item.estimated
                    else f"{item.score:.0%} from {item.results} recent results here."
                )
                if left > 0:
                    why += f" Our guide is {item.guide} problems, so about {left} to go."
                weak.append(
                    Gap(
                        key=f"skill-{item.key}",
                        area=line.key,
                        title=f"{item.name} needs work",
                        why=why,
                        fix="Prove it with a quick drill"
                        if item.estimated
                        else "Learn and practise",
                        href=item.href,
                        severity="medium",
                        points=round(100 * line.weight * (target - item.score) / len(measured), 1),
                        current=item.score,
                        target=target,
                    )
                )
            unknown = [item.name for item in line.stations if item.score is None]
            if unknown and measured:
                found.append(
                    Gap(
                        key=f"unknown-{line.key}",
                        area=line.key,
                        title=f"{len(unknown)} {line.name} "
                        f"{'skill has' if len(unknown) == 1 else 'skills have'} no result",
                        why=f"{_names(unknown, 4)}. You may be fine, but nothing shows it yet.",
                        fix="Check them",
                        href=f"/mocks?focus={line.key}",
                        severity="low",
                        points=0,
                    )
                )
        weak.sort(key=lambda gap: -gap.points)
        return weak[:WEAK_SKILL_GAPS] + found

    def _practice_gaps(self, picture: Picture) -> list[Gap]:
        found = []
        totals = picture.totals
        coding = [row for row in picture.accounts if row.provider != "github"]
        if not coding:
            found.append(
                Gap(
                    key="connect",
                    area="dsa",
                    title="Your practice on other sites is missing",
                    why="Connect LeetCode, Codeforces or another site, and problems you have "
                    "already solved will count.",
                    fix="Connect a profile",
                    href="/profiles",
                    severity="high",
                    points=0,
                )
            )
        elif totals.solved < totals.guide:
            found.append(
                Gap(
                    key="volume",
                    area="dsa",
                    title="More problems to solve",
                    why=f"{totals.solved} solved across all sites. Our guide for "
                    f"{picture.target.name} is about {totals.guide}.",
                    fix="Open the problem sheet",
                    href="/sheet",
                    severity="medium" if totals.solved < totals.guide / 2 else "low",
                    points=0,
                    current=totals.solved,
                    target=totals.guide,
                    unit="problems",
                )
            )
        graded = totals.easy + totals.medium + totals.hard
        if graded >= 30 and totals.easy > graded * 0.6:
            found.append(
                Gap(
                    key="difficulty",
                    area="dsa",
                    title="Mostly easy problems",
                    why=f"{totals.easy / graded:.0%} of what you solved is easy. Coding rounds "
                    "mostly use medium problems.",
                    fix="Pick a medium problem",
                    href="/sheet?difficulty=medium",
                    severity="medium",
                    points=0,
                )
            )
        guides = CONTEST_GUIDE.get(picture.target.slug, {})
        rated = {line.provider: line for line in picture.ratings}
        reached = any(line.guide and line.rating >= line.guide for line in picture.ratings)
        behind = [line for line in picture.ratings if line.guide and line.rating < line.guide]
        if guides and not reached and coding:
            nearest = max(behind, key=lambda line: line.rating / line.guide, default=None)
            found.append(
                Gap(
                    key="contests",
                    area="dsa",
                    title="Contest rating" if nearest else "No contest rating yet",
                    why=(
                        f"{nearest.rating} on {SITE_NAMES[nearest.provider]}. {nearest.guide} "
                        "is a good goal for product company tests."
                        if nearest
                        else "Contests train you for unseen problems against a clock, which is "
                        "what online tests are."
                    ),
                    fix="See the next contests",
                    href="/contests",
                    severity="low",
                    points=0,
                    current=nearest.rating if nearest else None,
                    target=nearest.guide if nearest else None,
                    unit="rating",
                )
            )
        if (coding or rated or picture.activity) and totals.active_days_30 < STEADY_DAYS:
            days = totals.active_days_30
            found.append(
                Gap(
                    key="consistency",
                    area="dsa",
                    title="Practice is irregular",
                    why=f"Active on {days} of the last 30 days. Short daily sessions are "
                    "remembered better than long ones once a week.",
                    fix="Set up a study plan",
                    href="/plan",
                    severity="medium" if days < 6 else "low",
                    points=0,
                    current=days,
                    target=20,
                    unit="days",
                )
            )
        return found

    def _checklist_gaps(self, picture: Picture) -> list[Gap]:
        fixes = {
            "projects": ("Improve a project", "/projects"),
            "interview": ("Practise an answer", "/interview"),
            "profile": ("Finish your resume", "/resume"),
        }
        found = []
        for key, (fix, href) in fixes.items():
            line = picture.line(key)
            missing = [item for item in line.stations if item.state != "done"]
            if line.weight <= 0 or line.points_open <= 0 or not missing:
                continue
            verb = {
                "projects": "Still to do",
                "interview": "Not strong yet",
                "profile": "Missing",
            }[key]
            found.append(
                Gap(
                    key=f"area-{key}",
                    area=key,
                    title=f"{line.name}: {len(missing)} of {line.total} still open",
                    why=f"{verb}: {_names([item.name for item in missing], 4)}.",
                    fix=fix,
                    href=missing[0].href if key == "profile" else href,
                    severity="high" if line.is_critical or line.points_open >= 8 else "medium",
                    points=line.points_open,
                    current=line.score or 0,
                    target=line.target,
                )
            )
        return found

    def strengths(self, picture: Picture) -> list[Strength]:
        found = [
            Strength(
                title=line.name,
                detail=f"At target: {line.score:.0%} against {line.target:.0%}.",
            )
            for line in picture.lines
            if line.score is not None and line.target and line.score >= line.target
        ]
        skills = sorted(
            (
                item
                for line in picture.lines
                if line.key in QUIZ_AREAS
                for item in line.stations
                if item.state == "done"
            ),
            key=lambda item: -(item.score or 0),
        )
        found += [
            Strength(title=item.name, detail=f"{item.score:.0%} from {item.results} results.")
            for item in skills[:5]
            if not item.estimated
        ]
        found += [
            Strength(
                title=f"{SITE_NAMES[line.provider]} rating",
                detail=f"{line.rating}, at or above the {line.guide} goal.",
            )
            for line in picture.ratings
            if line.guide and line.rating >= line.guide
        ]
        if picture.totals.active_days_30 >= 20:
            found.append(
                Strength(
                    title="Steady practice",
                    detail=f"Active on {picture.totals.active_days_30} of the last 30 days.",
                )
            )
        return found[:8]

    # Pages

    def analysis(self, session: Session, user_id: UUID) -> AnalysisResponse:
        picture = self.picture(session, user_id)
        return AnalysisResponse(
            target=picture.target,
            score=picture.score,
            proven=picture.proven,
            potential=picture.potential,
            lines=picture.lines,
            gaps=self.gaps(picture),
            strengths=self.strengths(picture),
            totals=picture.totals,
            ratings=picture.ratings,
            connected=any(row.provider != "github" for row in picture.accounts),
        )

    def dashboard(self, session: Session, user_id: UUID, plan) -> DashboardResponse:
        """`plan` is the learner's plan, already brought up to date."""
        picture = self.picture(session, user_id)
        today = datetime.now(UTC).date()
        if picture.score is not None:
            scores = {line.key: line.score for line in picture.lines}
            self._repo.record_snapshot(
                session, user_id, today, picture.score, scores, picture.proven
            )
            session.commit()
        listing = self._actions.get_actions(session, user_id, limit=4, commit=True)
        applications = self._workspace.list_applications(session, user_id)
        learner = self._repo.get_profile(session, user_id)
        week_start = today - timedelta(days=today.weekday())
        return DashboardResponse(
            target=picture.target,
            score=picture.score,
            proven=picture.proven,
            potential=picture.potential,
            state=picture.state,
            lines=picture.lines,
            gaps=self.gaps(picture)[:5],
            actions=[self._action(item) for item in listing.items],
            history=[
                DashboardPoint(
                    day=row.day,
                    score=float(row.score),
                    proven=float(row.proven) if row.proven is not None else None,
                )
                for row in self._repo.list_snapshots(
                    session, user_id, today - timedelta(days=HISTORY_DAYS)
                )
            ],
            activity=picture.activity,
            totals=picture.totals,
            ratings=picture.ratings,
            week_count=sum(
                count
                for days in picture.activity.values()
                for day, count in days.items()
                if day >= week_start
            ),
            weekly_goal=learner.weekly_goal if learner else 5,
            accounts=self._workspace.list_accounts(session, user_id),
            upcoming=[
                item
                for item in applications
                if item.next_date and item.next_date >= today and item.status not in CLOSED_STATUSES
            ][:4],
            application_counts={
                status: sum(1 for item in applications if item.status == status)
                for status in APPLICATION_STATUSES
            },
            active_assessment=self._repo.active_assessment(session, user_id) is not None,
            has_plan=plan.settings is not None,
            days_left=plan.days_left,
            today=[task for task in plan.tasks if task.day == today],
            reviews_due=self._planner.due_count(session, user_id, today),
        )

    @staticmethod
    def _action(item) -> DashboardAction:
        why = item.why[0] if item.why else item.description
        if item.action_kind == PlacementActionKind.PORTFOLIO_TASK:
            why = " ".join(item.why)
        return DashboardAction(
            kind=item.action_kind.value,
            title=item.title,
            why=why,
            minutes=item.estimated_effort_minutes,
            dimension=item.target_dimension.value,
            problem_slug=item.payload.get("problem_slug"),
        )

    def companies(self, session: Session, user_id: UUID) -> CompanyListResponse:
        picture = self.picture(session, user_id)
        stations = {
            item.key: (line.key, item)
            for line in picture.lines
            if line.key in QUIZ_AREAS
            for item in line.stations
        }
        tracked = {
            row.company.strip().lower() for row in self._repo.list_applications(session, user_id)
        }
        items = []
        for company in COMPANIES:
            skills = []
            for key, weight in company["weights"].items():
                if key in stations:
                    area, station = stations[key]
                    skills.append(
                        CompanySkill(
                            key=key,
                            area=area,
                            name=station.name,
                            weight=weight,
                            score=station.score,
                            estimated=station.estimated,
                            href=station.href,
                        )
                    )
                else:
                    line = picture.line(key)
                    skills.append(
                        CompanySkill(
                            key=key,
                            area=key,
                            name=line.name,
                            weight=weight,
                            score=line.score,
                            href=f"/{key}",
                        )
                    )
            total = sum(item.weight for item in skills)
            fit = sum(item.weight * (item.score or 0) for item in skills) / total
            items.append(
                CompanyFit(
                    slug=company["slug"],
                    name=company["name"],
                    kind=company["kind"],
                    summary=company["summary"],
                    fit=round(100 * fit),
                    measured=sum(item.score is not None for item in skills),
                    total=len(skills),
                    rounds=[CompanyRound(**item) for item in company["rounds"]],
                    skills=sorted(skills, key=lambda item: (-item.weight, item.score or 0)),
                    tips=company["tips"],
                    tracked=company["name"].lower() in tracked,
                )
            )
        return CompanyListResponse(note=COMPANY_NOTE, items=items)
