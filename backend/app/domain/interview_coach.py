"""Rules for a mock interview: how long, what to ask next, and feedback without an AI.

The rules only judge what a rule can see: length, pace, fillers, structure. They never score
what was said, so they give no rating and never count as proof.
"""

import re
from collections.abc import Collection
from dataclasses import dataclass, field

TOPICS = ("mixed", "hr", "project", "technical", "design")
MIXED = ("hr", "project", "technical", "hr", "technical")
QUESTIONS = 5
PROJECT_QUESTIONS = 3
MAX_RATING = 5

SHORT_WORDS, LONG_WORDS = 45, 320
SLOW_WPM, FAST_WPM = 95, 175
FILLERS = ("um", "uh", "basically", "actually", "you know", "kind of", "sort of", "i mean")
SIGNPOSTS = (
    "first", "then", "because", "so that", "as a result", "finally", "for example", "in the end",
)  # fmt: skip
RESULTS = (
    "result", "improved", "reduced", "increased", "learned", "learnt", "worked", "in the end",
    "saved", "faster", "users",
)  # fmt: skip


@dataclass(frozen=True)
class Feedback:
    """What the learner sees after an answer. `ratings` only come from the AI interviewer."""

    source: str
    strengths: list[str] = field(default_factory=list)
    improve: list[str] = field(default_factory=list)
    better: str = ""
    follow_up: str | None = None
    ratings: dict[str, int] | None = None

    @property
    def score(self) -> float | None:
        if not self.ratings:
            return None
        return round(sum(self.ratings.values()) / len(self.ratings), 2)


def follow_up_limit(topic: str) -> int:
    """Projects get dug into, as they do in a real interview."""
    return 2 if topic == "project" else 1


def _count(text: str, phrases: tuple[str, ...]) -> int:
    return sum(len(re.findall(rf"\b{re.escape(phrase)}\b", text)) for phrase in phrases)


def review_by_rules(
    category: str,
    answer: str,
    seconds: int,
    *,
    spoken: bool,
    asked: Collection[str] = (),
) -> Feedback:
    text = answer.lower()
    words = re.findall(r"[\w'’]+", text)
    count = len(words)
    good: list[str] = []
    fix: list[str] = []
    personal = category in {"hr", "project"}

    if count < SHORT_WORDS:
        fix.append(f"Only about {count} words. Aim for one to two minutes: point, example, result.")
    elif count > LONG_WORDS:
        fix.append(f"About {count} words is long. Give the main point first and cut one detail.")
    else:
        good.append("A good length: enough detail without losing the listener.")

    if spoken and seconds >= 15 and count >= SHORT_WORDS:
        pace = round(count * 60 / seconds)
        if pace > FAST_WPM:
            fix.append(f"You spoke fast, about {pace} words a minute. Pause after each point.")
        elif pace < SLOW_WPM:
            fix.append(f"You spoke slowly, about {pace} words a minute. Rehearse the opening line.")
        else:
            good.append(f"A comfortable pace, about {pace} words a minute.")

    fillers = _count(text, FILLERS)
    if fillers >= 3 and fillers / max(count, 1) > 0.02:
        fix.append(
            f"{fillers} filler words such as “basically” or “um”. A short silence is better."
        )

    if _count(text, SIGNPOSTS) >= 2:
        good.append("Easy to follow: you marked the steps as you went.")
    elif count >= SHORT_WORDS:
        fix.append("Signpost it: “first”, “then”, “as a result”. It helps them follow you.")

    has_number = bool(re.search(r"\d", text))
    if personal:
        if has_number:
            good.append("You gave a number, which makes the claim believable.")
        else:
            fix.append("Add one number: users, time saved, marks, team size.")
        mine, ours = _count(text, ("i", "my")), _count(text, ("we", "our"))
        if ours > mine and ours >= 3:
            fix.append("You said “we” more than “I”. Say which part was yours.")
    elif "example" in text or "for instance" in text or "suppose" in text:
        good.append("You used an example, which shows you understand it.")
    else:
        fix.append("Give one example. It proves you understand more than the definition.")

    return Feedback(
        source="rules",
        # What they said matters more than how long it took, so the last ones come first.
        strengths=good[::-1][:3],
        improve=fix[:3],
        follow_up=_follow_up(category, text, asked),
    )


GENERAL_FOLLOW_UPS = {
    "hr": (
        "What would you do differently if it happened again?",
        "What did you learn about yourself from that?",
        "What would someone who was there say about it?",
        "What was the hardest moment, and what did you do in it?",
    ),
    "project": (
        "What breaks first if ten times as many people use it?",
        "What would you change if you started again today?",
        "Which part was hardest, and how did you get past it?",
        "How did you check that it works?",
    ),
    "technical": (
        "How would you explain that to someone who has never written code?",
        "What do people most often get wrong about it?",
        "What problem would we have without it?",
        "What does it cost us: time, memory or extra work?",
        "Where have you seen it used, or where would you use it?",
    ),
    "design": (
        "What fails first when traffic grows ten times, and how would you notice?",
        "What would you leave out of the first version, and why?",
        "Which part would you test hardest?",
        "What is the weakest point in that design?",
    ),
}


def _follow_up(category: str, text: str, asked: Collection[str]) -> str:
    """Asks for what is missing first. Otherwise a general question not used yet."""
    missing = None
    if category == "hr" and not _count(text, RESULTS):
        missing = "What was the result, and how do you know?"
    if category == "project" and not _count(text, ("because", "instead", "chose", "decided")):
        missing = "Why did you choose that approach over the alternatives?"
    if category == "technical" and "example" not in text:
        missing = "Can you give me an example from something you have built or used?"
    if missing and missing not in asked:
        return missing
    general = GENERAL_FOLLOW_UPS[category]
    return next((question for question in general if question not in asked), general[0])


def interview_score(turns: list[dict]) -> float | None:
    """The average rating out of 5. An interview with no rated answer has no score."""
    scores = [
        turn["feedback"]["score"] for turn in turns if (turn.get("feedback") or {}).get("score")
    ]
    return round(sum(scores) / len(scores), 2) if scores else None
