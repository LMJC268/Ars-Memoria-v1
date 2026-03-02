from __future__ import annotations

import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from core.srs_engine import SRSEngine
from database import Database
from settings_manager import SettingsManager
from ui.main_window import MainWindow


def bootstrap_data(base_path: Path) -> Database:
    db = Database(base_path / "ars_memoria.db")
    db.create_tables()
    db.migrate_legacy_json(base_path / "scriptorium_data.json", base_path / "tabula_data.json")
    return db


def main() -> int:
    base_path = Path(__file__).resolve().parent
    settings_manager = SettingsManager(str(base_path / "settings.json"))
    settings = settings_manager.load()

    db = bootstrap_data(base_path)
    _srs_engine = SRSEngine(settings.get("intervals"))
    # NOTE: Core signal-slot orchestration currently lives in UI widgets.
    # TODO: Introduce a dedicated application controller module for full parity.

    app = QApplication(sys.argv)
    window = MainWindow()
    window.showMaximized()
    exit_code = app.exec()

    db.close()
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
