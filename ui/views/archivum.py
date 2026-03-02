from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class ArchivumView(QWidget):
    create_folder_requested = pyqtSignal()
    create_deck_requested = pyqtSignal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        title = QLabel("Scriptorium")
        title.setObjectName("gothicTitle")
        root.addWidget(title)

        action_row = QHBoxLayout()
        self.new_folder_button = QPushButton("New Folder")
        self.new_deck_button = QPushButton("New Deck")
        action_row.addWidget(self.new_folder_button)
        action_row.addWidget(self.new_deck_button)
        root.addLayout(action_row)

        self.deck_container = QLabel("Deck grid placeholder (migrated from #deck-grid)")
        root.addWidget(self.deck_container)

        self.new_folder_button.clicked.connect(self.create_folder_requested)
        self.new_deck_button.clicked.connect(self.create_deck_requested)
