"""CSV loading with encoding and delimiter auto-detection."""

import csv
import io
from pathlib import Path

from csv_viewer.utils.constants import ENCODING_CHAIN, SNIFFER_SAMPLE_SIZE


def load_csv(
    path: str | Path,
    encoding: str | None = None,
    delimiter: str | None = None,
) -> tuple[list[str], list[list[str]]]:
    """Load a CSV file and return (headers, rows).

    Encoding detection: tries UTF-8 → UTF-8-BOM → latin-1.
    Delimiter detection: uses csv.Sniffer on first 8 KB, defaults to comma.
    Row lengths are normalized to match the header count.
    """
    path = Path(path)
    raw = path.read_bytes()

    # Detect encoding
    text = _decode(raw, encoding)

    # Detect delimiter
    if delimiter is None:
        delimiter = _sniff_delimiter(text)

    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    rows_iter = iter(reader)

    try:
        headers = next(rows_iter)
    except StopIteration:
        return [], []

    ncols = len(headers)
    rows: list[list[str]] = []
    for row in rows_iter:
        # Normalize row length
        if len(row) < ncols:
            row.extend("" for _ in range(ncols - len(row)))
        elif len(row) > ncols:
            row = row[:ncols]
        rows.append(row)

    return headers, rows


def _decode(raw: bytes, encoding: str | None) -> str:
    """Decode raw bytes using the specified or auto-detected encoding."""
    if encoding is not None:
        return raw.decode(encoding)

    for enc in ENCODING_CHAIN:
        try:
            return raw.decode(enc)
        except (UnicodeDecodeError, ValueError):
            continue

    # Final fallback — replace errors
    return raw.decode("utf-8", errors="replace")


def _sniff_delimiter(text: str) -> str:
    """Use csv.Sniffer to detect the delimiter, defaulting to comma."""
    sample = text[:SNIFFER_SAMPLE_SIZE]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        return dialect.delimiter
    except csv.Error:
        return ","
