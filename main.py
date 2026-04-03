"""
NetScan Pro – Entry point.
Run: python main.py
Build exe: python build.py
"""
import sys
import os

# Ensure src/ is on the path when running as script or frozen exe
if getattr(sys, "frozen", False):
    base_dir = sys._MEIPASS  # type: ignore[attr-defined]
else:
    base_dir = os.path.dirname(os.path.abspath(__file__))

if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt

from src.ui.main_window import MainWindow


def main():
    # Enable HiDPI
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("NetScan Pro")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("NetScan")

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
