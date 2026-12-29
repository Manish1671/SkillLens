"""Small in-process limiter for failed sign-ins and requests that send email.

The app runs as one API process, so memory is enough. Move this to a shared store
before running more than one.
"""

from collections import defaultdict, deque
from threading import Lock
from time import monotonic

from app.core.exceptions import AppError

MAX_FAILURES = 8
WINDOW_SECONDS = 15 * 60


class TooManyAttemptsError(AppError):
    def __init__(self, minutes: int) -> None:
        super().__init__(
            detail=f"Too many attempts. Wait {minutes} minutes and try again.",
            code="too_many_attempts",
            status_code=429,
        )


class FailureLimiter:
    def __init__(self, limit: int = MAX_FAILURES, window: float = WINDOW_SECONDS) -> None:
        self._limit = limit
        self._window = window
        self._failures: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def _prune(self, key: str, now: float) -> int:
        entries = self._failures.get(key)
        if entries is None:
            return 0
        while entries and now - entries[0] > self._window:
            entries.popleft()
        if not entries:
            del self._failures[key]
            return 0
        return len(entries)

    def check(self, key: str) -> None:
        with self._lock:
            if self._prune(key, monotonic()) >= self._limit:
                raise TooManyAttemptsError(round(self._window / 60))

    def record_failure(self, key: str) -> None:
        with self._lock:
            now = monotonic()
            for stale in [k for k in self._failures if k != key]:
                self._prune(stale, now)
            self._failures[key].append(now)

    def reset(self, key: str) -> None:
        with self._lock:
            self._failures.pop(key, None)


login_limiter = FailureLimiter()
# Each email costs something and lands in someone's inbox, so every request counts.
mail_limiter = FailureLimiter(limit=5, window=60 * 60)
