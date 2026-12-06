"""Extension points for future physical CD support.

The library stores tracks by path and metadata independently of how they enter
DISC. A future CD reader can extract tracks to files and then hand those files
to MusicLibrary.scan_folder without changing the library model.
"""

from pathlib import Path
from typing import Protocol


class CDReader(Protocol):
    """Interface for a future optical-disc reader implementation."""

    def is_disc_ready(self) -> bool:
        """Return whether an audio CD is available to read."""
        ...

    def rip_track(self, track_number: int, destination: Path) -> Path:
        """Extract one disc track to a local audio file."""
        ...
