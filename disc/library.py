"""Local audio scanning and SQLite-backed library storage."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from mutagen import File as MutagenFile

AUDIO_EXTENSIONS = {
    ".aif", ".aiff", ".flac", ".m4a", ".mp3", ".oga", ".ogg",
    ".opus", ".wav", ".wma",
}


@dataclass(frozen=True)
class Track:
    path: str
    title: str
    artist: str
    album: str
    track_number: int | None
    duration: float | None
    format: str


def _tag(tags: object, name: str, fallback: str) -> str:
    if tags is None:
        return fallback
    try:
        value = tags.get(name)  # type: ignore[attr-defined]
    except (AttributeError, TypeError):
        return fallback
    if value is None:
        return fallback
    if isinstance(value, (list, tuple)):
        value = value[0] if value else fallback
    return str(value).strip() or fallback


def parse_track_number(value: str) -> int | None:
    """Parse common track tags such as '4' or '4/12'."""
    first = value.split("/", 1)[0].strip()
    try:
        number = int(first)
    except (TypeError, ValueError):
        return None
    return number if number > 0 else None


def read_track(path: Path) -> Track | None:
    """Read basic tags from a supported audio file; return None if unreadable."""
    try:
        audio = MutagenFile(path, easy=True)
        if audio is None:
            return None
        tags = audio.tags
        title = _tag(tags, "title", path.stem)
        artist = _tag(tags, "artist", "Unknown artist")
        album = _tag(tags, "album", "Unknown album")
        track_number = parse_track_number(_tag(tags, "tracknumber", ""))
        duration = getattr(getattr(audio, "info", None), "length", None)
        if duration is not None:
            duration = float(duration)
        return Track(
            path=str(path.resolve()),
            title=title,
            artist=artist,
            album=album,
            track_number=track_number,
            duration=duration,
            format=path.suffix.removeprefix(".").upper(),
        )
    except Exception:
        # One damaged or unsupported file should not interrupt a folder scan.
        return None


class MusicLibrary:
    """A small local SQLite library, ready to be extended by a CD importer."""

    def __init__(self, database_path: Path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tracks (
                    path TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    artist TEXT NOT NULL,
                    album TEXT NOT NULL,
                    track_number INTEGER,
                    duration REAL,
                    format TEXT NOT NULL
                )
                """
            )

    def scan_folder(self, folder: Path) -> tuple[int, int]:
        """Recursively index audio files. Returns (indexed, unreadable)."""
        folder = Path(folder)
        candidates: Iterable[Path] = (
            path for path in folder.rglob("*")
            if path.is_file() and path.suffix.lower() in AUDIO_EXTENSIONS
        )
        indexed = 0
        unreadable = 0
        with self._connect() as connection:
            for path in candidates:
                track = read_track(path)
                if track is None:
                    unreadable += 1
                    continue
                connection.execute(
                    """
                    INSERT INTO tracks
                        (path, title, artist, album, track_number, duration, format)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(path) DO UPDATE SET
                        title=excluded.title,
                        artist=excluded.artist,
                        album=excluded.album,
                        track_number=excluded.track_number,
                        duration=excluded.duration,
                        format=excluded.format
                    """,
                    (
                        track.path, track.title, track.artist, track.album,
                        track.track_number, track.duration, track.format,
                    ),
                )
                indexed += 1
        return indexed, unreadable

    def tracks(self) -> list[Track]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT path, title, artist, album, track_number, duration, format
                FROM tracks
                ORDER BY artist COLLATE NOCASE, album COLLATE NOCASE,
                         track_number IS NULL, track_number, title COLLATE NOCASE
                """
            ).fetchall()
        return [Track(**dict(row)) for row in rows]
