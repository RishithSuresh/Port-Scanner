"""
Scanner panel – main port-scanning interface.
Scanning is RESTRICTED to the local machine only.
"""
import datetime
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QSpinBox, QProgressBar, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QGroupBox, QCheckBox, QFileDialog, QMessageBox,
    QSizePolicy, QLineEdit
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QColor, QFont

from src.core.scanner import ScanWorker, PortResult, ScanResult
from src.core.services import get_port_list, get_service_info
from src.core.network import get_local_ip_list, is_local_target
from src.ui.styles import (
    C_SUCCESS, C_WARNING, C_DANGER, C_ACCENT, C_ACCENT2,
    C_TEXT_DIM, C_TEXT, C_BORDER, C_SURFACE, C_CARD,
    LOCK_BADGE, BLOCK_BADGE
)
from src.utils.exporter import export


class ScannerPanel(QWidget):
    scan_completed = pyqtSignal(object)   # ScanResult → Dashboard / History

    def __init__(self, parent=None):
        super().__init__(parent)
        self._worker: ScanWorker | None = None
        self._thread: QThread | None = None
        self._last_result: ScanResult | None = None
        self._build_ui()

    # ──────────────────────────────────────────────────────────
    # UI Construction
    # ──────────────────────────────────────────────────────────
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 28, 32, 28)
        root.setSpacing(18)

        # ── Page header ───────────────────────────────────────
        hdr_row = QHBoxLayout()
        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title = QLabel("Port Scanner")
        title.setObjectName("section_title")
        sub = QLabel("Analyse open ports and running services on your local machine.")
        sub.setObjectName("section_sub")
        title_col.addWidget(title)
        title_col.addWidget(sub)
        hdr_row.addLayout(title_col, 1)

        # Security lock badge (top-right)
        lock_lbl = QLabel("🔒  LOCAL SYSTEM ONLY")
        lock_lbl.setStyleSheet(LOCK_BADGE)
        lock_lbl.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        hdr_row.addWidget(lock_lbl)
        root.addLayout(hdr_row)

        # ── Security notice ────────────────────────────────────
        sec_banner = QFrame()
        sec_banner.setObjectName("info_banner")
        sb_l = QHBoxLayout(sec_banner)
        sb_l.setContentsMargins(16, 10, 16, 10)
        sb_l.setSpacing(10)
        sec_icon = QLabel("🛡️")
        sec_icon.setFont(QFont("Segoe UI Emoji", 13))
        sec_icon.setStyleSheet("background:transparent;")
        sb_l.addWidget(sec_icon)
        sec_txt = QLabel(
            "<b>Security Policy:</b>  This tool is restricted to scanning "
            "<b>your local system only</b>. Scanning external IPs or remote "
            "hosts is blocked to prevent misuse."
        )
        sec_txt.setWordWrap(True)
        sec_txt.setStyleSheet(f"color:{C_TEXT_DIM}; background:transparent; font-size:12px;")
        sb_l.addWidget(sec_txt, 1)
        root.addWidget(sec_banner)

        # ── Configuration card ─────────────────────────────────
        cfg = QFrame()
        cfg.setObjectName("card")
        cfg_layout = QVBoxLayout(cfg)
        cfg_layout.setContentsMargins(22, 20, 22, 20)
        cfg_layout.setSpacing(16)

        # Row 1: Target selector + scan type
        row1 = QHBoxLayout()
        row1.setSpacing(14)

        tgt_grp = QGroupBox("TARGET  —  YOUR LOCAL MACHINE")
        tgt_l = QHBoxLayout(tgt_grp)
        tgt_l.setSpacing(8)

        self.target_combo = QComboBox()
        self.target_combo.setEditable(False)
        self.target_combo.setMinimumWidth(220)
        self.target_combo.setToolTip(
            "Select one of your machine's local IP addresses.\n"
            "Only local targets are permitted."
        )
        self._populate_targets()

        refresh_btn = QPushButton("⟳")
        refresh_btn.setObjectName("ghost_btn")
        refresh_btn.setFixedWidth(36)
        refresh_btn.setToolTip("Refresh local IP list")
        refresh_btn.clicked.connect(self._populate_targets)

        tgt_l.addWidget(self.target_combo, 1)
        tgt_l.addWidget(refresh_btn)
        row1.addWidget(tgt_grp, 2)

        type_grp = QGroupBox("SCAN TYPE")
        type_l = QHBoxLayout(type_grp)
        self.scan_type_combo = QComboBox()
        self.scan_type_combo.addItems([
            "Quick Scan",
            "Full Scan  (1–65535)",
            "Vulnerability Scan",
            "Custom Range",
            "Custom Ports",
        ])
        self.scan_type_combo.currentTextChanged.connect(self._on_scan_type_changed)
        type_l.addWidget(self.scan_type_combo)
        row1.addWidget(type_grp, 1)

        cfg_layout.addLayout(row1)

        # Row 2: Port range / custom + threads + timeout
        row2 = QHBoxLayout()
        row2.setSpacing(14)

        range_grp = QGroupBox("PORT RANGE")
        range_l = QHBoxLayout(range_grp)
        range_l.setSpacing(8)

        self.port_from = QSpinBox()
        self.port_from.setRange(1, 65535)
        self.port_from.setValue(1)
        self.port_from.setMinimumWidth(75)

        self.lbl_to = QLabel("to")
        self.lbl_to.setStyleSheet(f"color:{C_TEXT_DIM}; background:transparent;")

        self.port_to = QSpinBox()
        self.port_to.setRange(1, 65535)
        self.port_to.setValue(1024)
        self.port_to.setMinimumWidth(75)

        self.custom_ports_input = QLineEdit()
        self.custom_ports_input.setPlaceholderText("e.g. 22,80,443,8000-8100")
        self.custom_ports_input.setVisible(False)

        range_l.addWidget(self.port_from)
        range_l.addWidget(self.lbl_to)
        range_l.addWidget(self.port_to)
        range_l.addWidget(self.custom_ports_input)
        row2.addWidget(range_grp, 2)

        threads_grp = QGroupBox("THREADS")
        threads_l = QHBoxLayout(threads_grp)
        self.threads_spin = QSpinBox()
        self.threads_spin.setRange(1, 500)
        self.threads_spin.setValue(200)
        self.threads_spin.setMinimumWidth(70)
        threads_l.addWidget(self.threads_spin)
        row2.addWidget(threads_grp)

        timeout_grp = QGroupBox("TIMEOUT (s)")
        timeout_l = QHBoxLayout(timeout_grp)
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(1, 30)
        self.timeout_spin.setValue(1)
        self.timeout_spin.setMinimumWidth(65)
        timeout_l.addWidget(self.timeout_spin)
        row2.addWidget(timeout_grp)

        cfg_layout.addLayout(row2)

        # Row 3: Options + action buttons
        row3 = QHBoxLayout()
        row3.setSpacing(12)

        self.banner_check = QCheckBox("Grab Service Banners")
        self.banner_check.setChecked(True)
        self.banner_check.setToolTip(
            "Attempt to read the first response bytes from open ports\n"
            "to identify the running service."
        )
        row3.addWidget(self.banner_check)
        row3.addStretch()

        self.scan_btn = QPushButton("▶   Start Scan")
        self.scan_btn.setObjectName("primary_btn")
        self.scan_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.scan_btn.clicked.connect(self.start_scan)

        self.stop_btn = QPushButton("⬛   Stop")
        self.stop_btn.setObjectName("danger_btn")
        self.stop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stop_btn.clicked.connect(self.stop_scan)
        self.stop_btn.setEnabled(False)

        self.export_btn = QPushButton("⬇   Export Results")
        self.export_btn.setObjectName("ghost_btn")
        self.export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_btn.clicked.connect(self.export_results)
        self.export_btn.setEnabled(False)

        row3.addWidget(self.scan_btn)
        row3.addWidget(self.stop_btn)
        row3.addWidget(self.export_btn)
        cfg_layout.addLayout(row3)
        root.addWidget(cfg)

        # ── Progress section ───────────────────────────────────
        prog_frame = QFrame()
        prog_frame.setObjectName("card")
        prog_layout = QVBoxLayout(prog_frame)
        prog_layout.setContentsMargins(20, 14, 20, 14)
        prog_layout.setSpacing(8)

        status_row = QHBoxLayout()
        self.status_label = QLabel("Ready — select a target and press  ▶ Start Scan")
        self.status_label.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:12px; background:transparent;"
        )
        status_row.addWidget(self.status_label, 1)

        self.pct_label = QLabel("0%")
        self.pct_label.setStyleSheet(
            f"color:{C_ACCENT}; font-size:12px; font-weight:700; background:transparent;"
        )
        status_row.addWidget(self.pct_label)
        prog_layout.addLayout(status_row)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(18)
        prog_layout.addWidget(self.progress_bar)
        root.addWidget(prog_frame)

        # ── Summary badges ─────────────────────────────────────
        summary_row = QHBoxLayout()
        summary_row.setSpacing(10)
        self.lbl_open  = self._badge("● Open: 0",      C_SUCCESS)
        self.lbl_total = self._badge("⬡ Scanned: 0",   C_ACCENT)
        self.lbl_time  = self._badge("⏱  Time: —",     C_TEXT_DIM)
        self.lbl_target = self._badge("🖥  Target: —",  C_WARNING)
        for w in (self.lbl_open, self.lbl_total, self.lbl_time, self.lbl_target):
            summary_row.addWidget(w)
        summary_row.addStretch()
        root.addLayout(summary_row)

        # ── Results table ──────────────────────────────────────
        tbl_label = QLabel("DISCOVERED OPEN PORTS")
        tbl_label.setStyleSheet(
            f"color:{C_TEXT_DIM}; font-size:10px; font-weight:700; "
            f"letter-spacing:1.5px; background:transparent;"
        )
        root.addWidget(tbl_label)

        self.results_table = QTableWidget(0, 6)
        self.results_table.setHorizontalHeaderLabels([
            "Port", "State", "Service", "Description", "Response (ms)", "Banner"
        ])
        hdr = self.results_table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        self.results_table.setAlternatingRowColors(True)
        self.results_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.results_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.results_table.verticalHeader().setVisible(False)
        self.results_table.setShowGrid(True)
        root.addWidget(self.results_table, 1)

    # ──────────────────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────────────────
    def _badge(self, text: str, color: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet(
            f"background:{color}1A; color:{color}; border:1px solid {color}44; "
            f"border-radius:5px; padding:4px 12px; font-size:12px; font-weight:700;"
        )
        return lbl

    def _populate_targets(self):
        """Refresh the target combo box with current local IPs."""
        self.target_combo.clear()
        ips = get_local_ip_list()
        for ip in ips:
            self.target_combo.addItem(f"🖥  {ip}", userData=ip)

    def _on_scan_type_changed(self, text: str):
        is_range  = "Custom Range"  in text
        is_custom = "Custom Ports"  in text
        self.port_from.setVisible(is_range)
        self.lbl_to.setVisible(is_range)
        self.port_to.setVisible(is_range)
        self.custom_ports_input.setVisible(is_custom)

    # ──────────────────────────────────────────────────────────
    # Scan lifecycle
    # ──────────────────────────────────────────────────────────
    def start_scan(self):
        # Get the raw IP stored in combo userData
        target = self.target_combo.currentData()
        if not target:
            target = self.target_combo.currentText().replace("🖥  ", "").strip()

        if not target:
            QMessageBox.warning(self, "No Target Selected",
                                "Please select a target from the dropdown.")
            return

        # ── SECURITY GATE ──────────────────────────────────────
        if not is_local_target(target):
            msg = QMessageBox(self)
            msg.setWindowTitle("Access Blocked — Remote Target Detected")
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.setText(
                f"<b>🔒  Scan Blocked</b><br><br>"
                f"The target <b>{target}</b> does not belong to this machine.<br><br>"
                "NetScan Pro is designed exclusively for scanning your "
                "<b>local system</b>. Scanning remote or external hosts "
                "is disabled for security and ethical compliance."
            )
            msg.setStandardButtons(QMessageBox.StandardButton.Ok)
            msg.exec()
            return
        # ── END SECURITY GATE ──────────────────────────────────

        scan_type = self.scan_type_combo.currentText()
        ports = get_port_list(
            scan_type.split("  ")[0],   # strip display annotations
            start=self.port_from.value(),
            end=self.port_to.value(),
            custom=self.custom_ports_input.text()
        )
        if not ports:
            QMessageBox.warning(self, "No Ports",
                                "The port list is empty. Check your configuration.")
            return

        # Reset UI
        self.results_table.setRowCount(0)
        self.progress_bar.setMaximum(len(ports))
        self.progress_bar.setValue(0)
        self.pct_label.setText("0%")
        self.lbl_open.setText("● Open: 0")
        self.lbl_total.setText(f"⬡ Scanned: 0 / {len(ports)}")
        self.lbl_time.setText("⏱  Time: —")
        self.lbl_target.setText(f"🖥  Target: {target}")
        self.scan_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.export_btn.setEnabled(False)
        self.status_label.setText(f"Initialising scan on {target}…")

        # Worker + QThread
        self._worker = ScanWorker(
            target=target,
            ports=ports,
            timeout=self.timeout_spin.value(),
            max_threads=self.threads_spin.value(),
            grab_banners=self.banner_check.isChecked()
        )
        self._thread = QThread()
        self._worker.moveToThread(self._thread)

        self._thread.started.connect(self._worker.run)
        self._worker.progress.connect(self._on_progress)
        self._worker.port_found.connect(self._on_port_found)
        self._worker.finished.connect(self._on_finished)
        self._worker.status_update.connect(self.status_label.setText)
        self._worker.finished.connect(self._thread.quit)
        self._worker.finished.connect(self._worker.deleteLater)
        self._thread.finished.connect(self._thread.deleteLater)

        self._thread.start()

    def stop_scan(self):
        if self._worker:
            self._worker.stop()
            self.status_label.setText("⏹  Stopping scan… please wait.")
            self.stop_btn.setEnabled(False)

    # ──────────────────────────────────────────────────────────
    # Signal handlers
    # ──────────────────────────────────────────────────────────
    def _on_progress(self, scanned: int, total: int):
        self.progress_bar.setValue(scanned)
        pct = int(scanned / total * 100) if total else 0
        self.pct_label.setText(f"{pct}%")
        self.lbl_total.setText(f"⬡ Scanned: {scanned} / {total}")

    def _on_port_found(self, port_res: PortResult):
        row = self.results_table.rowCount()
        self.results_table.insertRow(row)
        _, description = get_service_info(port_res.port)
        service = port_res.service or get_service_info(port_res.port)[0]

        data = [
            str(port_res.port),
            "● OPEN",
            service,
            description,
            f"{port_res.response_ms} ms",
            port_res.banner,
        ]
        for col, text in enumerate(data):
            item = QTableWidgetItem(text)
            item.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
            if col == 0:
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item.setForeground(QColor(C_ACCENT))
                font = QFont("Segoe UI", 12)
                font.setBold(True)
                item.setFont(font)
            elif col == 1:
                item.setForeground(QColor(C_SUCCESS))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                font = QFont()
                font.setBold(True)
                item.setFont(font)
            elif col == 4:
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item.setForeground(QColor(C_TEXT_DIM))
            self.results_table.setItem(row, col, item)

        self.lbl_open.setText(f"● Open: {self.results_table.rowCount()}")
        self.results_table.scrollToBottom()

    def _on_finished(self, result: ScanResult):
        self._last_result = result
        self.scan_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.export_btn.setEnabled(bool(result.open_ports))

        if result.error:
            self.status_label.setText(f"⚠  Error: {result.error}")
        else:
            open_c = len(result.open_ports)
            self.status_label.setText(
                f"✔  Scan complete — {open_c} open port(s) found "
                f"out of {result.total_scanned} scanned"
            )
            self.lbl_open.setText(f"● Open: {open_c}")
            self.lbl_time.setText(f"⏱  Time: {result.duration_seconds}s")
            self.pct_label.setText("100%")

        self.scan_completed.emit(result)

    def export_results(self):
        if not self._last_result:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Scan Results", "",
            "CSV Files (*.csv);;JSON Files (*.json);;Text Report (*.txt)"
        )
        if path:
            try:
                export(self._last_result, path)
                QMessageBox.information(
                    self, "Export Successful",
                    f"Results saved to:\n{path}"
                )
            except Exception as e:
                QMessageBox.critical(self, "Export Failed", str(e))
