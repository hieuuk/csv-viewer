"""Per-column filter dialog."""

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
)


class FilterDialog(QDialog):
    """Dialog to set a filter on a single column."""

    MODES = ["Contains", "Exact", "Regex"]

    def __init__(self, column_name: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Filter — {column_name}")
        self.setMinimumWidth(320)

        layout = QFormLayout(self)

        self._mode_combo = QComboBox()
        self._mode_combo.addItems(self.MODES)
        layout.addRow("Mode:", self._mode_combo)

        self._pattern_edit = QLineEdit()
        self._pattern_edit.setPlaceholderText("Filter pattern...")
        layout.addRow("Pattern:", self._pattern_edit)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        clear_btn = buttons.addButton("Clear", QDialogButtonBox.ButtonRole.ResetRole)
        clear_btn.clicked.connect(self._clear_and_accept)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _clear_and_accept(self) -> None:
        self._pattern_edit.clear()
        self.accept()

    def mode(self) -> str:
        return self._mode_combo.currentText().lower()

    def pattern(self) -> str:
        return self._pattern_edit.text()

    def set_values(self, mode: str, pattern: str) -> None:
        idx = next(
            (i for i, m in enumerate(self.MODES) if m.lower() == mode), 0
        )
        self._mode_combo.setCurrentIndex(idx)
        self._pattern_edit.setText(pattern)
