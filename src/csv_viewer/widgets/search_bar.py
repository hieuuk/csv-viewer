"""Global search bar with debounced input."""

from PySide6.QtCore import QTimer, Signal
from PySide6.QtWidgets import QLineEdit

from csv_viewer.utils.constants import SEARCH_DEBOUNCE_MS


class SearchBar(QLineEdit):
    """QLineEdit that emits *search_triggered* after a debounce delay."""

    search_triggered = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setPlaceholderText("Search all columns...")
        self.setClearButtonEnabled(True)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(SEARCH_DEBOUNCE_MS)
        self._timer.timeout.connect(self._emit_search)

        self.textChanged.connect(self._on_text_changed)

    def _on_text_changed(self, _text: str) -> None:
        self._timer.start()

    def _emit_search(self) -> None:
        self.search_triggered.emit(self.text())
