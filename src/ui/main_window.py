"""
Main application window – professional sidebar navigation + security header.
"""
import datetime
import socket
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QStackedWidget, QStatusBar,
    QSizePolicy, QFrame, QSpacerItem
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from src.ui.styles import (
    STYLESHEET, C_ACCENT, C_TEXT_DIM, C_SUCCESS,
    C_SIDEBAR, C_BORDER, C_SURFACE, C_CARD, C_WARNING, C_TEXT
)
from src.ui.dashboard_panel import DashboardPanel
from src.ui.scanner_panel import ScannerPanel
from src.ui.history_panel import HistoryPanel
from src.ui.settings_panel import SettingsPanel
from src.core.scanner import ScanResult
from src.core.network import get_system_info


NAV_ITEMS = [
    ("🏠", "Dashboard", 0),
    ("🔍", "Scanner",   1),
    ("📋", "History",   2),
    ("⚙️", "Settings",  3),
]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NetScan Pro  ·  Local System Analyser")
        self.resize(1300, 820)
        self.setMinimumSize(960, 640)
        self._nav_buttons: list[QPushButton] = []
        self._build_ui()
        self.setStyleSheet(STYLESHEET)
        self.scanner.scan_completed.connect(self._on_scan_completed)
        self._navigate(0)

    # ──────────────────────────────────────────────────────────
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_row = QHBoxLayout(central)
        main_row.setContentsMargins(0, 0, 0, 0)
        main_row.setSpacing(0)

        # ── Sidebar ───────────────────────────────────────────
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        sb = QVBoxLayout(sidebar)
        sb.setContentsMargins(0, 0, 0, 0)
        sb.setSpacing(0)

        # Logo block
        logo_block = QWidget()
        logo_block.setStyleSheet(
            f"background:{C_SIDEBAR}; border-bottom:1px solid {C_BORDER};"
        )
        lb = QVBoxLayout(logo_block)
        lb.setContentsMargins(18, 22, 18, 18)
        lb.setSpacing(4)

        logo_icon = QLabel("⬡")
        logo_icon.setFont(QFont("Segoe UI Emoji", 28))
        logo_icon.setStyleSheet(f"color:{C_ACCENT}; background:transparent;")
        lb.addWidget(logo_icon)

        logo_name = QLabel("NetScan Pro")
        logo_name.setStyleSheet(
            f"color:{C_ACCENT}; font-size:17px; font-weight:700; "
            f"letter-spacing:0.5px; background:transparent;"
        )
        lb.addWidget(logo_name)

        logo_sub = QLabel("LOCAL SYSTEM ANALYSER")
        logo_sub.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:8px; font-weight:700; "
            f"letter-spacing:2.5px; background:transparent;"
        )
        lb.addWidget(logo_sub)

        # Security mode badge in sidebar
        sec_badge = QLabel("🔒  SECURE MODE")
        sec_badge.setStyleSheet(
            f"background:{C_SUCCESS}18; color:{C_SUCCESS}; "
            f"border:1px solid {C_SUCCESS}44; border-radius:5px; "
            f"padding:4px 10px; font-size:9px; font-weight:700; "
            f"letter-spacing:1px; margin-top:6px;"
        )
        lb.addWidget(sec_badge)
        sb.addWidget(logo_block)

        sb.addSpacerItem(QSpacerItem(0, 10))

        # Nav section label
        nav_hdr = QLabel("  NAVIGATION")
        nav_hdr.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:8px; font-weight:700; "
            f"letter-spacing:2px; padding:8px 18px 4px 18px; background:transparent;"
        )
        sb.addWidget(nav_hdr)

        # Nav buttons
        for icon, label, idx in NAV_ITEMS:
            btn = QPushButton(f"   {icon}    {label}")
            btn.setObjectName("nav_btn")
            btn.setFixedHeight(48)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _checked, i=idx: self._navigate(i))
            sb.addWidget(btn)
            self._nav_buttons.append(btn)

        sb.addStretch()

        # Divider
        div = QFrame()
        div.setFrameShape(QFrame.Shape.HLine)
        div.setStyleSheet(f"color:{C_BORDER}; background:{C_BORDER}; max-height:1px;")
        sb.addWidget(div)

        # Sidebar footer
        sysinfo = get_system_info()
        footer_host = QLabel(f"  🖥  {sysinfo['hostname']}")
        footer_host.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:10px; padding:6px 14px 2px 14px; "
            f"background:transparent;"
        )
        footer_ip = QLabel(f"  📡  {sysinfo['primary_ip']}")
        footer_ip.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:10px; padding:2px 14px; "
            f"background:transparent;"
        )
        ver = QLabel("  v1.0.0  ·  © 2026 NetScan Pro")
        ver.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:9px; padding:2px 14px 12px 14px; "
            f"background:transparent;"
        )
        sb.addWidget(footer_host)
        sb.addWidget(footer_ip)
        sb.addWidget(ver)
        main_row.addWidget(sidebar)

        # ── Right side: security strip + content ──────────────
        right_col = QWidget()
        right_col.setObjectName("content_area")
        rc = QVBoxLayout(right_col)
        rc.setContentsMargins(0, 0, 0, 0)
        rc.setSpacing(0)

        # Security strip
        sec_strip = QWidget()
        sec_strip.setObjectName("security_strip")
        ss_l = QHBoxLayout(sec_strip)
        ss_l.setContentsMargins(20, 0, 20, 0)
        ss_l.setSpacing(8)

        lock_lbl = QLabel("🔒")
        lock_lbl.setFont(QFont("Segoe UI Emoji", 11))
        lock_lbl.setStyleSheet("background:transparent;")
        ss_l.addWidget(lock_lbl)

        sec_text = QLabel(
            "Security Mode Active  —  All scan operations are restricted to "
            "this local machine only.  External targets are blocked."
        )
        sec_text.setObjectName("security_strip_label")
        ss_l.addWidget(sec_text, 1)

        host_lbl = QLabel(f"{sysinfo['hostname']}  ·  {sysinfo['primary_ip']}")
        host_lbl.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:11px; background:transparent;"
        )
        ss_l.addWidget(host_lbl)
        rc.addWidget(sec_strip)

        # Stacked pages
        self.stack    = QStackedWidget()
        self.dashboard = DashboardPanel()
        self.scanner   = ScannerPanel()
        self.history   = HistoryPanel()
        self.settings  = SettingsPanel()
        self.stack.addWidget(self.dashboard)
        self.stack.addWidget(self.scanner)
        self.stack.addWidget(self.history)
        self.stack.addWidget(self.settings)
        rc.addWidget(self.stack, 1)
        main_row.addWidget(right_col, 1)

        # ── Status bar ────────────────────────────────────────
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self._status_left = QLabel("  Ready")
        self._status_left.setStyleSheet(f"color:{C_TEXT_DIM};")
        self.status_bar.addWidget(self._status_left)

        self._status_right = QLabel("🟢  Secure  ·  Local Only")
        self._status_right.setStyleSheet(f"color:{C_SUCCESS}; font-weight:600;")
        self.status_bar.addPermanentWidget(self._status_right)

    # ──────────────────────────────────────────────────────────
    def _navigate(self, index: int):
        self.stack.setCurrentIndex(index)
        labels = [item[1] for item in NAV_ITEMS]
        for i, btn in enumerate(self._nav_buttons):
            btn.setProperty("active", "true" if i == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        self._status_left.setText(f"  {labels[index]}")

    # ──────────────────────────────────────────────────────────
    def _on_scan_completed(self, result: ScanResult):
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        open_c = len(result.open_ports)

        self.dashboard.add_recent_scan(
            target=result.target,
            open_count=open_c,
            total=result.total_scanned,
            duration=result.duration_seconds,
            timestamp=ts,
        )
        self.history.add_record({
            "target":        result.target,
            "open_ports":    open_c,
            "total_scanned": result.total_scanned,
            "duration":      result.duration_seconds,
            "scan_type":     "Local Scan",
            "timestamp":     ts,
        })

        color = C_SUCCESS if open_c == 0 else C_WARNING
        self._status_right.setText(
            f"✔  Last scan: {result.target}  ·  {open_c} open port(s)"
        )
        self._status_right.setStyleSheet(f"color:{color}; font-weight:600;")
