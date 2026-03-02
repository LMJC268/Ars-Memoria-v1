from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QFormLayout, QLineEdit, QPushButton, QTextEdit, QVBoxLayout, QWidget


class EditorView(QWidget):
    save_card_requested = pyqtSignal(dict)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        form = QFormLayout()
        self.front_input = QTextEdit()
        self.back_input = QTextEdit()
        self.tags_input = QLineEdit()
        form.addRow("Question", self.front_input)
        form.addRow("Answer", self.back_input)
        form.addRow("Tags", self.tags_input)
        root.addLayout(form)

        self.save_button = QPushButton("Save")
        root.addWidget(self.save_button)
        self.save_button.clicked.connect(self._emit_save)

    def _emit_save(self) -> None:
        self.save_card_requested.emit(
            {
                "front": self.front_input.toPlainText(),
                "back": self.back_input.toPlainText(),
                "tags": [t.strip() for t in self.tags_input.text().split(",") if t.strip()],
            }
        )
