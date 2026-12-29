from datetime import UTC, datetime, timedelta

import httpx
import pytest
from app.core.enums import DimensionStatus
from app.domain.workspace import (
    PROJECT_CHECKS,
    RESUME_CHECKS,
    interview_dimension,
    placement_score,
    profile_dimension,
    projects_dimension,
)
from app.models.workspace import ConnectedAccount
from app.seed.readiness_data import TARGET_PROFILES
from app.services import profile_sync
from app.services.profile_sync import ProfileSyncError, clean_handle
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session
from tests.test_attempt_api import register_and_login

ALL_PROJECT_CHECKS = [key for key, _ in PROJECT_CHECKS]


# Scoring


def test_projects_need_two_for_full_marks() -> None:
    assert projects_dimension([]).status == DimensionStatus.NOT_ASSESSED
    assert projects_dimension([]).score is None
    assert projects_dimension([ALL_PROJECT_CHECKS]).score == 0.5
    assert projects_dimension([ALL_PROJECT_CHECKS, ALL_PROJECT_CHECKS, []]).score == 1


def test_interview_needs_three_answers_before_scoring() -> None:
    assert interview_dimension([5, 5]).score is None
    assert interview_dimension([5, 5]).status == DimensionStatus.EARLY
    assert interview_dimension([5, 5, 5]).score == 0.375
    assert interview_dimension([5] * 9).score == 1


def test_profile_counts_every_item_once() -> None:
    everything = profile_dimension(
        resume_checks=[key for key, _ in RESUME_CHECKS] * 2,
        has_resume=True,
        has_linkedin=True,
        providers={"github", "leetcode", "codeforces"},
    )
    assert everything.score == 1
    only_github = profile_dimension(
        resume_checks=["unknown"], has_resume=False, has_linkedin=False, providers={"github"}
    )
    assert only_github.score == 0.1


def test_placement_score_counts_unmeasured_areas_as_zero() -> None:
    assert placement_score([(0.5, 0.8), (0.5, None)]) == 40
    assert placement_score([]) == 0


@pytest.mark.parametrize("profile", TARGET_PROFILES, ids=lambda item: item["slug"])
def test_target_weights_add_up(profile: dict) -> None:
    assert sum(float(row["weight"]) for row in profile["requirements"]) == pytest.approx(1)


# Profile sync


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("octocat", "octocat"),
        (" @octocat ", "octocat"),
        ("https://leetcode.com/u/lee215/", "lee215"),
        ("https://github.com/octocat?tab=repositories", "octocat"),
    ],
)
def test_handles_are_cleaned(raw: str, expected: str) -> None:
    assert clean_handle(raw) == expected


@pytest.mark.parametrize("raw", ["", "..", "a b", "x%2f..", "a#b", "é", "a" * 80])
def test_unsafe_handles_are_rejected(raw: str) -> None:
    with pytest.raises(ProfileSyncError):
        clean_handle(raw)


def _client(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_github_stats_ignore_forks() -> None:
    pushed = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    repo = {"html_url": "https://github.com/a/b", "pushed_at": pushed, "language": "Python"}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/repos"):
            return httpx.Response(
                200,
                json=[
                    {**repo, "name": "mine", "stargazers_count": 4},
                    {**repo, "name": "copy", "stargazers_count": 900, "fork": True},
                ],
            )
        if request.url.path.endswith("/events/public"):
            return httpx.Response(200, json=[{"created_at": pushed}, {"created_at": pushed}])
        return httpx.Response(200, json={"login": "Asha", "public_repos": 2, "followers": 3})

    stats = profile_sync._github(_client(handler), "asha")
    assert stats["handle"] == "Asha"
    assert stats["stars"] == 4
    assert stats["active_repos_90d"] == 1
    assert stats["activity"] == {pushed[:10]: 2}
    assert [item["name"] for item in stats["top_repos"]] == ["mine"]


def test_github_limit_is_reported_plainly() -> None:
    with pytest.raises(ProfileSyncError) as error:
        profile_sync._github(_client(lambda _request: httpx.Response(403)), "asha")
    assert error.value.status_code == 503


def test_leetcode_without_contests_has_no_rating() -> None:
    body = {
        "data": {
            "matchedUser": {
                "username": "asha",
                "profile": {"ranking": 1},
                "submitStatsGlobal": {
                    "acSubmissionNum": [
                        {"difficulty": "All", "count": 12},
                        {"difficulty": "Hard", "count": 2},
                    ]
                },
                "userCalendar": None,
            },
            "userContestRanking": None,
        }
    }
    stats = profile_sync._leetcode(_client(lambda _r: httpx.Response(200, json=body)), "asha")
    assert (stats["solved"], stats["hard"], stats["rating"]) == (12, 2, None)


def test_unknown_profiles_are_reported() -> None:
    missing = {"data": {"matchedUser": None}}
    with pytest.raises(ProfileSyncError) as error:
        profile_sync._leetcode(_client(lambda _r: httpx.Response(200, json=missing)), "nobody")
    assert error.value.status_code == 404
    with pytest.raises(ProfileSyncError) as error:
        profile_sync._codeforces(_client(lambda _r: httpx.Response(400)), "nobody")
    assert error.value.status_code == 404


def test_connect_refresh_and_disconnect(
    seeded_client: TestClient, db_session: Session, monkeypatch
) -> None:
    register_and_login(seeded_client, "connect@example.com")
    calls: list[str] = []

    def fake(_client, handle: str) -> dict:
        calls.append(handle)
        return {"handle": handle.title(), "rating": 1500 + len(calls), "max_rating": 1600}

    monkeypatch.setitem(profile_sync.FETCHERS, "codeforces", fake)
    created = seeded_client.put("/api/me/accounts/codeforces", json={"handle": "asha"})
    assert created.status_code == 200
    assert created.json()["handle"] == "Asha"
    assert created.json()["url"] == "https://codeforces.com/profile/Asha"

    # A refresh inside ten minutes reuses what we have.
    seeded_client.post("/api/me/accounts/codeforces/refresh")
    assert len(calls) == 1
    row = db_session.scalar(select(ConnectedAccount))
    row.synced_at = datetime.now(UTC) - timedelta(hours=1)
    db_session.flush()
    refreshed = seeded_client.post("/api/me/accounts/codeforces/refresh").json()
    assert refreshed["stats"]["rating"] == 1502

    assert seeded_client.delete("/api/me/accounts/codeforces").status_code == 204
    assert seeded_client.get("/api/me/accounts").json() == []


def test_typed_numbers_are_used_only_when_a_site_is_down(
    seeded_client: TestClient, monkeypatch
) -> None:
    register_and_login(seeded_client, "manual@example.com")

    def down(_client, _handle: str) -> dict:
        raise httpx.ConnectError("down")

    monkeypatch.setitem(profile_sync.FETCHERS, "codechef", down)
    url = "/api/me/accounts/codechef"
    assert seeded_client.put(url, json={"handle": "asha"}).status_code == 502
    body = seeded_client.put(url, json={"handle": "asha", "rating": 1720}).json()
    assert body["is_live"] is False
    assert body["stats"]["rating"] == 1720

    def missing(_client, handle: str) -> dict:
        raise profile_sync._not_found("CodeChef", handle)

    monkeypatch.setitem(profile_sync.FETCHERS, "codechef", missing)
    assert seeded_client.put(url, json={"handle": "nobody", "rating": 9}).status_code == 404
    bad = seeded_client.put("/api/me/accounts/myspace", json={"handle": "asha"})
    assert bad.status_code == 422


# Workspace


@pytest.mark.parametrize(
    "path",
    ["dashboard", "profile", "accounts", "projects", "interview", "applications", "assessment"],
)
def test_workspace_requires_sign_in(seeded_client: TestClient, path: str) -> None:
    assert seeded_client.get(f"/api/me/{path}").status_code == 401


def test_profile_saves_and_filters_checks(seeded_client: TestClient) -> None:
    register_and_login(seeded_client, "profile@example.com")
    empty = seeded_client.get("/api/me/profile").json()
    assert empty["college"] == "" and len(empty["resume_check_options"]) == len(RESUME_CHECKS)
    saved = seeded_client.put(
        "/api/me/profile",
        json={"college": "NIT", "graduation_year": 2027, "resume_checks": ["proofread", "fake"]},
    )
    assert saved.status_code == 200
    assert saved.json()["resume_checks"] == ["proofread"]
    assert seeded_client.get("/api/me/profile").json()["graduation_year"] == 2027


@pytest.mark.parametrize(
    ("path", "payload"),
    [
        ("profile", {"linkedin_url": "javascript:alert(1)"}),
        ("profile", {"resume_url": "data:text/html,x"}),
    ],
)
def test_unsafe_links_are_rejected(seeded_client: TestClient, path: str, payload: dict) -> None:
    register_and_login(seeded_client, "links@example.com")
    assert seeded_client.put(f"/api/me/{path}", json=payload).status_code == 422
    project = {"name": "X", "repo_url": "javascript:alert(1)"}
    assert seeded_client.post("/api/me/projects", json=project).status_code == 422


def test_projects_and_applications_belong_to_one_learner(seeded_client: TestClient) -> None:
    register_and_login(seeded_client, "owner@example.com")
    project = seeded_client.post(
        "/api/me/projects", json={"name": "Mess Menu", "checks": ["readme", "deployed"]}
    )
    assert project.status_code == 201
    assert project.json()["score"] == 0.25
    application = seeded_client.post(
        "/api/me/applications", json={"company": "Acme", "role": "SDE", "status": "applied"}
    ).json()

    register_and_login(seeded_client, "other@example.com")
    for path, body in (
        (f"projects/{project.json()['id']}", {"name": "Taken"}),
        (f"applications/{application['id']}", {"company": "X", "role": "Y"}),
    ):
        assert seeded_client.put(f"/api/me/{path}", json=body).status_code == 404
        assert seeded_client.delete(f"/api/me/{path}").status_code == 404
    assert seeded_client.get("/api/me/projects").json()["items"] == []

    seeded_client.post(
        "/api/auth/login", json={"email": "owner@example.com", "password": "password123"}
    )
    moved = seeded_client.put(
        f"/api/me/applications/{application['id']}",
        json={"company": "Acme", "role": "SDE", "status": "interview"},
    )
    assert moved.json()["status"] == "interview"
    assert seeded_client.delete(f"/api/me/projects/{project.json()['id']}").status_code == 204


def test_blank_names_and_unknown_statuses_are_rejected(seeded_client: TestClient) -> None:
    register_and_login(seeded_client, "blank@example.com")
    assert seeded_client.post("/api/me/projects", json={"name": "   "}).status_code == 422
    bad = {"company": "A", "role": "B", "status": "ghosted"}
    assert seeded_client.post("/api/me/applications", json=bad).status_code == 422


def test_interview_answers_keep_drafts_and_ratings(seeded_client: TestClient) -> None:
    register_and_login(seeded_client, "interview@example.com")
    url = "/api/me/interview/tell-me-about-yourself"
    seeded_client.put(url, json={"answer_text": "Draft"})
    rated = seeded_client.put(url, json={"answer_text": "Better", "rating": 4}).json()
    assert (rated["rating"], rated["practice_count"]) == (4, 1)
    edited = seeded_client.put(url, json={"answer_text": "Best"}).json()
    assert (edited["rating"], edited["practice_count"]) == (4, 1)
    assert seeded_client.put("/api/me/interview/nope", json={}).status_code == 404


def test_dashboard_reflects_the_workspace(seeded_client: TestClient) -> None:
    register_and_login(seeded_client, "dash@example.com")
    before = seeded_client.get("/api/me/dashboard").json()
    assert before["target"] is None and before["score"] is None

    seeded_client.put("/api/me/target", json={"profile_slug": "startup-fullstack"})
    start = seeded_client.get("/api/me/dashboard").json()
    assert start["score"] == 0
    assert "portfolio_task" in {item["kind"] for item in start["actions"]}

    for name in ("One", "Two"):
        seeded_client.post("/api/me/projects", json={"name": name, "checks": ALL_PROJECT_CHECKS})
    soon = (datetime.now(UTC).date() + timedelta(days=3)).isoformat()
    seeded_client.post(
        "/api/me/applications", json={"company": "Acme", "role": "SDE", "next_date": soon}
    )
    after = seeded_client.get("/api/me/dashboard").json()
    projects = next(item for item in after["lines"] if item["key"] == "projects")
    assert projects["score"] == 1 and projects["self_reported"] is True
    assert after["score"] == 35.0
    assert after["potential"] > after["score"]
    assert [item["company"] for item in after["upcoming"]] == ["Acme"]
    # The chart keeps one point per day, always the latest.
    assert [item["score"] for item in after["history"]] == [35.0]
