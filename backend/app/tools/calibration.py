"""Does the score mean anything? Compare it with the real rounds learners have reported.

    python -m app.tools.calibration

Prints totals only, never a learner. If the clear rate does not rise with the score, the weights
in app/seed/readiness_data.py need another look.
"""

from collections import defaultdict

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.workspace import JobApplication

BAND = 20
ENOUGH = 20


def clear_rates(rounds: list[dict]) -> dict[int, tuple[int, int]]:
    """(cleared, finished) for each band of the score on the day the round was added."""
    bands: dict[int, list[int]] = defaultdict(lambda: [0, 0])
    for item in rounds:
        if item.get("score") is None or item.get("result") not in {"cleared", "rejected"}:
            continue
        band = min(int(item["score"]) // BAND * BAND, 100 - BAND)
        bands[band][0] += item["result"] == "cleared"
        bands[band][1] += 1
    return {band: (cleared, total) for band, (cleared, total) in sorted(bands.items())}


def main() -> None:
    with SessionLocal() as session:
        rows = session.scalars(select(JobApplication.rounds)).all()
    rates = clear_rates([item for row in rows for item in row])
    if not rates:
        print("No finished rounds have been reported yet.")
    for band, (cleared, total) in rates.items():
        warning = "" if total >= ENOUGH else "  (too few to trust)"
        print(f"{band:>3}-{band + BAND}: {cleared / total:>4.0%} of {total} cleared{warning}")


if __name__ == "__main__":
    main()
