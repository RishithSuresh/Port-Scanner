"""
History panel – shows all past scan results, searchable.
"""
import json
import os
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QFileDialog
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

from src.ui.styles import C_SUCCESS, C_ACCENT, C_TEXT_DIM, C_TEXT
from src.utils.exporter import export as do_export

HISTORY_FILE = Path.home() / ".netscanpro" / "history.json"


def _ensure_dir():
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)


class HistoryPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._records: list[dict] = []
        self._build_ui()
        self._load()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 28, 32, 28)
        root.setSpacing(20)

        title = QLabel("Scan History")
        title.setObjectName("section_title")
        sub = QLabel("All previous scans are recorded here automatically.")
        sub.setObjectName("section_sub")
        root.addWidget(title)
        root.addWidget(sub)

        # Toolbar
        bar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Filter by target or date…")
        self.search_input.textChanged.connect(self._filter)
        bar.addWidget(self.search_input, 1)

        clear_btn = QPushButton("🗑  Clear History")
        clear_btn.setObjectName("danger_btn")
        clear_btn.clicked.connect(self._clear)
        bar.addWidget(clear_btn)
        root.addLayout(bar)

        # Table
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["Target", "Open Ports", "Total Scanned", "Duration", "Scan Type", "Date/Time"]
        )
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        root.addWidget(self.table, 1)

        # Stats footer
        self.footer = QLabel("No scans yet.")
        self.footer.setStyleSheet(f"color: {C_TEXT_DIM}; font-size: 11px;")
        root.addWidget(self.footer)

    # ──────────────────────────────────────────────────────────
    def add_record(self, record: dict):
        """Called from main window after each scan completes."""
        self._records.insert(0, record)
        self._save()
        self._rebuild_table(self._records)

    def _rebuild_table(self, records: list[dict]):
        self.table.setRowCount(0)
        for rec in records:
            row = self.table.rowCount()
            self.table.insertRow(row)
            cols = [
                rec.get("target", ""),
                str(rec.get("open_ports", 0)),
                str(rec.get("total_scanned", 0)),
                f"{rec.get('duration', 0)}s",
                rec.get("scan_type", ""),
                rec.get("timestamp", ""),
            ]
            for col, text in enumerate(cols):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if col == 1 and rec.get("open_ports", 0) > 0:
                    item.setForeground(QColor(C_SUCCESS))
                self.table.setItem(row, col, item)

        count = len(records)
        self.footer.setText(
            f"{count} scan record(s)   ·   "
            f"Total open ports discovered: "
            f"{sum(r.get('open_ports', 0) for r in records)}"
        )

    def _filter(self, text: str):
        text = text.lower()
        filtered = [
            r for r in self._records
            if text in r.get("target", "").lower()
            or text in r.get("timestamp", "").lower()
        ]
        self._rebuild_table(filtered)

    def _clear(self):
        if not self._records:
            return
        reply = QMessageBox.question(
            self, "Clear History",
            "Delete all scan history?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._records.clear()
            self._save()
            self._rebuild_table([])

    def _save(self):
        _ensure_dir()
        try:
            with open(HISTORY_FILE, "w") as f:
                json.dump(self._records, f, indent=2)
        except Exception:
            pass

    def _load(self):
        if HISTORY_FILE.exists():
            try:
                with open(HISTORY_FILE) as f:
                    self._records = json.load(f)
                self._rebuild_table(self._records)
            except Exception:
                self._records = []
