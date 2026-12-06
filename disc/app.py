"""Application entry point."""

import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from disc.ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("DISC")
    app.setOrganizationName("DISC")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
