from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Card:
    id: str
    deck_id: str
    front: str
    back: str
    tags: list[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def typo_distance(self, user_answer: str) -> int:
        """Levenshtein-style typo distance used by lenient answer checks."""
        source = user_answer.strip().lower()
        target = self.back.strip().lower()
        if source == target:
            return 0
        dp = [[0] * (len(target) + 1) for _ in range(len(source) + 1)]
        for i in range(len(source) + 1):
            dp[i][0] = i
        for j in range(len(target) + 1):
            dp[0][j] = j
        for i in range(1, len(source) + 1):
            for j in range(1, len(target) + 1):
                cost = 0 if source[i - 1] == target[j - 1] else 1
                dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)
        return dp[-1][-1]

    def score(self, user_answer: str, typo_tolerance: int = 1) -> bool:
        return self.typo_distance(user_answer) <= typo_tolerance
