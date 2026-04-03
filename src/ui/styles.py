"""
Application-wide stylesheet — GitHub-dark cybersecurity theme.
"""

# Colour palette
C_BG        = "#0D1117"
C_SURFACE   = "#161B22"
C_CARD      = "#21262D"
C_BORDER    = "#30363D"
C_ACCENT    = "#58A6FF"
C_ACCENT2   = "#1F6FEB"
C_SUCCESS   = "#3FB950"
C_WARNING   = "#D29922"
C_DANGER    = "#F85149"
C_TEXT      = "#C9D1D9"
C_TEXT_DIM  = "#8B949E"
C_SIDEBAR   = "#010409"

STYLESHEET = f"""
/* ── Global ── */
QWidget {{
    background-color: {C_BG};
    color: {C_TEXT};
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
    border: none;
    outline: none;
}}

/* ── Main Window ── */
QMainWindow {{
    background-color: {C_BG};
}}

/* ── Sidebar ── */
#sidebar {{
    background-color: {C_SIDEBAR};
    border-right: 1px solid {C_BORDER};
    min-width: 220px;
    max-width: 220px;
}}
#sidebar_logo_label {{
    color: {C_ACCENT};
    font-size: 18px;
    font-weight: bold;
    padding: 20px 16px 8px 16px;
    letter-spacing: 1px;
}}
#sidebar_sub_label {{
    color: {C_TEXT_DIM};
    font-size: 10px;
    padding: 0 16px 20px 16px;
    letter-spacing: 2px;
}}

/* ── Nav Buttons ── */
QPushButton#nav_btn {{
    text-align: left;
    padding: 12px 16px;
    border: none;
    border-radius: 0px;
    color: {C_TEXT_DIM};
    background: transparent;
    font-size: 13px;
    font-weight: 500;
}}
QPushButton#nav_btn:hover {{
    background-color: {C_CARD};
    color: {C_TEXT};
}}
QPushButton#nav_btn[active="true"] {{
    background-color: {C_CARD};
    color: {C_ACCENT};
    border-left: 3px solid {C_ACCENT};
}}

/* ── Content area ── */
#content_area {{
    background-color: {C_BG};
}}

/* ── Cards ── */
QFrame#card {{
    background-color: {C_CARD};
    border: 1px solid {C_BORDER};
    border-radius: 8px;
}}
QLabel#card_value {{
    font-size: 28px;
    font-weight: bold;
    color: {C_ACCENT};
}}
QLabel#card_label {{
    font-size: 11px;
    color: {C_TEXT_DIM};
    letter-spacing: 1px;
}}

/* ── Section headers ── */
QLabel#section_title {{
    font-size: 20px;
    font-weight: bold;
    color: {C_TEXT};
    padding: 0 0 4px 0;
}}
QLabel#section_sub {{
    font-size: 12px;
    color: {C_TEXT_DIM};
}}

/* ── Input fields ── */
QLineEdit, QSpinBox, QComboBox {{
    background-color: {C_SURFACE};
    border: 1px solid {C_BORDER};
    border-radius: 6px;
    padding: 8px 12px;
    color: {C_TEXT};
    font-size: 13px;
    selection-background-color: {C_ACCENT2};
}}
QLineEdit:focus, QSpinBox:focus, QComboBox:focus {{
    border: 1px solid {C_ACCENT};
}}
QComboBox::drop-down {{
    border: none;
    width: 28px;
}}
QComboBox QAbstractItemView {{
    background-color: {C_CARD};
    border: 1px solid {C_BORDER};
    selection-background-color: {C_ACCENT2};
    color: {C_TEXT};
    padding: 4px;
}}

/* ── Buttons ── */
QPushButton#primary_btn {{
    background-color: {C_ACCENT2};
    color: white;
    border-radius: 6px;
    padding: 9px 20px;
    font-weight: bold;
    font-size: 13px;
    min-width: 100px;
}}
QPushButton#primary_btn:hover {{ background-color: {C_ACCENT}; }}
QPushButton#primary_btn:pressed {{ background-color: #1158C7; }}
QPushButton#primary_btn:disabled {{ background-color: {C_BORDER}; color: {C_TEXT_DIM}; }}

QPushButton#danger_btn {{
    background-color: #6E1313;
    color: white;
    border-radius: 6px;
    padding: 9px 20px;
    font-weight: bold;
    font-size: 13px;
}}
QPushButton#danger_btn:hover {{ background-color: {C_DANGER}; }}

QPushButton#ghost_btn {{
    background-color: transparent;
    color: {C_TEXT_DIM};
    border: 1px solid {C_BORDER};
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
}}
QPushButton#ghost_btn:hover {{ border-color: {C_ACCENT}; color: {C_ACCENT}; }}

/* ── Progress Bar ── */
QProgressBar {{
    background-color: {C_SURFACE};
    border: 1px solid {C_BORDER};
    border-radius: 4px;
    height: 8px;
    text-align: center;
    font-size: 11px;
    color: {C_TEXT};
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {C_ACCENT2}, stop:1 {C_ACCENT});
    border-radius: 4px;
}}

/* ── Table ── */
QTableWidget {{
    background-color: {C_SURFACE};
    gridline-color: {C_BORDER};
    border: 1px solid {C_BORDER};
    border-radius: 6px;
    alternate-background-color: {C_CARD};
    selection-background-color: {C_ACCENT2};
}}
QTableWidget::item {{
    padding: 6px 10px;
}}
QHeaderView::section {{
    background-color: {C_CARD};
    color: {C_TEXT_DIM};
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 1px;
    padding: 8px 10px;
    border: none;
    border-bottom: 1px solid {C_BORDER};
    text-transform: uppercase;
}}

/* ── Scroll bars ── */
QScrollBar:vertical {{
    background: {C_SURFACE};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {C_BORDER};
    border-radius: 4px;
    min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{ background: {C_TEXT_DIM}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}

QScrollBar:horizontal {{
    background: {C_SURFACE};
    height: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:horizontal {{
    background: {C_BORDER};
    border-radius: 4px;
}}

/* ── Status bar ── */
QStatusBar {{
    background-color: {C_SIDEBAR};
    color: {C_TEXT_DIM};
    border-top: 1px solid {C_BORDER};
    font-size: 11px;
    padding: 2px 8px;
}}

/* ── CheckBox ── */
QCheckBox {{
    color: {C_TEXT};
    spacing: 6px;
}}
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid {C_BORDER};
    background: {C_SURFACE};
}}
QCheckBox::indicator:checked {{
    background: {C_ACCENT2};
    border-color: {C_ACCENT};
}}

/* ── Tooltip ── */
QToolTip {{
    background-color: {C_CARD};
    color: {C_TEXT};
    border: 1px solid {C_BORDER};
    border-radius: 4px;
    padding: 4px 8px;
}}

/* ── Tab widget ── */
QTabWidget::pane {{
    border: 1px solid {C_BORDER};
    border-radius: 6px;
    background: {C_SURFACE};
}}
QTabBar::tab {{
    background: {C_CARD};
    color: {C_TEXT_DIM};
    padding: 8px 16px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    margin-right: 2px;
}}
QTabBar::tab:selected {{
    color: {C_ACCENT};
    border-bottom: 2px solid {C_ACCENT};
    background: {C_SURFACE};
}}

/* ── Splitter ── */
QSplitter::handle {{ background: {C_BORDER}; }}

/* ── Group Box ── */
QGroupBox {{
    color: {C_TEXT_DIM};
    border: 1px solid {C_BORDER};
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 8px;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 1px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 4px;
    color: {C_TEXT_DIM};
}}
"""


def badge_style(color: str) -> str:
    return (
        f"background-color: {color}22; color: {color}; "
        f"border: 1px solid {color}; border-radius: 4px; "
        f"padding: 2px 8px; font-size: 11px; font-weight: bold;"
    )


OPEN_BADGE   = badge_style(C_SUCCESS)
CLOSED_BADGE = badge_style(C_TEXT_DIM)
FILTER_BADGE = badge_style(C_WARNING)
