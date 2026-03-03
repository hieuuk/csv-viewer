"""Application entry point."""

import sys

from PySide6.QtWidgets import QApplication

from csv_viewer.main_window import MainWindow
from csv_viewer.utils.constants import APP_NAME


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)

    # First positional arg (after script name) is an optional file path
    file_path = sys.argv[1] if len(sys.argv) > 1 else None

    window = MainWindow(file_path=file_path)
    window.show()

    sys.exit(app.exec())
