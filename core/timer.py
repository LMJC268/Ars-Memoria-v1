from __future__ import annotations

import time


class CountdownTimer:
    def __init__(self, seconds: int) -> None:
        self.seconds = seconds
        self.start_time: float | None = None

    def start(self) -> None:
        self.start_time = time.time()

    def remaining(self) -> int:
        if self.start_time is None:
            return self.seconds
        elapsed = int(time.time() - self.start_time)
        return max(0, self.seconds - elapsed)


class Stopwatch:
    def __init__(self) -> None:
        self.start_time: float | None = None

    def start(self) -> None:
        self.start_time = time.time()

    def elapsed(self) -> int:
        if self.start_time is None:
            return 0
        return int(time.time() - self.start_time)
