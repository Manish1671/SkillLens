"""The mock interview: rules, the AI interviewer (always faked here) and what counts as proof."""

import json
from types import SimpleNamespace

import pytest
from app.core.config import settings
from app.core.services import interview_service
from app.domain.interview_coach import Feedback, interview_score, review_by_rules
from app.domain.workspace import answer_rating, proven_share
from app.models.workspace import InterviewAnswer, InterviewSession
from app.services.interview_ai import CoachReview, InterviewAI
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session
from tests.test_attempt_api import register_and_login

GOOD = (
    "First I spoke to the two people who disagreed, because each had a fair point. Then I wrote "
    "both options down with the cost of each, and as a result we picked the cheaper one. I built "
    "it in 3 days and 40 students used it that week, so in the end nobody minded whose idea it was."
)


def test_rules_only_judge_what_a_rule_can_see() -> None:
    good = review_by_rules("hr", GOOD, 30, spoken=True)
    assert good.ratings is None and good.score is None
    assert any("number" in line for line in good.strengths)
    short = review_by_rules("technical", "It is a basically fast thing.", 5, spoken=False)
    assert "6 words" in short.improve[0]
    team = review_by_rules(
        "project", "We built it. We tested it. Our users liked it. " * 6, 0, spoken=False
    )
    assert any("we" in line and "yours" in line for line in team.improve)
    assert review_by_rules("hr", GOOD, 15, spoken=True).improve[0].startswith("You spoke fast")


def test_ratings_and_proof() -> None:
    assert answer_rating(5, None) == 3.5 and answer_rating(2, None) == 2
    assert answer_rating(5, 2.0) == 2.0 and answer_rating(None, None) is None
    assert proven_share([]) == 0 and proven_share([(3, True), (1, False)]) == 0.75
    assert interview_score([{"feedback": {"score": None}}, {}]) is None
    assert interview_score([{"feedback": {"score": 4}}, {"feedback": {"score": 3}}]) == 3.5


def _answer(client: TestClient, session: dict, text: str = GOOD):
    turn = len(session["turns"]) - 1
    return client.post("/api/me/coach/answer", json={"turn": turn, "answer": text, "seconds": 60})


def test_interview_without_ai_runs_to_the_end(
    seeded_client: TestClient, db_session: Session
) -> None:
    register_and_login(seeded_client, "coach@example.com")
    body = seeded_client.post("/api/me/coach", json={"topic": "hr", "use_ai": True}).json()
    # There is no key, so nothing can be sent anywhere.
    assert body["use_ai"] is False and body["questions"] == 5
    again = seeded_client.post("/api/me/coach", json={"topic": "design"}).json()
    assert again["id"] == body["id"]

    stale = seeded_client.post("/api/me/coach/answer", json={"turn": 3, "answer": "x"})
    assert stale.json()["code"] == "turn_closed"
    assert seeded_client.post("/api/me/coach/finish").json()["code"] == "nothing_answered"

    steps = 0
    while body["status"] == "active":
        body = _answer(seeded_client, body).json()
        steps += 1
    assert steps == 10  # Five questions, each with one follow-up.
    assert [turn["kind"] for turn in body["turns"][:2]] == ["main", "follow_up"]
    follow_ups = [turn["question"] for turn in body["turns"] if turn["kind"] == "follow_up"]
    assert len(set(follow_ups)) >= 4
    assert body["score"] is None
    assert all(turn["feedback"]["source"] == "rules" for turn in body["turns"])
    rows = db_session.scalars(select(InterviewAnswer)).all()
    assert len(rows) == 5 and all(row.coach_score is None and row.answer_text for row in rows)
    overview = seeded_client.get("/api/me/coach").json()
    assert overview["active"] is None and overview["latest"]["id"] == body["id"]


class FakeAI(InterviewAI):
    def __init__(self, replies: list[Feedback | None]) -> None:
        super().__init__()
        self.replies, self.seen = replies, []

    @property
    def available(self) -> bool:
        return True

    def review(self, exchange: dict) -> Feedback | None:
        self.seen.append(exchange)
        return self.replies.pop(0)


def _rated(score: int, follow_up: str | None = None) -> Feedback:
    ratings = dict.fromkeys(("content", "structure", "clarity"), score)
    return Feedback(source="ai", improve=["Be specific."], follow_up=follow_up, ratings=ratings)


def test_ai_follows_up_scores_and_counts_as_proof(
    seeded_client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    register_and_login(seeded_client, "coach-ai@example.com")
    seeded_client.put("/api/me/target", json={"profile_slug": "service-based-sde"})
    project = seeded_client.post(
        "/api/me/projects",
        json={"name": "Hostel mess app", "summary": "Meal polls", "tech": ["React"], "checks": []},
    ).json()
    replies = [_rated(4, "Why React?"), _rated(5, "And why not Vue?"), _rated(3, "Third?")]
    fake = FakeAI([*replies, None, _rated(4), _rated(4)])
    monkeypatch.setattr(interview_service, "_ai", fake)
    body = seeded_client.post(
        "/api/me/coach", json={"topic": "project", "project_id": project["id"], "use_ai": True}
    ).json()
    assert body["turns"][0]["question"].startswith("About Hostel mess app: ")

    body = _answer(seeded_client, body).json()
    assert body["turns"][1]["question"] == "Why React?"
    body = _answer(seeded_client, body).json()
    assert body["turns"][2]["question"] == "And why not Vue?"
    # Two follow-ups are the limit, whatever the model suggests.
    body = _answer(seeded_client, body).json()
    assert body["turns"][3]["kind"] == "main" and body["turns"][3]["question"] != "Third?"
    assert fake.seen[2]["follow_up_wanted"] is False

    sent = json.dumps(fake.seen)
    assert "Meal polls" in sent and "coach-ai@example.com" not in sent
    assert set(fake.seen[0]) == {
        "topic", "question", "what_a_good_answer_shows", "answer", "spoken",
        "follow_up_wanted", "earlier_in_this_question", "project",
    }  # fmt: skip
    # No reply from the model: the rules take over and say so.
    body = _answer(seeded_client, body).json()
    assert body["turns"][3]["feedback"]["source"] == "rules"
    assert "did not reply" in body["turns"][3]["feedback"]["notice"]

    done = seeded_client.post("/api/me/coach/finish").json()
    assert done["status"] == "completed" and done["score"] == 4.0
    line = next(
        item
        for item in seeded_client.get("/api/me/dashboard").json()["lines"]
        if item["key"] == "interview"
    )
    assert line["done"] == 0  # One rated answer is not enough for a score yet.
    scores = db_session.scalars(select(InterviewAnswer.coach_score)).all()
    assert [float(score) for score in scores if score is not None] == [4.0]


def test_daily_limit_falls_back_to_the_rules(
    seeded_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    register_and_login(seeded_client, "coach-limit@example.com")
    monkeypatch.setattr(interview_service, "_ai", FakeAI([_rated(4)]))
    monkeypatch.setattr(settings, "ai_daily_per_learner", 1)
    body = seeded_client.post("/api/me/coach", json={"topic": "hr", "use_ai": True}).json()
    body = _answer(seeded_client, body).json()
    assert body["turns"][0]["feedback"]["source"] == "ai"
    body = _answer(seeded_client, body).json()
    assert "used up" in body["turns"][1]["feedback"]["notice"]
    assert seeded_client.get("/api/me/coach").json()["ai_left"] == 0


def test_an_answer_is_only_read_once(
    seeded_client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    register_and_login(seeded_client, "coach-twice@example.com")
    body = seeded_client.post("/api/me/coach", json={"topic": "hr"}).json()
    row = db_session.scalar(select(InterviewSession))
    row.turns = [{**row.turns[0], "reading_since": "2999-01-01T00:00:00+00:00"}]
    db_session.flush()
    assert _answer(seeded_client, body).json()["code"] == "answer_in_progress"
    assert seeded_client.delete("/api/me/coach").status_code == 204
    assert _answer(seeded_client, body).json()["code"] == "no_active_interview"


def _reply(stop_reason: str = "end_turn", **changes: object) -> SimpleNamespace:
    review = CoachReview(
        content=4, structure=3, clarity=5, strengths=["a", " ", "b", "c"], improve=["d"],
        better="e", follow_up=" ",
    )  # fmt: skip
    return SimpleNamespace(stop_reason=stop_reason, parsed_output=review, **changes)


def test_ai_client_request_and_failures(monkeypatch: pytest.MonkeyPatch) -> None:
    """The client is a stand-in: no test ever calls the real, paid service."""
    calls: list[dict] = []
    outcome: list = [_reply()]

    def parse(**kwargs):
        calls.append(kwargs)
        if isinstance(outcome[0], Exception):
            raise outcome[0]
        return outcome[0]

    ai = InterviewAI()
    fake = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(parse=parse)))
    monkeypatch.setattr(ai, "_client", fake)
    feedback = ai.review({"answer": "नमस्ते"})
    assert feedback.score == 4.0 and feedback.strengths == ["a", "b"]
    assert feedback.follow_up is None
    assert calls[0]["model"] == "claude-opus-5-6" and "thinking" not in calls[0]
    assert "नमस्ते" in calls[0]["messages"][0]["content"]

    for bad in (_reply("refusal"), _reply("max_tokens"), ValueError("cut off")):
        outcome[0] = bad
        assert ai.review({}) is None
