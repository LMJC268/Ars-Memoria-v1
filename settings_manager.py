from __future__ import annotations

import json
from pathlib import Path
from typing import Any


DEFAULT_SETTINGS = {
    "sound": True,
    "shuffle": True,
    "maxCards": 50,
    "intervals": [0, 4, 12, 24, 72, 168, 720],
    "ignoreCase": True,
    "ignorePunct": False,
    "typoTolerance": 1,
    "strictAccents": False,
    "accentColor": "#800000",
}


class SettingsManager:
    def __init__(self, path: str = "settings.json") -> None:
        self.path = Path(path)

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            return dict(DEFAULT_SETTINGS)
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8") or "{}")
        except json.JSONDecodeError:
            return dict(DEFAULT_SETTINGS)
        merged = dict(DEFAULT_SETTINGS)
        merged.update(raw)
        return merged

    def save(self, settings: dict[str, Any]) -> None:
        payload = dict(DEFAULT_SETTINGS)
        payload.update(settings)
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
