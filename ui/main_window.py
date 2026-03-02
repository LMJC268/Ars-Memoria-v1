from __future__ import annotations

from PyQt6.QtWidgets import QMainWindow, QPushButton, QStackedWidget, QToolBar

from ui.views.archivum import ArchivumView
from ui.views.editor import EditorView
from ui.views.study_session import StudySessionView


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Ars Memoria - Magister Edition")
        self.resize(1400, 900)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.archivum_view = ArchivumView()
        self.editor_view = EditorView()
        self.study_view = StudySessionView()

        self.stack.addWidget(self.archivum_view)
        self.stack.addWidget(self.editor_view)
        self.stack.addWidget(self.study_view)

        toolbar = QToolBar("Navigation")
        self.addToolBar(toolbar)

        self.archivum_btn = QPushButton("Archivum")
        self.editor_btn = QPushButton("Editor")
        self.study_btn = QPushButton("Study")

        self.archivum_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.archivum_view))
        self.editor_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.editor_view))
        self.study_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.study_view))

        toolbar.addWidget(self.archivum_btn)
        toolbar.addWidget(self.editor_btn)
        toolbar.addWidget(self.study_btn)

        # TODO: Port remaining HTML/CSS visual polish into equivalent Qt stylesheets.
        self.setStyleSheet(
            """
            QMainWindow { background: #e6d8c3; color: #2c1e16; }
            QPushButton { background: #e3d2ba; border: 1px solid #a39276; padding: 8px 12px; }
            QLabel#gothicTitle { font-size: 36px; font-weight: 700; color: #4a3320; }
            """
        )
