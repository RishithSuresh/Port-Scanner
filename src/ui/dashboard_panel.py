"""
Dashboard panel – overview stats, system info, and recent scans.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QSizePolicy,
    QScrollArea
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QColor

from src.core.network import get_system_info
from src.ui.styles import (
    C_SUCCESS, C_ACCENT, C_WARNING, C_DANGER, C_TEXT_DIM,
    C_BORDER, C_TEXT, C_SURFACE, C_CARD, C_PURPLE
)


class StatCard(QFrame):
    """A KPI card with coloured left border, icon, value, and label."""

    def __init__(self, label: str, value: str, color: str,
                 icon: str = "", card_name: str = "card"):
        super().__init__()
        self.setObjectName(card_name)
        self.setMinimumHeight(108)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(6)

        # Icon + spacer row
        top = QHBoxLayout()
        icon_lbl = QLabel(icon)
        icon_lbl.setFont(QFont("Segoe UI Emoji", 18))
        icon_lbl.setStyleSheet("background:transparent;")
        top.addWidget(icon_lbl)
        top.addStretch()
        layout.addLayout(top)

        # Value
        val_lbl = QLabel(value)
        val_lbl.setObjectName("card_value")
        val_lbl.setStyleSheet(
            f"color:{color}; font-size:32px; font-weight:700; background:transparent;"
        )
        self.value_label = val_lbl
        layout.addWidget(val_lbl)

        # Label
        lbl = QLabel(label.upper())
        lbl.setObjectName("card_label")
        lbl.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:10px; font-weight:700; "
            f"letter-spacing:1.5px; background:transparent;"
        )
        layout.addWidget(lbl)

    def update_value(self, v: str):
        self.value_label.setText(v)


class DashboardPanel(QWidget):
    request_scan = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._total_scans = 0
        self._open_ports  = 0
        self._build_ui()

    def _build_ui(self):
        # Wrap everything in a scroll area so it never clips
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        root = QVBoxLayout(container)
        root.setContentsMargins(32, 28, 32, 28)
        root.setSpacing(22)

        # ── Page header ──────────────────────────────────────────
        hdr_row = QHBoxLayout()
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title = QLabel("Dashboard")
        title.setObjectName("section_title")

        info = get_system_info()
        sub = QLabel(
            f"Host: <b>{info['hostname']}</b>  ·  "
            f"OS: <b>{info['os']}</b>  ·  "
            f"Mode: <b style='color:{C_SUCCESS};'>Local-Only</b>"
        )
        sub.setObjectName("section_sub")
        sub.setStyleSheet(f"color:{C_TEXT_DIM}; font-size:12px;")
        title_col.addWidget(title)
        title_col.addWidget(sub)
        hdr_row.addLayout(title_col, 1)

        sec_badge = QLabel("🛡️  SECURE · LOCAL ONLY")
        sec_badge.setStyleSheet(
            f"background:{C_SUCCESS}18; color:{C_SUCCESS}; "
            f"border:1px solid {C_SUCCESS}55; border-radius:6px; "
            f"padding:5px 14px; font-size:11px; font-weight:700; "
            f"letter-spacing:0.8px;"
        )
        hdr_row.addWidget(sec_badge)
        root.addLayout(hdr_row)

        # ── KPI stat cards ───────────────────────────────────────
        cards_row = QHBoxLayout()
        cards_row.setSpacing(14)
        self.card_scans = StatCard("Sessions Run",    "0", C_ACCENT,   "🔍", "accent_card")
        self.card_open  = StatCard("Open Ports Found","0", C_SUCCESS,  "🟢", "success_card")
        self.card_secure= StatCard("Security Mode",   "ON",C_SUCCESS,  "🔒", "security_card")
        for c in (self.card_scans, self.card_open, self.card_secure):
            cards_row.addWidget(c)
        root.addLayout(cards_row)

        # ── System information panel ─────────────────────────────
        sys_label = QLabel("SYSTEM INFORMATION")
        sys_label.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:10px; font-weight:700; "
            f"letter-spacing:1.5px; background:transparent;"
        )
        root.addWidget(sys_label)

        sys_card = QFrame()
        sys_card.setObjectName("card")
        sys_l = QVBoxLayout(sys_card)
        sys_l.setContentsMargins(22, 18, 22, 18)
        sys_l.setSpacing(0)

        fields = [
            ("Hostname",       info["hostname"]),
            ("Primary IP",     info["primary_ip"]),
            ("All Local IPs",  info["all_ips"]),
            ("Operating System", info["os"]),
            ("Architecture",   info["machine"]),
            ("Scan Policy",    "Local system only — remote scanning disabled"),
        ]
        for i, (key, val) in enumerate(fields):
            row_w = QFrame()
            row_w.setStyleSheet(
                f"background:{'transparent' if i % 2 == 0 else '#FFFFFF08'}; "
                f"border-radius:4px;"
            )
            row_l = QHBoxLayout(row_w)
            row_l.setContentsMargins(8, 8, 8, 8)

            k_lbl = QLabel(key.upper())
            k_lbl.setObjectName("sys_key")
            k_lbl.setFixedWidth(160)
            k_lbl.setStyleSheet(
                f"color:{C_TEXT_DIM}; font-size:10px; font-weight:700; "
                f"letter-spacing:1px; background:transparent;"
            )

            v_lbl = QLabel(val)
            v_lbl.setObjectName("sys_val")
            v_lbl.setWordWrap(True)
            color = C_SUCCESS if key == "Scan Policy" else C_TEXT
            v_lbl.setStyleSheet(
                f"color:{color}; font-size:12px; background:transparent;"
            )

            row_l.addWidget(k_lbl)
            row_l.addWidget(v_lbl, 1)
            sys_l.addWidget(row_w)

        root.addWidget(sys_card)

        # ── Recent scans ─────────────────────────────────────────
        recent_label = QLabel("RECENT SCAN SESSIONS")
        recent_label.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:10px; font-weight:700; "
            f"letter-spacing:1.5px; background:transparent;"
        )
        root.addWidget(recent_label)

        self.recent_table = QTableWidget(0, 5)
        self.recent_table.setHorizontalHeaderLabels([
            "Target (Local)", "Open Ports", "Total Scanned", "Duration", "Date / Time"
        ])
        hdr = self.recent_table.horizontalHeader()
        hdr.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.recent_table.setAlternatingRowColors(True)
        self.recent_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.recent_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.recent_table.verticalHeader().setVisible(False)
        self.recent_table.setMinimumHeight(180)
        root.addWidget(self.recent_table)
        root.addStretch()

        scroll.setWidget(container)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    # ──────────────────────────────────────────────────────────
    def add_recent_scan(self, target: str, open_count: int,
                        total: int, duration: float, timestamp: str):
        self._total_scans += 1
        self._open_ports  += open_count
        self.card_scans.update_value(str(self._total_scans))
        self.card_open.update_value(str(self._open_ports))

        row = self.recent_table.rowCount()
        self.recent_table.insertRow(row)
        data = [target, str(open_count), str(total), f"{duration}s", timestamp]
        for col, text in enumerate(data):
            item = QTableWidgetItem(text)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if col == 1 and open_count > 0:
                item.setForeground(QColor(C_SUCCESS))
                item.setText(f"● {text}")
            self.recent_table.setItem(row, col, item)
        self.recent_table.scrollToTop()
