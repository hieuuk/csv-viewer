"""Theme definitions and application helper."""

from PySide6.QtWidgets import QApplication

THEMES = ["System", "Light", "Dark"]

DARK_STYLESHEET = """
QMainWindow, QDialog {
    background-color: #1e1e1e;
    color: #d4d4d4;
}
QMenuBar {
    background-color: #2d2d2d;
    color: #d4d4d4;
}
QMenuBar::item:selected {
    background-color: #094771;
}
QMenu {
    background-color: #2d2d2d;
    color: #d4d4d4;
    border: 1px solid #454545;
}
QMenu::item:selected {
    background-color: #094771;
}
QToolBar {
    background-color: #2d2d2d;
    border: none;
    spacing: 4px;
}
QTableView {
    background-color: #1e1e1e;
    alternate-background-color: #262626;
    color: #d4d4d4;
    gridline-color: #3c3c3c;
    selection-background-color: #094771;
    selection-color: #ffffff;
    border: none;
}
QHeaderView::section {
    background-color: #2d2d2d;
    color: #d4d4d4;
    padding: 4px 6px;
    border: 1px solid #3c3c3c;
}
QLineEdit, QSpinBox, QComboBox, QFontComboBox {
    background-color: #3c3c3c;
    color: #d4d4d4;
    border: 1px solid #555555;
    padding: 3px 6px;
    border-radius: 2px;
}
QComboBox::drop-down {
    border-left: 1px solid #555555;
}
QComboBox QAbstractItemView {
    background-color: #2d2d2d;
    color: #d4d4d4;
    selection-background-color: #094771;
}
QPushButton {
    background-color: #3c3c3c;
    color: #d4d4d4;
    border: 1px solid #555555;
    padding: 4px 16px;
    border-radius: 2px;
}
QPushButton:hover {
    background-color: #4a4a4a;
}
QPushButton:pressed {
    background-color: #094771;
}
QLabel {
    color: #d4d4d4;
}
QStatusBar {
    background-color: #2d2d2d;
    color: #d4d4d4;
}
QScrollBar:vertical {
    background-color: #1e1e1e;
    width: 12px;
}
QScrollBar::handle:vertical {
    background-color: #555555;
    min-height: 20px;
    border-radius: 3px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar:horizontal {
    background-color: #1e1e1e;
    height: 12px;
}
QScrollBar::handle:horizontal {
    background-color: #555555;
    min-width: 20px;
    border-radius: 3px;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}
QDialogButtonBox QPushButton {
    min-width: 70px;
}
"""

LIGHT_STYLESHEET = ""


def apply_theme(theme_name: str) -> None:
    """Apply the given theme to the application."""
    app = QApplication.instance()
    if app is None:
        return
    if theme_name == "Dark":
        app.setStyleSheet(DARK_STYLESHEET)
    else:
        app.setStyleSheet(LIGHT_STYLESHEET)
