"""Application entry point."""

import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from csv_viewer.main_window import MainWindow
from csv_viewer.utils.constants import APP_NAME

def _icon_path() -> Path:
    if getattr(sys, "frozen", False):
        # PyInstaller onefile: data files are extracted to sys._MEIPASS
        return Path(sys._MEIPASS) / "folder.ico"
    return Path(__file__).resolve().parent.parent.parent / "folder.ico"


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    icon = _icon_path()
    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))

    # First positional arg (after script name) is an optional file path
    file_path = sys.argv[1] if len(sys.argv) > 1 else None

    window = MainWindow(file_path=file_path)
    window.show()

    sys.exit(app.exec())
