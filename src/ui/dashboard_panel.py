"""
Dashboard panel – overview stats and recent scans.
"""
import socket
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from src.ui.styles import C_SUCCESS, C_ACCENT, C_WARNING, C_DANGER, C_TEXT_DIM, C_BORDER, C_TEXT


class StatCard(QFrame):
    def __init__(self, label: str, value: str, color: str, icon: str = ""):
        super().__init__()
        self.setObjectName("card")
        self.setMinimumHeight(100)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(4)

        top = QHBoxLayout()
        icon_lbl = QLabel(icon)
        icon_lbl.setFont(QFont("Segoe UI Emoji", 20))
        top.addWidget(icon_lbl)
        top.addStretch()
        layout.addLayout(top)

        val_lbl = QLabel(value)
        val_lbl.setObjectName("card_value")
        val_lbl.setStyleSheet(f"color: {color}; font-size: 30px; font-weight: bold;")
        self.value_label = val_lbl
        layout.addWidget(val_lbl)

        lbl = QLabel(label.upper())
        lbl.setObjectName("card_label")
        layout.addWidget(lbl)

    def update_value(self, v: str):
        self.value_label.setText(v)


class DashboardPanel(QWidget):
    request_scan = pyqtSignal()      # emitted when "Quick Scan" is clicked

    def __init__(self, parent=None):
        super().__init__(parent)
        self._total_scans = 0
        self._open_ports = 0
        self._hosts_scanned = 0
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 28, 32, 28)
        root.setSpacing(24)

        # ── Header ──────────────────────────────────────────────
        hdr = QVBoxLayout()
        title = QLabel("Dashboard")
        title.setObjectName("section_title")
        hostname = socket.gethostname()
        try:
            local_ip = socket.gethostbyname(hostname)
        except Exception:
            local_ip = "Unknown"
        sub = QLabel(f"Host: {hostname}  ·  Local IP: {local_ip}")
        sub.setObjectName("section_sub")
        hdr.addWidget(title)
        hdr.addWidget(sub)
        root.addLayout(hdr)

        # ── Stat cards ───────────────────────────────────────────
        cards_row = QHBoxLayout()
        cards_row.setSpacing(16)
        self.card_scans = StatCard("Total Scans", "0", C_ACCENT, "🔍")
        self.card_open  = StatCard("Open Ports Found", "0", C_SUCCESS, "🟢")
        self.card_hosts = StatCard("Hosts Scanned", "0", C_WARNING, "🖥️")
        for c in (self.card_scans, self.card_open, self.card_hosts):
            c.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            cards_row.addWidget(c)
        root.addLayout(cards_row)

        # ── Info banner ──────────────────────────────────────────
        info = QFrame()
        info.setObjectName("card")
        info_layout = QHBoxLayout(info)
        info_layout.setContentsMargins(18, 14, 18, 14)
        icon_l = QLabel("ℹ️")
        icon_l.setFont(QFont("Segoe UI Emoji", 14))
        info_layout.addWidget(icon_l)
        info_text = QLabel(
            "Use the <b>Scanner</b> tab to run port scans. "
            "Results are saved automatically in <b>History</b>. "
            "You can export results to CSV, JSON, or TXT."
        )
        info_text.setWordWrap(True)
        info_text.setStyleSheet(f"color: {C_TEXT_DIM};")
        info_layout.addWidget(info_text, 1)
        root.addWidget(info)

        # ── Recent scans table ───────────────────────────────────
        recent_label = QLabel("Recent Scans")
        recent_label.setStyleSheet(
            f"font-size: 15px; font-weight: bold; color: {C_TEXT};"
        )
        root.addWidget(recent_label)

        self.recent_table = QTableWidget(0, 5)
        self.recent_table.setHorizontalHeaderLabels(
            ["Target", "Open Ports", "Total Scanned", "Duration", "Date/Time"]
        )
        self.recent_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.recent_table.setAlternatingRowColors(True)
        self.recent_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.recent_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.recent_table.verticalHeader().setVisible(False)
        self.recent_table.setMinimumHeight(200)
        root.addWidget(self.recent_table)

        root.addStretch()

    def add_recent_scan(self, target: str, open_count: int,
                        total: int, duration: float, timestamp: str):
        self._total_scans += 1
        self._open_ports += open_count
        self._hosts_scanned += 1

        self.card_scans.update_value(str(self._total_scans))
        self.card_open.update_value(str(self._open_ports))
        self.card_hosts.update_value(str(self._hosts_scanned))

        row = self.recent_table.rowCount()
        self.recent_table.insertRow(row)
        items = [target, str(open_count), str(total),
                 f"{duration}s", timestamp]
        for col, text in enumerate(items):
            item = QTableWidgetItem(text)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if col == 1 and open_count > 0:
                item.setForeground(__import__("PyQt6.QtGui", fromlist=["QColor"]).QColor(C_SUCCESS))
            self.recent_table.setItem(row, col, item)

        # keep newest at top
        self.recent_table.scrollToTop()
