"""Password reset, verified email, deletion, reports, reminders and batches."""

from datetime import UTC, date, datetime, timedelta

import pytest
from app.api.routers import auth
from app.core.config import settings
from app.core.rate_limit import FailureLimiter
from app.core.services import cohort_service
from app.models.user import User
from app.models.workspace import JobApplication, LearnerProfile, RatingSnapshot
from app.services import report_service
from app.services.email_service import Message, reset_message, unsubscribe_link, verify_message
from app.tools.calibration import clear_rates
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from tests.test_attempt_api import register_and_login

PASSWORD = "password123"
NOTHING = {"checked": 0, "weekly": 0, "reminders": 0, "failed": 0}


@pytest.fixture
def outbox(monkeypatch: pytest.MonkeyPatch) -> list[Message]:
    """Email switched on, with every message caught here instead of being sent."""
    sent: list[Message] = []

    def catch(message: Message) -> bool:
        sent.append(message)
        return True

    monkeypatch.setattr(settings, "email_from", "SkillLens <hello@example.com>")
    monkeypatch.setattr(settings, "brevo_api_key", "test-key")
    monkeypatch.setattr(settings, "public_url", "https://skills.example.com/")
    monkeypatch.setattr(auth, "send_email", catch)
    monkeypatch.setattr(report_service, "send_email", catch)
    monkeypatch.setattr(auth, "mail_limiter", FailureLimiter(limit=5, window=3600))
    return sent


def _user(db: Session, email: str) -> User:
    return db.scalar(select(User).where(User.email == email))


def _token(link: str) -> str:
    return link.split("#")[1]


def test_forgot_password_says_the_same_to_everyone(
    seeded_client: TestClient, outbox: list[Message]
) -> None:
    assert seeded_client.get("/api/auth/options").json() == {"email": True, "ai": False}
    register_and_login(seeded_client, "forgot@example.com")
    outbox.clear()
    known = seeded_client.post("/api/auth/forgot", json={"email": "Forgot@example.com"})
    unknown = seeded_client.post("/api/auth/forgot", json={"email": "nobody@example.com"})
    assert known.status_code == unknown.status_code == 200 and known.json() == unknown.json()
    assert [message.to for message in outbox] == ["forgot@example.com"]
    assert outbox[0].link.startswith("https://skills.example.com/reset#")
    for _ in range(5):
        last = seeded_client.post("/api/auth/forgot", json={"email": "nobody@example.com"})
    assert last.status_code == 429


def test_email_is_off_until_it_is_set_up(seeded_client: TestClient) -> None:
    reply = seeded_client.post("/api/auth/forgot", json={"email": "a@example.com"})
    assert reply.json()["code"] == "email_disabled"


def test_reset_link_works_once_and_signs_out_other_devices(
    seeded_client: TestClient, db_session: Session, outbox: list[Message]
) -> None:
    register_and_login(seeded_client, "reset@example.com")
    old_cookies = dict(seeded_client.cookies)
    token = _token(reset_message(_user(db_session, "reset@example.com")).link)
    body = {"token": token, "password": "a-new-password"}
    # A link for one purpose is no good for another.
    assert seeded_client.post("/api/auth/verify", json={"token": token}).status_code == 400
    assert seeded_client.post("/api/auth/reset", json=body).json()["email_verified"] is True
    assert seeded_client.post("/api/auth/reset", json=body).json()["code"] == "invalid_link"
    assert seeded_client.get("/api/auth/me").status_code == 200

    seeded_client.cookies.clear()
    seeded_client.cookies.update(old_cookies)
    assert seeded_client.get("/api/auth/me").status_code == 401
    assert seeded_client.post("/api/auth/refresh").status_code == 401
    login = {"email": "reset@example.com", "password": "a-new-password"}
    assert seeded_client.post("/api/auth/login", json=login).status_code == 200


def test_verify_change_password_and_limits(
    seeded_client: TestClient, db_session: Session, outbox: list[Message]
) -> None:
    register_and_login(seeded_client, "verify@example.com")
    assert outbox[0].subject.startswith("Confirm your email")
    assert seeded_client.get("/api/auth/me").json()["email_verified"] is False
    token = _token(verify_message(_user(db_session, "verify@example.com")).link)
    assert seeded_client.post("/api/auth/verify", json={"token": token}).status_code == 200
    assert seeded_client.get("/api/auth/me").json()["email_verified"] is True

    wrong = {"current_password": "nope", "password": "another-password"}
    assert seeded_client.put("/api/auth/password", json=wrong).json()["code"] == "wrong_password"
    right = {**wrong, "current_password": PASSWORD}
    assert seeded_client.put("/api/auth/password", json=right).status_code == 200
    assert seeded_client.get("/api/auth/me").status_code == 200


def test_deleting_an_account_removes_everything(
    seeded_client: TestClient, db_session: Session
) -> None:
    register_and_login(seeded_client, "gone@example.com")
    user_id = _user(db_session, "gone@example.com").id
    seeded_client.put("/api/me/target", json={"profile_slug": "service-based-sde"})
    test = seeded_client.post("/api/me/assessment", json={"focus": "aptitude"}).json()
    for question in test["questions"]:
        answer = {"slug": question["slug"], "option": "a"}
        seeded_client.put("/api/me/assessment/answer", json=answer)
    seeded_client.post("/api/me/assessment/finish")
    seeded_client.get("/api/me/dashboard")
    seeded_client.post("/api/me/cohorts", json={"name": "Mine"})

    refused = seeded_client.post("/api/auth/delete-account", json={"password": "wrong"})
    assert refused.status_code == 400
    done = seeded_client.post("/api/auth/delete-account", json={"password": PASSWORD})
    assert done.status_code == 204
    assert db_session.scalar(select(func.count()).select_from(User).where(User.id == user_id)) == 0
    login = {"email": "gone@example.com", "password": PASSWORD}
    assert seeded_client.post("/api/auth/login", json=login).status_code == 401


def test_the_shared_sample_account_cannot_be_changed(
    seeded_client: TestClient, db_session: Session
) -> None:
    register_and_login(seeded_client, "sample@example.com")
    _user(db_session, "sample@example.com").email = "demo@skilllens.local"
    db_session.flush()
    reply = seeded_client.post("/api/auth/delete-account", json={"password": PASSWORD})
    assert reply.json()["code"] == "demo_account"


def test_digest_writes_only_to_people_who_asked(
    seeded_client: TestClient,
    db_session: Session,
    outbox: list[Message],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    register_and_login(seeded_client, "weekly@example.com")
    seeded_client.put("/api/me/target", json={"profile_slug": "service-based-sde"})
    chosen = seeded_client.put(
        "/api/me/notifications", json={"weekly_email": True, "reminder_email": True}
    ).json()
    assert chosen["weekly_email"] and chosen["reminder_email"]
    # Saving the rest of the profile leaves this choice alone.
    assert seeded_client.put("/api/me/profile", json={"college": "X"}).json()["weekly_email"]
    outbox.clear()

    def run(secret: str = "a-long-jobs-secret"):
        return seeded_client.post("/api/jobs/digest", headers={"X-Jobs-Secret": secret})

    assert run().status_code == 404  # No secret is set on the server.
    monkeypatch.setattr(settings, "jobs_secret", "a-long-jobs-secret")
    assert run("wrong").status_code == 404
    assert run().json() == NOTHING  # Not verified yet.

    user = _user(db_session, "weekly@example.com")
    user.email_verified_at = datetime.now(UTC)
    db_session.flush()
    assert run().json()["weekly"] == 1
    assert "Active on 0 of 7 days" in outbox[0].text and "/unsubscribe#" in outbox[0].text
    assert run().json() == {**NOTHING, "checked": 1, "reminders": 1}
    assert run().json() == NOTHING

    token = _token(unsubscribe_link(user))
    assert seeded_client.post("/api/auth/unsubscribe", json={"token": token}).status_code == 200
    profile = db_session.scalar(select(LearnerProfile).execution_options(populate_existing=True))
    assert not profile.weekly_email and not profile.reminder_email


def test_message_html_escapes_names() -> None:
    message = Message("a@b.c", "Hi", ["<b>Bob</b>"], "Go", "https://x.example/#t")
    assert "<b>Bob" not in message.html and "&lt;b&gt;Bob" in message.html


def test_weekly_report_and_round_outcomes(seeded_client: TestClient, db_session: Session) -> None:
    register_and_login(seeded_client, "rounds@example.com")
    report = seeded_client.get("/api/me/report").json()
    assert report["score"] is None and report["tests"] == []
    user = _user(db_session, "rounds@example.com")
    today = datetime.now(UTC).date()
    db_session.add(RatingSnapshot(user_id=user.id, day=today, score=42, dimensions={}))
    db_session.flush()

    fields = {"company": "TCS", "role": "Engineer", "status": "test"}
    first = {"id": "r1", "name": "Online test", "result": "waiting", "day": today.isoformat()}
    made = seeded_client.post("/api/me/applications", json={**fields, "rounds": [first]}).json()
    assert made["rounds"][0]["score"] == 42
    db_session.scalar(select(RatingSnapshot)).score = 90
    db_session.flush()
    # A made-up score is ignored, and the first one is kept.
    changed = {**first, "result": "cleared", "score": 100}
    later = {"id": "r2", "name": "Technical", "result": "rejected"}
    saved = seeded_client.put(
        f"/api/me/applications/{made['id']}", json={**fields, "rounds": [changed, later]}
    ).json()
    assert [(item["result"], item["score"]) for item in saved["rounds"]] == [
        ("cleared", 42),
        ("rejected", 90),
    ]
    rounds = [item for row in db_session.scalars(select(JobApplication.rounds)) for item in row]
    assert clear_rates(rounds) == {40: (1, 1), 80: (0, 1)}
    assert clear_rates([{"score": 100, "result": "cleared"}, {"score": None}]) == {80: (1, 1)}


def test_batch_shows_only_what_was_promised(
    seeded_client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cohort_service, "_guesses", FailureLimiter(limit=2))
    register_and_login(seeded_client, "officer@example.com")
    batch = seeded_client.post(
        "/api/me/cohorts", json={"name": "CSE 2027", "college": "ABC"}
    ).json()
    own = seeded_client.post("/api/me/cohorts/join", json={"code": batch["join_code"]})
    assert own.json()["code"] == "own_batch"

    register_and_login(seeded_client, "student@example.com")
    student = _user(db_session, "student@example.com")
    for day, score in ((date(2026, 1, 1), 20), (date(2026, 1, 9), 55)):
        db_session.add(
            RatingSnapshot(user_id=student.id, day=day, score=score, dimensions={"dsa": 0.5})
        )
    db_session.flush()
    code = batch["join_code"].lower()
    preview = seeded_client.post("/api/me/cohorts/preview", json={"code": code}).json()
    assert preview["name"] == "CSE 2027" and preview["owner_name"]
    join = {"code": f"{code[:4]}-{code[4:]}", "roll_number": "21CS01"}
    for _ in range(2):  # Joining twice changes nothing.
        joined = seeded_client.post("/api/me/cohorts/join", json=join).json()["joined"]
        assert len(joined) == 1
    assert seeded_client.get(f"/api/me/cohorts/{batch['id']}").status_code == 404
    for expected in (404, 404, 429):
        guess = seeded_client.post("/api/me/cohorts/preview", json={"code": "WRONG123"})
        assert guess.status_code == expected

    login = {"email": "officer@example.com", "password": PASSWORD}
    seeded_client.post("/api/auth/login", json=login)
    report = seeded_client.get(f"/api/me/cohorts/{batch['id']}")
    row = report.json()["rows"][0]
    assert (row["score"], row["as_of"], row["roll_number"]) == (55, "2026-01-09", "21CS01")
    assert set(row) == {
        "id", "name", "roll_number", "score", "proven", "areas", "as_of", "last_practice", "tests",
    }  # fmt: skip
    assert "student@example.com" not in report.text

    login["email"] = "student@example.com"
    seeded_client.post("/api/auth/login", json=login)
    left = seeded_client.delete(f"/api/me/cohorts/{batch['id']}/membership")
    assert left.status_code == 204
    assert seeded_client.get("/api/me/cohorts").json()["joined"] == []


def test_links_expire(db_session: Session, seeded_client: TestClient) -> None:
    from app.core.security import create_link_token

    register_and_login(seeded_client, "late@example.com")
    user = _user(db_session, "late@example.com")
    token = create_link_token(user.id, "reset", timedelta(seconds=-1), user.password_hash)
    body = {"token": token, "password": "a-new-password"}
    assert seeded_client.post("/api/auth/reset", json=body).json()["code"] == "invalid_link"
