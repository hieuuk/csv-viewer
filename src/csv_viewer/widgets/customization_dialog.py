"""Customization dialog for font and theme settings."""

from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFontComboBox,
    QFormLayout,
    QLabel,
    QSpinBox,
)

from csv_viewer.utils.constants import DEFAULT_FONT_SIZE
from csv_viewer.utils.theme import THEMES


class CustomizationDialog(QDialog):
    """Dialog to configure theme, font family, and size for the table view."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Customization")
        self.setMinimumWidth(360)

        layout = QFormLayout(self)

        self._theme_combo = QComboBox()
        self._theme_combo.addItems(THEMES)
        layout.addRow("Theme:", self._theme_combo)

        self._font_combo = QFontComboBox()
        self._font_combo.currentFontChanged.connect(self._update_preview)
        layout.addRow("Font family:", self._font_combo)

        self._size_spin = QSpinBox()
        self._size_spin.setRange(6, 72)
        self._size_spin.setValue(DEFAULT_FONT_SIZE)
        self._size_spin.valueChanged.connect(self._update_preview)
        layout.addRow("Font size:", self._size_spin)

        self._preview = QLabel("AaBbCc 0123456789")
        self._preview.setMinimumHeight(40)
        layout.addRow("Preview:", self._preview)

        self._update_preview()

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _update_preview(self) -> None:
        font = QFont(self._font_combo.currentFont().family(), self._size_spin.value())
        self._preview.setFont(font)

    def font_family(self) -> str:
        return self._font_combo.currentFont().family()

    def font_size(self) -> int:
        return self._size_spin.value()

    def theme(self) -> str:
        return self._theme_combo.currentText()

    def set_values(self, family: str, size: int, theme: str = "System") -> None:
        self._theme_combo.setCurrentText(theme)
        self._font_combo.setCurrentFont(QFont(family))
        self._size_spin.setValue(size)
