"""
Scanner panel – main port-scanning interface.
"""
import datetime
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QSpinBox, QProgressBar, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QGroupBox, QCheckBox, QFileDialog, QMessageBox,
    QSizePolicy, QApplication
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QColor, QFont

from src.core.scanner import ScanWorker, PortResult, ScanResult
from src.core.services import get_port_list, get_service_info
from src.ui.styles import (C_SUCCESS, C_WARNING, C_DANGER, C_ACCENT,
                            C_TEXT_DIM, C_TEXT, C_BORDER, OPEN_BADGE)
from src.utils.exporter import export


class ScannerPanel(QWidget):
    scan_completed = pyqtSignal(object)   # ScanResult → to Dashboard/History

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
        root.setSpacing(20)

        # Section header
        title = QLabel("Port Scanner")
        title.setObjectName("section_title")
        sub = QLabel("Configure target and scan options, then click Scan.")
        sub.setObjectName("section_sub")
        root.addWidget(title)
        root.addWidget(sub)

        # ── Config box ──────────────────────────────────────────
        cfg = QFrame()
        cfg.setObjectName("card")
        cfg_layout = QVBoxLayout(cfg)
        cfg_layout.setContentsMargins(20, 18, 20, 18)
        cfg_layout.setSpacing(14)

        # Row 1: Target + Scan Type
        row1 = QHBoxLayout()
        row1.setSpacing(12)

        tgt_grp = QGroupBox("TARGET HOST / IP")
        tgt_l = QHBoxLayout(tgt_grp)
        self.target_input = QLineEdit()
        self.target_input.setPlaceholderText("e.g. 192.168.1.1  or  scanme.nmap.org")
        self.target_input.setMinimumWidth(260)
        tgt_l.addWidget(self.target_input)
        row1.addWidget(tgt_grp, 2)

        type_grp = QGroupBox("SCAN TYPE")
        type_l = QHBoxLayout(type_grp)
        self.scan_type_combo = QComboBox()
        self.scan_type_combo.addItems([
            "Quick Scan", "Full Scan", "Vulnerability Scan",
            "Custom Range", "Custom Ports"
        ])
        self.scan_type_combo.currentTextChanged.connect(self._on_scan_type_changed)
        type_l.addWidget(self.scan_type_combo)
        row1.addWidget(type_grp, 1)

        cfg_layout.addLayout(row1)

        # Row 2: Port range / custom ports + threads + timeout
        row2 = QHBoxLayout()
        row2.setSpacing(12)

        range_grp = QGroupBox("PORT RANGE")
        range_l = QHBoxLayout(range_grp)
        range_l.setSpacing(8)
        self.port_from = QSpinBox()
        self.port_from.setRange(1, 65535)
        self.port_from.setValue(1)
        self.port_from.setMinimumWidth(70)
        self.port_to = QSpinBox()
        self.port_to.setRange(1, 65535)
        self.port_to.setValue(1024)
        self.port_to.setMinimumWidth(70)
        self.custom_ports_input = QLineEdit()
        self.custom_ports_input.setPlaceholderText("e.g. 22,80,443,8000-8100")
        self.custom_ports_input.setVisible(False)
        lbl_to = QLabel("to")
        lbl_to.setStyleSheet(f"color: {C_TEXT_DIM};")
        self.lbl_to = lbl_to
        range_l.addWidget(self.port_from)
        range_l.addWidget(lbl_to)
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
        self.timeout_spin.setMinimumWidth(60)
        timeout_l.addWidget(self.timeout_spin)
        row2.addWidget(timeout_grp)

        cfg_layout.addLayout(row2)

        # Row 3: Options + action buttons
        row3 = QHBoxLayout()
        row3.setSpacing(12)
        self.banner_check = QCheckBox("Grab Banners")
        self.banner_check.setChecked(True)
        row3.addWidget(self.banner_check)
        row3.addStretch()

        self.scan_btn = QPushButton("▶  Start Scan")
        self.scan_btn.setObjectName("primary_btn")
        self.scan_btn.clicked.connect(self.start_scan)

        self.stop_btn = QPushButton("⬛  Stop")
        self.stop_btn.setObjectName("danger_btn")
        self.stop_btn.clicked.connect(self.stop_scan)
        self.stop_btn.setEnabled(False)

        self.export_btn = QPushButton("⬇  Export")
        self.export_btn.setObjectName("ghost_btn")
        self.export_btn.clicked.connect(self.export_results)
        self.export_btn.setEnabled(False)

        row3.addWidget(self.scan_btn)
        row3.addWidget(self.stop_btn)
        row3.addWidget(self.export_btn)
        cfg_layout.addLayout(row3)
        root.addWidget(cfg)

        # ── Progress ─────────────────────────────────────────────
        prog_frame = QFrame()
        prog_layout = QVBoxLayout(prog_frame)
        prog_layout.setContentsMargins(0, 0, 0, 0)
        prog_layout.setSpacing(6)

        self.status_label = QLabel("Ready — configure target and press Start Scan.")
        self.status_label.setStyleSheet(f"color: {C_TEXT_DIM}; font-size: 12px;")

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("%p%  (%v / %m ports)")
        self.progress_bar.setFixedHeight(14)

        prog_layout.addWidget(self.status_label)
        prog_layout.addWidget(self.progress_bar)
        root.addWidget(prog_frame)

        # ── Summary row ───────────────────────────────────────────
        self.summary_row = QHBoxLayout()
        self.lbl_open   = self._badge("Open: 0",     C_SUCCESS)
        self.lbl_total  = self._badge("Scanned: 0",  C_ACCENT)
        self.lbl_time   = self._badge("Time: 0.0s",  C_TEXT_DIM)
        for w in (self.lbl_open, self.lbl_total, self.lbl_time):
            self.summary_row.addWidget(w)
        self.summary_row.addStretch()
        root.addLayout(self.summary_row)

        # ── Results table ─────────────────────────────────────────
        self.results_table = QTableWidget(0, 6)
        self.results_table.setHorizontalHeaderLabels(
            ["Port", "State", "Service", "Description", "Response (ms)", "Banner"]
        )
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
        root.addWidget(self.results_table, 1)

    # ──────────────────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────────────────
    def _badge(self, text: str, color: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet(
            f"background:{color}22; color:{color}; border:1px solid {color}; "
            f"border-radius:4px; padding:2px 10px; font-size:12px; font-weight:bold;"
        )
        return lbl

    def _on_scan_type_changed(self, text: str):
        is_range  = text == "Custom Range"
        is_custom = text == "Custom Ports"
        self.port_from.setVisible(is_range)
        self.lbl_to.setVisible(is_range)
        self.port_to.setVisible(is_range)
        self.custom_ports_input.setVisible(is_custom)

    # ──────────────────────────────────────────────────────────
    # Scan lifecycle
    # ──────────────────────────────────────────────────────────
    def start_scan(self):
        target = self.target_input.text().strip()
        if not target:
            QMessageBox.warning(self, "Missing Target",
                                "Please enter a target host or IP address.")
            return

        scan_type = self.scan_type_combo.currentText()
        ports = get_port_list(
            scan_type,
            start=self.port_from.value(),
            end=self.port_to.value(),
            custom=self.custom_ports_input.text()
        )
        if not ports:
            QMessageBox.warning(self, "No Ports",
                                "The port list is empty. Check your settings.")
            return

        # Reset UI
        self.results_table.setRowCount(0)
        self.progress_bar.setMaximum(len(ports))
        self.progress_bar.setValue(0)
        self.lbl_open.setText("Open: 0")
        self.lbl_total.setText(f"Scanned: 0")
        self.scan_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.export_btn.setEnabled(False)
        self.status_label.setText(f"Initialising scan of {target}…")

        # Worker + thread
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
            self.status_label.setText("Stopping scan…")
            self.stop_btn.setEnabled(False)

    # ──────────────────────────────────────────────────────────
    # Slots
    # ──────────────────────────────────────────────────────────
    def _on_progress(self, scanned: int, total: int):
        self.progress_bar.setValue(scanned)
        self.lbl_total.setText(f"Scanned: {scanned}/{total}")

    def _on_port_found(self, port_res: PortResult):
        row = self.results_table.rowCount()
        self.results_table.insertRow(row)
        _, description = get_service_info(port_res.port)
        service = port_res.service or get_service_info(port_res.port)[0]

        data = [
            str(port_res.port),
            port_res.state.upper(),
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
                font = QFont()
                font.setBold(True)
                item.setFont(font)
            elif col == 1:
                item.setForeground(QColor(C_SUCCESS))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.results_table.setItem(row, col, item)

        open_count = self.results_table.rowCount()
        self.lbl_open.setText(f"Open: {open_count}")
        self.results_table.scrollToBottom()

    def _on_finished(self, result: ScanResult):
        self._last_result = result
        self.scan_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.export_btn.setEnabled(True)

        if result.error:
            self.status_label.setText(f"Error: {result.error}")
        else:
            open_c = len(result.open_ports)
            self.status_label.setText(
                f"Scan complete — {open_c} open port(s) found "
                f"in {result.duration_seconds}s"
            )
            self.lbl_open.setText(f"Open: {open_c}")
            self.lbl_time.setText(f"Time: {result.duration_seconds}s")

        self.scan_completed.emit(result)

    def export_results(self):
        if not self._last_result:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Export Results", "",
            "CSV Files (*.csv);;JSON Files (*.json);;Text Files (*.txt)"
        )
        if path:
            try:
                export(self._last_result, path)
                QMessageBox.information(self, "Exported",
                                        f"Results saved to:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Failed", str(e))
