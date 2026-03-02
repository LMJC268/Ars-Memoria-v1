from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Tabula:
    id: str
    name: str
    rows: int
    columns: int
    grid: list[list[str]] = field(default_factory=list)
    progress: dict[str, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.grid:
            self.grid = [["" for _ in range(self.columns)] for _ in range(self.rows)]

    def update_cell(self, row: int, col: int, value: str) -> None:
        self.grid[row][col] = value

    def record_progress(self, cell_key: str, value: int) -> None:
        self.progress[cell_key] = value
