APP_NAME = "CSV Viewer"
APP_VERSION = "0.1.0"

SUPPORTED_EXTENSIONS = (".csv", ".tsv", ".txt")

FILE_FILTER = "CSV Files (*.csv *.tsv *.txt);;All Files (*)"

# Encoding detection: try these in order
ENCODING_CHAIN = ("utf-8", "utf-8-sig", "latin-1")

# Sniffer reads this many bytes to detect delimiter
SNIFFER_SAMPLE_SIZE = 8192

# Auto-resize columns by sampling this many rows
COLUMN_SAMPLE_ROWS = 100

# Search debounce delay (milliseconds)
SEARCH_DEBOUNCE_MS = 200

# Default font size for table view
DEFAULT_FONT_SIZE = 10
