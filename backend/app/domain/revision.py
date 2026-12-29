"""Spaced revision: come back to something just before you would forget it. Pure."""

from dataclasses import dataclass

GRADES = ("again", "hard", "good", "easy")
MIN_EASE, MAX_EASE = 1.3, 3.0
MAX_INTERVAL = 90


@dataclass(frozen=True)
class Schedule:
    interval_days: int
    ease: float
    lapsed: bool


def next_schedule(interval: int, ease: float, reviews: int, grade: str) -> Schedule:
    if grade == "again":
        return Schedule(1, max(MIN_EASE, ease - 0.2), True)
    if grade == "hard":
        ease = max(MIN_EASE, ease - 0.15)
        days = max(interval + 1, round(interval * 1.2))
    elif grade == "good":
        days = 3 if reviews == 0 else max(interval + 1, round(interval * ease))
    else:
        ease = min(MAX_EASE, ease + 0.15)
        days = 5 if reviews == 0 else max(interval + 2, round(interval * ease * 1.3))
    return Schedule(min(MAX_INTERVAL, days), round(ease, 2), False)
