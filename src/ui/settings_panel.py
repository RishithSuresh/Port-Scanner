"""
Settings panel – user preferences.
"""
import json
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox,
    QCheckBox, QLineEdit, QPushButton, QGroupBox, QFileDialog,
    QMessageBox, QFrame
)
from PyQt6.QtCore import pyqtSignal
from src.ui.styles import C_TEXT_DIM, C_ACCENT, C_SUCCESS

SETTINGS_FILE = Path.home() / ".netscanpro" / "settings.json"

DEFAULTS = {
    "threads": 200,
    "timeout": 1,
    "grab_banners": True,
    "default_scan_type": "Quick Scan",
    "export_dir": str(Path.home() / "Downloads"),
}


def load_settings() -> dict:
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE) as f:
                data = json.load(f)
                return {**DEFAULTS, **data}
        except Exception:
            pass
    return dict(DEFAULTS)


def save_settings(data: dict):
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(SETTINGS_FILE, "w") as f:
        json.dump(data, f, indent=2)


class SettingsPanel(QWidget):
    settings_changed = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self._load()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(32, 28, 32, 28)
        root.setSpacing(24)

        title = QLabel("Settings")
        title.setObjectName("section_title")
        sub = QLabel("Preferences are saved automatically to your home directory.")
        sub.setObjectName("section_sub")
        root.addWidget(title)
        root.addWidget(sub)

        # ── Scanner defaults ──────────────────────────────────────
        grp1 = QGroupBox("SCANNER DEFAULTS")
        g1l = QVBoxLayout(grp1)
        g1l.setSpacing(14)
        g1l.setContentsMargins(18, 16, 18, 16)

        self.threads_spin = self._row(g1l, "Default thread count",
                                      "Higher = faster but more CPU/network load")
        self.threads_spin.setRange(1, 500)
        self.threads_spin.setValue(200)

        self.timeout_spin = self._row(g1l, "Connection timeout (seconds)",
                                      "Lower = faster scan, may miss slow hosts")
        self.timeout_spin.setRange(1, 30)
        self.timeout_spin.setValue(1)

        self.banner_check = QCheckBox("Grab service banners (adds slight overhead)")
        self.banner_check.setChecked(True)
        g1l.addWidget(self.banner_check)
        root.addWidget(grp1)

        # ── Export ───────────────────────────────────────────────
        grp2 = QGroupBox("EXPORT")
        g2l = QVBoxLayout(grp2)
        g2l.setSpacing(10)
        g2l.setContentsMargins(18, 16, 18, 16)

        dir_row = QHBoxLayout()
        dir_lbl = QLabel("Default export directory")
        dir_lbl.setStyleSheet(f"color: {C_TEXT_DIM};")
        dir_row.addWidget(dir_lbl)
        dir_row.addStretch()
        g2l.addLayout(dir_row)

        path_row = QHBoxLayout()
        self.export_dir_input = QLineEdit()
        self.export_dir_input.setReadOnly(True)
        browse_btn = QPushButton("Browse…")
        browse_btn.setObjectName("ghost_btn")
        browse_btn.clicked.connect(self._browse_dir)
        path_row.addWidget(self.export_dir_input, 1)
        path_row.addWidget(browse_btn)
        g2l.addLayout(path_row)
        root.addWidget(grp2)

        # ── About ─────────────────────────────────────────────────
        grp3 = QGroupBox("ABOUT")
        g3l = QVBoxLayout(grp3)
        g3l.setContentsMargins(18, 16, 18, 16)
        about = QLabel(
            "<b>NetScan Pro</b> v1.0.0<br>"
            "Professional port scanning toolkit.<br>"
            f"<span style='color:{C_TEXT_DIM};font-size:11px;'>"
            "Built with Python 3 · PyQt6 · Concurrent Futures</span>"
        )
        about.setOpenExternalLinks(True)
        g3l.addWidget(about)
        root.addWidget(grp3)

        # ── Actions ───────────────────────────────────────────────
        btn_row = QHBoxLayout()
        save_btn = QPushButton("💾  Save Settings")
        save_btn.setObjectName("primary_btn")
        save_btn.clicked.connect(self._save)
        reset_btn = QPushButton("↺  Reset to Defaults")
        reset_btn.setObjectName("ghost_btn")
        reset_btn.clicked.connect(self._reset)
        btn_row.addStretch()
        btn_row.addWidget(reset_btn)
        btn_row.addWidget(save_btn)
        root.addLayout(btn_row)

        root.addStretch()

    def _row(self, layout: QVBoxLayout, label: str, hint: str) -> QSpinBox:
        lbl = QLabel(label)
        hint_lbl = QLabel(hint)
        hint_lbl.setStyleSheet(f"color: {C_TEXT_DIM}; font-size: 11px;")
        spin = QSpinBox()
        row = QHBoxLayout()
        row.addWidget(lbl)
        row.addStretch()
        row.addWidget(spin)
        layout.addLayout(row)
        layout.addWidget(hint_lbl)
        return spin

    def _browse_dir(self):
        d = QFileDialog.getExistingDirectory(self, "Select Export Directory")
        if d:
            self.export_dir_input.setText(d)

    def _load(self):
        s = load_settings()
        self.threads_spin.setValue(s.get("threads", 200))
        self.timeout_spin.setValue(s.get("timeout", 1))
        self.banner_check.setChecked(s.get("grab_banners", True))
        self.export_dir_input.setText(s.get("export_dir", ""))

    def _save(self):
        data = {
            "threads": self.threads_spin.value(),
            "timeout": self.timeout_spin.value(),
            "grab_banners": self.banner_check.isChecked(),
            "export_dir": self.export_dir_input.text(),
        }
        save_settings(data)
        self.settings_changed.emit(data)
        QMessageBox.information(self, "Settings Saved", "Preferences saved successfully.")

    def _reset(self):
        save_settings(DEFAULTS)
        self._load()
        self.settings_changed.emit(DEFAULTS)

    def get_settings(self) -> dict:
        return load_settings()
