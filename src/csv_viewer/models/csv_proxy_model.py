"""QSortFilterProxyModel with numeric-aware sorting, global search, and column filters."""

import re

from PySide6.QtCore import QModelIndex, QSortFilterProxyModel, Qt


class ColumnFilter:
    """A single column filter specification."""

    __slots__ = ("mode", "pattern", "_regex")

    def __init__(self, mode: str, pattern: str):
        self.mode = mode  # "exact", "contains", or "regex"
        self.pattern = pattern
        self._regex: re.Pattern | None = None
        if mode == "regex":
            try:
                self._regex = re.compile(pattern, re.IGNORECASE)
            except re.error:
                self._regex = None

    def matches(self, value: str) -> bool:
        if self.mode == "exact":
            return value.lower() == self.pattern.lower()
        if self.mode == "contains":
            return self.pattern.lower() in value.lower()
        if self.mode == "regex" and self._regex is not None:
            return self._regex.search(value) is not None
        return True


class CsvProxyModel(QSortFilterProxyModel):
    """Proxy that handles sorting (numeric-aware) and filtering (global + per-column)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._global_filter = ""
        self._column_filters: dict[int, ColumnFilter] = {}

    # ── Sorting ──────────────────────────────────────────────

    def lessThan(self, left: QModelIndex, right: QModelIndex) -> bool:
        left_val = left.data()
        right_val = right.data()

        # Attempt numeric comparison
        try:
            return float(left_val) < float(right_val)
        except (ValueError, TypeError):
            pass

        # Fall back to case-insensitive string comparison
        return (left_val or "").lower() < (right_val or "").lower()

    # ── Global search ────────────────────────────────────────

    def set_global_filter(self, text: str) -> None:
        self._global_filter = text.lower()
        self.invalidateFilter()

    # ── Column filters ───────────────────────────────────────

    def set_column_filter(self, column: int, mode: str, pattern: str) -> None:
        if not pattern:
            self._column_filters.pop(column, None)
        else:
            self._column_filters[column] = ColumnFilter(mode, pattern)
        self.invalidateFilter()

    def clear_column_filter(self, column: int) -> None:
        if self._column_filters.pop(column, None) is not None:
            self.invalidateFilter()

    def clear_all_filters(self) -> None:
        self._global_filter = ""
        self._column_filters.clear()
        self.invalidateFilter()

    def has_column_filter(self, column: int) -> bool:
        return column in self._column_filters

    # ── Filter logic ─────────────────────────────────────────

    def filterAcceptsRow(self, source_row: int, source_parent: QModelIndex) -> bool:
        model = self.sourceModel()
        col_count = model.columnCount()

        # Global search: any column must contain the search text
        if self._global_filter:
            found = False
            for col in range(col_count):
                idx = model.index(source_row, col, source_parent)
                value = idx.data() or ""
                if self._global_filter in value.lower():
                    found = True
                    break
            if not found:
                return False

        # Per-column filters: all must match
        for col, filt in self._column_filters.items():
            if col >= col_count:
                continue
            idx = model.index(source_row, col, source_parent)
            value = idx.data() or ""
            if not filt.matches(value):
                return False

        return True
