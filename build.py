"""
Build script – compiles NetScan Pro into a standalone Windows .exe

Usage:
    python build.py

Output:  dist/NetScanPro/NetScanPro.exe   (folder mode – fastest startup)
         dist/NetScanPro.exe              (one-file mode – single portable exe)

Requires: pip install pyinstaller
"""
import subprocess
import sys
import os

APP_NAME    = "NetScanPro"
ENTRY       = "main.py"
ICON        = None          # Set to "src/resources/icon.ico" if you add one

# ── PyInstaller arguments ──────────────────────────────────────────────────
args = [
    sys.executable, "-m", "PyInstaller",
    "--noconfirm",
    "--clean",
    "--name", APP_NAME,

    # Change to "--onefile" for a single portable exe
    # (slower first launch, easier to distribute)
    "--onefile",

    "--windowed",           # No console window (use --console for debug)

    # Hidden imports required by PyQt6 + socket
    "--hidden-import", "PyQt6.sip",
    "--hidden-import", "PyQt6.QtCore",
    "--hidden-import", "PyQt6.QtGui",
    "--hidden-import", "PyQt6.QtWidgets",

    # Collect all PyQt6 plugins (important for proper rendering)
    "--collect-all", "PyQt6",
]

if ICON and os.path.exists(ICON):
    args += ["--icon", ICON]

args.append(ENTRY)

print("=" * 60)
print(f"  Building {APP_NAME}.exe …")
print("=" * 60)
print()

result = subprocess.run(args, check=False)

if result.returncode == 0:
    print()
    print("=" * 60)
    print(f"  ✅  Build successful!")
    print(f"  📦  Output: dist/{APP_NAME}.exe")
    print("=" * 60)
else:
    print()
    print("=" * 60)
    print("  ❌  Build failed. See errors above.")
    print("=" * 60)
    sys.exit(1)
