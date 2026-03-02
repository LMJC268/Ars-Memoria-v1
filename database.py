"""SQLite database layer for Ars Memoria.

This module centralizes persistence that was previously split across
browser localStorage and JSON files.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

DB_FILE = "ars_memoria.db"


class Database:
    def __init__(self, db_path: str | Path = DB_FILE) -> None:
        self.db_path = Path(db_path)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row

    def create_tables(self) -> None:
        cursor = self.conn.cursor()
        cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS Folders (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                path TEXT UNIQUE NOT NULL,
                parent_path TEXT,
                created_at TEXT
            );

            CREATE TABLE IF NOT EXISTS Decks (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                folder_path TEXT,
                sort_order INTEGER DEFAULT 0,
                created_at TEXT,
                updated_at TEXT
            );

            CREATE TABLE IF NOT EXISTS Cards (
                id TEXT PRIMARY KEY,
                deck_id TEXT NOT NULL,
                front TEXT NOT NULL,
                back TEXT NOT NULL,
                tags TEXT DEFAULT '[]',
                created_at TEXT,
                updated_at TEXT,
                FOREIGN KEY(deck_id) REFERENCES Decks(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS Progress (
                card_id TEXT PRIMARY KEY,
                level INTEGER DEFAULT 0,
                due_at INTEGER DEFAULT 0,
                streak INTEGER DEFAULT 0,
                lapses INTEGER DEFAULT 0,
                last_reviewed_at INTEGER DEFAULT 0,
                FOREIGN KEY(card_id) REFERENCES Cards(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS Tabulas (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                rows INTEGER NOT NULL,
                cols INTEGER NOT NULL,
                grid_data TEXT DEFAULT '{}',
                progress_data TEXT DEFAULT '{}',
                created_at TEXT,
                updated_at TEXT
            );
            """
        )
        self.conn.commit()

    def upsert(self, table: str, row: dict[str, Any], key: str = "id") -> None:
        columns = list(row.keys())
        placeholders = ", ".join("?" for _ in columns)
        updates = ", ".join(f"{c}=excluded.{c}" for c in columns if c != key)
        sql = (
            f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders}) "
            f"ON CONFLICT({key}) DO UPDATE SET {updates}"
        )
        self.conn.execute(sql, tuple(row[c] for c in columns))
        self.conn.commit()

    def insert(self, table: str, row: dict[str, Any]) -> None:
        columns = list(row.keys())
        placeholders = ", ".join("?" for _ in columns)
        sql = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
        self.conn.execute(sql, tuple(row[c] for c in columns))
        self.conn.commit()

    def update(self, table: str, row_id: str, values: dict[str, Any]) -> None:
        assignments = ", ".join(f"{k}=?" for k in values)
        sql = f"UPDATE {table} SET {assignments} WHERE id=?"
        self.conn.execute(sql, tuple(values.values()) + (row_id,))
        self.conn.commit()

    def delete(self, table: str, row_id: str) -> None:
        self.conn.execute(f"DELETE FROM {table} WHERE id=?", (row_id,))
        self.conn.commit()

    def fetch_one(self, table: str, row_id: str) -> dict[str, Any] | None:
        row = self.conn.execute(f"SELECT * FROM {table} WHERE id=?", (row_id,)).fetchone()
        return dict(row) if row else None

    def fetch_all(self, table: str) -> list[dict[str, Any]]:
        rows = self.conn.execute(f"SELECT * FROM {table}").fetchall()
        return [dict(r) for r in rows]

    def migrate_legacy_json(self, scriptorium_path: str | Path, tabula_path: str | Path) -> None:
        """Best-effort migration from legacy json save files into SQLite.

        NOTE: Legacy structures differ between versions. Unknown keys are ignored
        but preserved via placeholder defaults when possible.
        """
        self.create_tables()
        scriptorium = _load_json(scriptorium_path)
        tabula = _load_json(tabula_path)

        lib = scriptorium.get("srs_lib", scriptorium.get("lib", {}))
        folders = scriptorium.get("srs_folders", scriptorium.get("folders", {}))
        sort_order = scriptorium.get("srs_sort_order", [])

        for idx, deck_id in enumerate(sort_order):
            if deck_id in lib:
                deck = lib[deck_id]
                self.upsert(
                    "Decks",
                    {
                        "id": deck_id,
                        "name": deck.get("name", deck_id),
                        "folder_path": folders.get(deck_id, ""),
                        "sort_order": idx,
                        "created_at": deck.get("created_at"),
                        "updated_at": deck.get("updated_at"),
                    },
                )

        for deck_id, deck in lib.items():
            if not self.fetch_one("Decks", deck_id):
                self.upsert(
                    "Decks",
                    {
                        "id": deck_id,
                        "name": deck.get("name", deck_id),
                        "folder_path": folders.get(deck_id, ""),
                        "sort_order": 0,
                        "created_at": deck.get("created_at"),
                        "updated_at": deck.get("updated_at"),
                    },
                )

            for raw_card in deck.get("cards", []):
                card_id = raw_card.get("id") or f"{deck_id}-{raw_card.get('q','')[:8]}"
                self.upsert(
                    "Cards",
                    {
                        "id": card_id,
                        "deck_id": deck_id,
                        "front": raw_card.get("q", raw_card.get("front", "")),
                        "back": raw_card.get("a", raw_card.get("back", "")),
                        "tags": json.dumps(raw_card.get("tags", [])),
                        "created_at": raw_card.get("created_at"),
                        "updated_at": raw_card.get("updated_at"),
                    },
                )
                self.upsert(
                    "Progress",
                    {
                        "card_id": card_id,
                        "level": raw_card.get("lvl", 0),
                        "due_at": raw_card.get("due", 0),
                        "streak": raw_card.get("streak", 0),
                        "lapses": raw_card.get("lapses", 0),
                        "last_reviewed_at": raw_card.get("last", 0),
                    },
                    key="card_id",
                )

        tabula_data = tabula.get("tabula_data", tabula)
        for tabula_id, tdata in tabula_data.items():
            self.upsert(
                "Tabulas",
                {
                    "id": tabula_id,
                    "name": tdata.get("name", tabula_id),
                    "rows": int(tdata.get("rows", 0)),
                    "cols": int(tdata.get("cols", 0)),
                    "grid_data": json.dumps(tdata.get("grid", {})),
                    "progress_data": json.dumps(tdata.get("progress", {})),
                    "created_at": tdata.get("created_at"),
                    "updated_at": tdata.get("updated_at"),
                },
            )

    def close(self) -> None:
        self.conn.close()


def _load_json(path: str | Path) -> dict[str, Any]:
    file_path = Path(path)
    if not file_path.exists():
        return {}
    try:
        return json.loads(file_path.read_text(encoding="utf-8") or "{}")
    except json.JSONDecodeError:
        return {}
