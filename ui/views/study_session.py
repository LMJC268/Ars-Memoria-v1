from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QLabel, QPushButton, QTextEdit, QVBoxLayout, QWidget


class StudySessionView(QWidget):
    check_answer_requested = pyqtSignal(str)
    correct_requested = pyqtSignal()
    wrong_requested = pyqtSignal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        self.prompt_label = QLabel("Question appears here")
        self.answer_input = QTextEdit()
        self.check_button = QPushButton("Check")
        self.correct_button = QPushButton("I was Correct")
        self.wrong_button = QPushButton("I was Wrong")
        root.addWidget(self.prompt_label)
        root.addWidget(self.answer_input)
        root.addWidget(self.check_button)
        root.addWidget(self.correct_button)
        root.addWidget(self.wrong_button)

        self.check_button.clicked.connect(lambda: self.check_answer_requested.emit(self.answer_input.toPlainText()))
        self.correct_button.clicked.connect(self.correct_requested)
        self.wrong_button.clicked.connect(self.wrong_requested)
