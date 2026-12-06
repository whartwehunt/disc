# Welcome to DISC

Welcome to DISC!

As you may have read in the description, DISC Isn't So Compact.

In literal terms, DISC is a CD ripping and music library application built for Linux.

The goal is simple: make managing, ripping, and organizing your physical music collection easier.

DISC is currently being developed exclusively for Linux. A Windows version may come in the future, but for now, Linux is our home.

More information and features will be added as development progresses.

And yes, we chose a recursive acronym on purpose.

DISC: Your music, your app.











PS: There is no account for DISC. And there never will be. All of the data will be stored to your hard DISC (haha, get it) and we wouldn't have any budget for a cloud anyway.

## Run from source

DISC stores its library database locally on your computer. It does not need an account or a cloud service.

Install Python 3.10 or newer, then from the project folder run:

    python -m venv .venv
    source .venv/bin/activate
    pip install -e .
    python -m disc.app

To run the small test suite, install the test extra and run:

    pip install -e ".[test]"
    pytest

The first milestone scans folders for common audio formats and displays title, artist, album, track number, duration, and format. Some files may not contain every tag. CD ripping is not implemented yet; the project includes a small interface for adding a reader later.

Use the gear button to choose the Warm, Midnight, or Forest preset, or customize the window, panel, text, and accent colors. DISC saves the selected colors locally in your desktop settings.
