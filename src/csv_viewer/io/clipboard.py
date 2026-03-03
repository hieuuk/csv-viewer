"""Copy selected table data to clipboard as CSV text."""

import csv
import io

from PySide6.QtCore import QModelIndex


def selection_to_csv(
    indexes: list[QModelIndex],
    headers: list[str] | None = None,
) -> str:
    """Convert a list of selected model indexes to CSV text.

    If *headers* is provided, a header row is prepended.
    """
    if not indexes:
        return ""

    # Group by row, preserving column order
    rows_dict: dict[int, dict[int, str]] = {}
    for idx in indexes:
        rows_dict.setdefault(idx.row(), {})[idx.column()] = idx.data() or ""

    sorted_rows = sorted(rows_dict.keys())
    all_cols = sorted({idx.column() for idx in indexes})

    buf = io.StringIO()
    writer = csv.writer(buf)

    if headers is not None:
        writer.writerow(headers[c] for c in all_cols)

    for r in sorted_rows:
        writer.writerow(rows_dict[r].get(c, "") for c in all_cols)

    return buf.getvalue()
