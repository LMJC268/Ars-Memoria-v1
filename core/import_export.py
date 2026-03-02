from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


def import_cards_from_csv(path: str | Path) -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    with Path(path).open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            cards.append(
                {
                    "front": row.get("front", row.get("q", "")),
                    "back": row.get("back", row.get("a", "")),
                    "tags": row.get("tags", "").split(";") if row.get("tags") else [],
                }
            )
    return cards


def export_json_backup(path: str | Path, data: dict[str, Any]) -> None:
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def mass_import_json(path: str | Path) -> dict[str, Any]:
    raw = Path(path).read_text(encoding="utf-8")
    return json.loads(raw or "{}")
