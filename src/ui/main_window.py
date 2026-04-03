"""
Main application window with professional sidebar navigation.
"""
import datetime
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QStackedWidget, QStatusBar,
    QSizePolicy, QFrame, QSpacerItem
)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QFont, QIcon, QColor

from src.ui.styles import (STYLESHEET, C_ACCENT, C_TEXT_DIM,
                            C_SUCCESS, C_DANGER, C_SIDEBAR, C_BORDER)
from src.ui.dashboard_panel import DashboardPanel
from src.ui.scanner_panel import ScannerPanel
from src.ui.history_panel import HistoryPanel
from src.ui.settings_panel import SettingsPanel
from src.core.scanner import ScanResult


NAV_ITEMS = [
    ("🏠", "Dashboard",  0),
    ("🔍", "Scanner",    1),
    ("📋", "History",    2),
    ("⚙️", "Settings",   3),
]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NetScan Pro")
        self.resize(1280, 800)
        self.setMinimumSize(900, 600)
        self._nav_buttons: list[QPushButton] = []
        self._build_ui()
        self._apply_stylesheet()
        self._connect_signals()
        self._navigate(0)

    # ──────────────────────────────────────────────────────────
    # Build
    # ──────────────────────────────────────────────────────────
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        outer = QHBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # ── Sidebar ───────────────────────────────────────────
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(0, 0, 0, 0)
        sb_layout.setSpacing(0)

        # Logo block
        logo_block = QWidget()
        logo_block.setStyleSheet(f"background:{C_SIDEBAR}; border-bottom:1px solid {C_BORDER};")
        logo_l = QVBoxLayout(logo_block)
        logo_l.setContentsMargins(16, 20, 16, 16)

        logo_icon = QLabel("⬡")
        logo_icon.setFont(QFont("Segoe UI Emoji", 26))
        logo_icon.setStyleSheet(f"color:{C_ACCENT}; background:transparent;")
        logo_l.addWidget(logo_icon)

        logo_name = QLabel("NetScan Pro")
        logo_name.setObjectName("sidebar_logo_label")
        logo_name.setStyleSheet(
            f"color:{C_ACCENT}; font-size:17px; font-weight:bold; "
            f"letter-spacing:1px; background:transparent;"
        )
        logo_l.addWidget(logo_name)

        logo_sub = QLabel("NETWORK SECURITY TOOLKIT")
        logo_sub.setObjectName("sidebar_sub_label")
        logo_sub.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:9px; letter-spacing:2px; background:transparent;"
        )
        logo_l.addWidget(logo_sub)
        sb_layout.addWidget(logo_block)

        # Spacer
        sb_layout.addSpacerItem(QSpacerItem(0, 12))

        # Nav section label
        nav_lbl = QLabel("  NAVIGATION")
        nav_lbl.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:9px; font-weight:bold; "
            f"letter-spacing:2px; padding:6px 16px; background:transparent;"
        )
        sb_layout.addWidget(nav_lbl)

        # Nav buttons
        for icon, label, idx in NAV_ITEMS:
            btn = QPushButton(f"  {icon}   {label}")
            btn.setObjectName("nav_btn")
            btn.setFixedHeight(46)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, i=idx: self._navigate(i))
            sb_layout.addWidget(btn)
            self._nav_buttons.append(btn)

        sb_layout.addStretch()

        # Version tag at bottom
        ver = QLabel("v1.0.0")
        ver.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:10px; padding:8px 16px; background:transparent;"
        )
        sb_layout.addWidget(ver)

        outer.addWidget(sidebar)

        # ── Content stack ─────────────────────────────────────
        content_wrapper = QWidget()
        content_wrapper.setObjectName("content_area")
        cw_layout = QVBoxLayout(content_wrapper)
        cw_layout.setContentsMargins(0, 0, 0, 0)
        cw_layout.setSpacing(0)

        self.stack = QStackedWidget()
        self.dashboard  = DashboardPanel()
        self.scanner    = ScannerPanel()
        self.history    = HistoryPanel()
        self.settings   = SettingsPanel()
        self.stack.addWidget(self.dashboard)
        self.stack.addWidget(self.scanner)
        self.stack.addWidget(self.history)
        self.stack.addWidget(self.settings)
        cw_layout.addWidget(self.stack, 1)
        outer.addWidget(content_wrapper, 1)

        # ── Status bar ────────────────────────────────────────
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self._status_permanent = QLabel("● Ready")
        self._status_permanent.setStyleSheet(f"color:{C_SUCCESS};")
        self.status_bar.addPermanentWidget(self._status_permanent)

    def _apply_stylesheet(self):
        self.setStyleSheet(STYLESHEET)

    def _connect_signals(self):
        self.scanner.scan_completed.connect(self._on_scan_completed)

    # ──────────────────────────────────────────────────────────
    # Navigation
    # ──────────────────────────────────────────────────────────
    def _navigate(self, index: int):
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self._nav_buttons):
            btn.setProperty("active", "true" if i == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        labels = [item[1] for item in NAV_ITEMS]
        self.status_bar.showMessage(f"  {labels[index]}")

    # ──────────────────────────────────────────────────────────
    # Scan completion
    # ──────────────────────────────────────────────────────────
    def _on_scan_completed(self, result: ScanResult):
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        open_c = len(result.open_ports)

        # Update dashboard
        self.dashboard.add_recent_scan(
            target=result.target,
            open_count=open_c,
            total=result.total_scanned,
            duration=result.duration_seconds,
            timestamp=ts
        )

        # Update history
        self.history.add_record({
            "target":        result.target,
            "open_ports":    open_c,
            "total_scanned": result.total_scanned,
            "duration":      result.duration_seconds,
            "scan_type":     "N/A",
            "timestamp":     ts,
        })

        self._status_permanent.setText(
            f"● Last scan: {result.target} — {open_c} open port(s)"
        )
        self._status_permanent.setStyleSheet(
            f"color:{'#3FB950' if open_c == 0 else '#D29922'};"
        )
