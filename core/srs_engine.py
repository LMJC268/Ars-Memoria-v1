from __future__ import annotations

import time


class SRSEngine:
    """Spaced repetition interval engine.

    Preserves the legacy default interval cadence from the original JS app.
    """

    def __init__(self, intervals_hours: list[int] | None = None) -> None:
        self.intervals_hours = intervals_hours or [0, 4, 12, 24, 72, 168, 720]

    def next_due(self, level: int, now: int | None = None) -> tuple[int, int]:
        now = now or int(time.time())
        next_level = min(level + 1, len(self.intervals_hours) - 1)
        due_seconds = self.intervals_hours[next_level] * 3600
        return next_level, now + due_seconds

    def fail_due(self, now: int | None = None) -> tuple[int, int]:
        now = now or int(time.time())
        return 0, now
