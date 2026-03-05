"""Main application window."""

from pathlib import Path

from PySide6.QtCore import QSettings, Qt, QUrl
from PySide6.QtGui import QAction, QFont, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHeaderView,
    QMainWindow,
    QMenu,
    QMessageBox,
    QTableView,
    QToolBar,
)

from csv_viewer.io.clipboard import selection_to_csv
from csv_viewer.io.loader import load_csv
from csv_viewer.models.csv_proxy_model import CsvProxyModel
from csv_viewer.models.csv_table_model import CsvTableModel
from csv_viewer.utils.constants import (
    APP_NAME,
    COLUMN_SAMPLE_ROWS,
    DEFAULT_FONT_SIZE,
    FILE_FILTER,
    SUPPORTED_EXTENSIONS,
)
from csv_viewer.utils.file_assoc import get_exe_path, is_default_csv_viewer, set_default_csv_viewer
from csv_viewer.utils.theme import apply_theme
from csv_viewer.widgets.customization_dialog import CustomizationDialog
from csv_viewer.widgets.filter_dialog import FilterDialog
from csv_viewer.widgets.search_bar import SearchBar


class MainWindow(QMainWindow):
    def __init__(self, file_path: str | None = None):
        super().__init__()
        self._current_file: Path | None = None

        self._setup_models()
        self._setup_ui()
        self._setup_menus()
        self._setup_toolbar()
        self._setup_shortcuts()
        self._load_settings()
        self._update_title()

        self.setAcceptDrops(True)
        self.resize(1100, 700)

        if file_path:
            self.open_file(file_path)

    # ── Setup ────────────────────────────────────────────────

    def _setup_models(self) -> None:
        self._source_model = CsvTableModel(self)
        self._proxy_model = CsvProxyModel(self)
        self._proxy_model.setSourceModel(self._source_model)

    def _setup_ui(self) -> None:
        self._table = QTableView()
        self._table.setModel(self._proxy_model)
        self._table.setSortingEnabled(True)
        self._table.setSelectionBehavior(QTableView.SelectionBehavior.SelectItems)
        self._table.setSelectionMode(QTableView.SelectionMode.ExtendedSelection)
        self._table.setAlternatingRowColors(True)
        self._table.horizontalHeader().setSectionsMovable(True)
        self._table.horizontalHeader().setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu
        )
        self._table.horizontalHeader().customContextMenuRequested.connect(
            self._on_header_context_menu
        )
        self._table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._table.customContextMenuRequested.connect(self._on_cell_context_menu)
        self.setCentralWidget(self._table)

        self._status_label = self.statusBar()

    def _setup_menus(self) -> None:
        menu_bar = self.menuBar()

        file_menu = menu_bar.addMenu("&File")

        open_action = QAction("&Open...", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self._on_open)
        file_menu.addAction(open_action)

        file_menu.addSeparator()

        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # ── Settings menu ──
        settings_menu = menu_bar.addMenu("&Settings")

        self._set_default_action = QAction("Set as Default CSV Viewer", self)
        self._set_default_action.triggered.connect(self._on_set_default_viewer)
        settings_menu.addAction(self._set_default_action)

        exe_path = get_exe_path()
        if exe_path is None:
            self._set_default_action.setEnabled(False)
            self._set_default_action.setToolTip(
                "Only available when running as a packaged application"
            )
        elif is_default_csv_viewer(exe_path):
            self._set_default_action.setEnabled(False)
            self._set_default_action.setText("Set as Default CSV Viewer (active)")

        settings_menu.addSeparator()

        customization_action = QAction("Customization...", self)
        customization_action.triggered.connect(self._on_customization)
        settings_menu.addAction(customization_action)

    def _setup_toolbar(self) -> None:
        toolbar = QToolBar("Search")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        self._search_bar = SearchBar(self)
        self._search_bar.setMinimumWidth(250)
        self._search_bar.search_triggered.connect(self._on_global_search)
        toolbar.addWidget(self._search_bar)

    def _setup_shortcuts(self) -> None:
        copy_sc = QShortcut(QKeySequence.StandardKey.Copy, self)
        copy_sc.activated.connect(self._copy_selection)

    # ── File loading ─────────────────────────────────────────

    def open_file(self, path: str | Path) -> None:
        path = Path(path)
        if not path.is_file():
            QMessageBox.warning(self, "Error", f"File not found:\n{path}")
            return

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            headers, rows = load_csv(path)
        except Exception as exc:
            QApplication.restoreOverrideCursor()
            QMessageBox.critical(
                self, "Load Error", f"Failed to load {path.name}:\n{exc}"
            )
            return

        QApplication.restoreOverrideCursor()

        self._proxy_model.clear_all_filters()
        self._search_bar.clear()
        self._source_model.set_csv_data(headers, rows)
        self._current_file = path
        self._auto_resize_columns()
        self._update_status()
        self._update_title()

    def _on_open(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Open CSV", "", FILE_FILTER)
        if path:
            self.open_file(path)

    # ── Search / filter ──────────────────────────────────────

    def _on_global_search(self, text: str) -> None:
        self._proxy_model.set_global_filter(text)
        self._update_status()

    def _on_header_context_menu(self, pos) -> None:
        col = self._table.horizontalHeader().logicalIndexAt(pos)
        if col < 0:
            return

        header_name = self._source_model.headers[col]
        menu = QMenu(self)

        filter_action = menu.addAction(f'Filter "{header_name}"...')
        clear_action = menu.addAction("Clear filter")
        clear_action.setEnabled(self._proxy_model.has_column_filter(col))

        action = menu.exec(self._table.horizontalHeader().mapToGlobal(pos))
        if action == filter_action:
            self._show_column_filter(col, header_name)
        elif action == clear_action:
            self._proxy_model.clear_column_filter(col)
            self._update_status()

    def _show_column_filter(self, col: int, header_name: str) -> None:
        dlg = FilterDialog(header_name, self)
        # Pre-fill if filter already exists
        if self._proxy_model.has_column_filter(col):
            filt = self._proxy_model._column_filters[col]
            dlg.set_values(filt.mode, filt.pattern)

        if dlg.exec() == FilterDialog.DialogCode.Accepted:
            self._proxy_model.set_column_filter(col, dlg.mode(), dlg.pattern())
            self._update_status()

    # ── Clipboard ────────────────────────────────────────────

    def _copy_selection(self, include_headers: bool = False) -> None:
        indexes = self._table.selectionModel().selectedIndexes()
        if not indexes:
            return

        headers = None
        if include_headers:
            cols = sorted({idx.column() for idx in indexes})
            headers = [
                self._proxy_model.headerData(c, Qt.Orientation.Horizontal)
                for c in cols
            ]

        text = selection_to_csv(indexes, headers)
        QApplication.clipboard().setText(text)

    def _on_cell_context_menu(self, pos) -> None:
        menu = QMenu(self)
        copy_action = menu.addAction("Copy")
        copy_headers_action = menu.addAction("Copy with Headers")

        action = menu.exec(self._table.viewport().mapToGlobal(pos))
        if action == copy_action:
            self._copy_selection(include_headers=False)
        elif action == copy_headers_action:
            self._copy_selection(include_headers=True)

    # ── Drag & drop ──────────────────────────────────────────

    def dragEnterEvent(self, event) -> None:
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if url.isLocalFile() and _is_supported(url.toLocalFile()):
                    event.acceptProposedAction()
                    return
        event.ignore()

    def dragMoveEvent(self, event) -> None:
        event.acceptProposedAction()

    def dropEvent(self, event) -> None:
        for url in event.mimeData().urls():
            if url.isLocalFile() and _is_supported(url.toLocalFile()):
                self.open_file(url.toLocalFile())
                event.acceptProposedAction()
                return
        event.ignore()

    # ── File association ──────────────────────────────────────

    def _on_set_default_viewer(self) -> None:
        exe_path = get_exe_path()
        if exe_path is None:
            return
        try:
            set_default_csv_viewer(exe_path)
        except Exception as exc:
            QMessageBox.warning(
                self,
                "File Association Error",
                f"Failed to set CSV Viewer as default:\n{exc}",
            )
            return

        self._set_default_action.setEnabled(False)
        self._set_default_action.setText("Set as Default CSV Viewer (active)")
        QMessageBox.information(
            self,
            "Default CSV Viewer",
            "CSV Viewer has been set as the default application for .csv files.",
        )

    # ── Settings / customization ────────────────────────────────

    def _load_settings(self) -> None:
        settings = QSettings(APP_NAME, APP_NAME)
        family = settings.value("font/family", "")
        size = int(settings.value("font/size", DEFAULT_FONT_SIZE))
        if family:
            self._table.setFont(QFont(family, size))
        elif size != DEFAULT_FONT_SIZE:
            font = self._table.font()
            font.setPointSize(size)
            self._table.setFont(font)

        theme = settings.value("theme", "System")
        apply_theme(theme)

    def _on_customization(self) -> None:
        dlg = CustomizationDialog(self)
        current_font = self._table.font()
        settings = QSettings(APP_NAME, APP_NAME)
        current_theme = settings.value("theme", "System")
        dlg.set_values(current_font.family(), current_font.pointSize(), current_theme)

        if dlg.exec() == CustomizationDialog.DialogCode.Accepted:
            font = QFont(dlg.font_family(), dlg.font_size())
            self._table.setFont(font)

            settings.setValue("font/family", dlg.font_family())
            settings.setValue("font/size", dlg.font_size())
            settings.setValue("theme", dlg.theme())
            apply_theme(dlg.theme())

    # ── Helpers ──────────────────────────────────────────────

    def _auto_resize_columns(self) -> None:
        header = self._table.horizontalHeader()
        # Resize to contents is expensive on large files; limit to visible + sample
        if self._source_model.rowCount() <= COLUMN_SAMPLE_ROWS:
            header.resizeSections(QHeaderView.ResizeMode.ResizeToContents)
        else:
            for col in range(self._source_model.columnCount()):
                header.resizeSection(
                    col,
                    max(
                        self._table.sizeHintForColumn(col),
                        header.sectionSizeHint(col),
                        80,
                    ),
                )

    def _update_status(self) -> None:
        total = self._source_model.rowCount()
        shown = self._proxy_model.rowCount()
        file_part = f"  —  {self._current_file.name}" if self._current_file else ""
        if shown == total:
            self.statusBar().showMessage(f"{total:,} rows{file_part}")
        else:
            self.statusBar().showMessage(
                f"{shown:,} / {total:,} rows (filtered){file_part}"
            )

    def _update_title(self) -> None:
        if self._current_file:
            self.setWindowTitle(f"{self._current_file.name} — {APP_NAME}")
        else:
            self.setWindowTitle(APP_NAME)


def _is_supported(path: str) -> bool:
    return Path(path).suffix.lower() in SUPPORTED_EXTENSIONS
