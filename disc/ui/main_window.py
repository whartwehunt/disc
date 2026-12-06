"""Main desktop window for browsing a local music library."""

from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from disc.library import MusicLibrary, Track


def default_database_path() -> Path:
    data_home = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
    return data_home / "disc" / "library.sqlite3"


def format_duration(seconds: float | None) -> str:
    if seconds is None or seconds < 0:
        return "—"
    total = int(seconds)
    return f"{total // 60}:{total % 60:02d}"


class MainWindow(QMainWindow):
    def __init__(self, library: MusicLibrary | None = None):
        super().__init__()
        self.library = library or MusicLibrary(default_database_path())
        self.setWindowTitle("DISC — Your music, your app")
        self.resize(960, 600)

        central = QWidget()
        layout = QVBoxLayout(central)
        header = QHBoxLayout()
        title = QLabel("Your library")
        title.setStyleSheet("font-size: 24px; font-weight: 600;")
        self.scan_button = QPushButton("Add music folder…")
        self.scan_button.clicked.connect(self.choose_folder)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.scan_button)
        layout.addLayout(header)

        self.status_label = QLabel("Choose a folder to scan your music collection.")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["Title", "Artist", "Album", "Track", "Length", "Format"]
        )
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(0, self.table.horizontalHeader().ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, self.table.horizontalHeader().ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, self.table.horizontalHeader().ResizeMode.Stretch)
        layout.addWidget(self.table)
        self.setCentralWidget(central)
        self.refresh_tracks()

    def choose_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Choose a music folder")
        if not folder:
            return
        self.scan_button.setEnabled(False)
        self.status_label.setText(f"Scanning {folder}…")
        try:
            indexed, unreadable = self.library.scan_folder(Path(folder))
            self.refresh_tracks()
            message = f"Added or updated {indexed} audio file(s)."
            if unreadable:
                message += f" Skipped {unreadable} unreadable file(s)."
            self.status_label.setText(message)
        except OSError as error:
            QMessageBox.critical(self, "Folder scan failed", str(error))
            self.status_label.setText("The folder could not be scanned.")
        finally:
            self.scan_button.setEnabled(True)

    def refresh_tracks(self) -> None:
        tracks = self.library.tracks()
        self.table.setRowCount(len(tracks))
        for row, track in enumerate(tracks):
            values = (
                track.title,
                track.artist,
                track.album,
                str(track.track_number) if track.track_number is not None else "—",
                format_duration(track.duration),
                track.format,
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                if column in (3, 4):
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                item.setToolTip(track.path if column == 0 else value)
                self.table.setItem(row, column, item)
        if not tracks:
            self.status_label.setText("Your library is empty. Choose a folder to scan audio files.")
        else:
            self.status_label.setText(f"{len(tracks)} track(s) in your local library.")
