"""
Application-wide stylesheet — Professional deep-navy cybersecurity theme.
"""

# ── Colour palette ────────────────────────────────────────────────────────────
C_BG        = "#090D16"   # deepest background
C_SURFACE   = "#0F1420"   # panel / input background
C_CARD      = "#141B2B"   # card background
C_CARD2     = "#1A2338"   # slightly lighter card (hover, alt rows)
C_BORDER    = "#243048"   # subtle border
C_BORDER2   = "#2E3F60"   # highlighted border / focus ring
C_ACCENT    = "#4FA8FF"   # primary electric blue
C_ACCENT2   = "#1858CC"   # deeper blue
C_ACCENT_LO = "#4FA8FF22" # translucent accent fill
C_SUCCESS   = "#2ECC71"   # vivid green
C_SUCCESS_LO= "#2ECC7122" # translucent green
C_WARNING   = "#F39C12"   # amber
C_WARNING_LO= "#F39C1222" # translucent amber
C_DANGER    = "#E74C3C"   # vivid red
C_DANGER_LO = "#E74C3C22" # translucent red
C_PURPLE    = "#9B59B6"   # purple (security / info)
C_PURPLE_LO = "#9B59B622" # translucent purple
C_TEXT      = "#D0DCF0"   # primary text (cool white)
C_TEXT_DIM  = "#637390"   # secondary / placeholder text
C_SIDEBAR   = "#060910"   # near-black sidebar

STYLESHEET = f"""
/* ═══════════════════════════════════════════════════════
   NetScan Pro – Professional Deep-Navy Theme
   ═══════════════════════════════════════════════════════ */

/* ── Global reset ── */
QWidget {{
    background-color: {C_BG};
    color: {C_TEXT};
    font-family: 'Segoe UI', 'SF Pro Display', Arial, sans-serif;
    font-size: 13px;
    border: none;
    outline: none;
}}
QMainWindow {{ background-color: {C_BG}; }}

/* ══════════════════════════════════════════════════════
   SIDEBAR
   ══════════════════════════════════════════════════════ */
#sidebar {{
    background-color: {C_SIDEBAR};
    border-right: 1px solid {C_BORDER};
    min-width: 230px;
    max-width: 230px;
}}

/* ── Nav buttons ── */
QPushButton#nav_btn {{
    text-align: left;
    padding: 13px 20px;
    border: none;
    border-left: 3px solid transparent;
    border-radius: 0px;
    color: {C_TEXT_DIM};
    background: transparent;
    font-size: 13px;
    font-weight: 500;
    letter-spacing: 0.3px;
}}
QPushButton#nav_btn:hover {{
    background-color: {C_CARD};
    color: {C_TEXT};
    border-left: 3px solid {C_BORDER2};
}}
QPushButton#nav_btn[active="true"] {{
    background-color: {C_CARD};
    color: {C_ACCENT};
    border-left: 3px solid {C_ACCENT};
    font-weight: 600;
}}

/* ══════════════════════════════════════════════════════
   SECURITY STRIP  (top of content area)
   ══════════════════════════════════════════════════════ */
#security_strip {{
    background-color: {C_SURFACE};
    border-bottom: 1px solid {C_BORDER};
    min-height: 38px;
    max-height: 38px;
}}
#security_strip_label {{
    color: {C_SUCCESS};
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 0.8px;
    background: transparent;
}}

/* ══════════════════════════════════════════════════════
   CONTENT AREA
   ══════════════════════════════════════════════════════ */
#content_area {{ background-color: {C_BG}; }}

/* ══════════════════════════════════════════════════════
   CARDS
   ══════════════════════════════════════════════════════ */
QFrame#card {{
    background-color: {C_CARD};
    border: 1px solid {C_BORDER};
    border-radius: 10px;
}}
QFrame#accent_card {{
    background-color: {C_CARD};
    border: 1px solid {C_BORDER};
    border-left: 4px solid {C_ACCENT};
    border-radius: 10px;
}}
QFrame#success_card {{
    background-color: {C_CARD};
    border: 1px solid {C_BORDER};
    border-left: 4px solid {C_SUCCESS};
    border-radius: 10px;
}}
QFrame#warning_card {{
    background-color: {C_CARD};
    border: 1px solid {C_BORDER};
    border-left: 4px solid {C_WARNING};
    border-radius: 10px;
}}
QFrame#danger_card {{
    background-color: {C_CARD};
    border: 1px solid {C_BORDER};
    border-left: 4px solid {C_DANGER};
    border-radius: 10px;
}}
QFrame#security_card {{
    background-color: {C_CARD};
    border: 1px solid {C_SUCCESS};
    border-left: 4px solid {C_SUCCESS};
    border-radius: 10px;
}}
QFrame#info_banner {{
    background-color: {C_SURFACE};
    border: 1px solid {C_BORDER};
    border-left: 4px solid {C_ACCENT};
    border-radius: 8px;
}}
QFrame#blocked_banner {{
    background-color: {C_DANGER_LO};
    border: 1px solid {C_DANGER};
    border-left: 4px solid {C_DANGER};
    border-radius: 8px;
}}
QLabel#card_value {{
    font-size: 32px;
    font-weight: 700;
}}
QLabel#card_label {{
    font-size: 10px;
    color: {C_TEXT_DIM};
    letter-spacing: 1.5px;
    font-weight: 600;
}}

/* ══════════════════════════════════════════════════════
   SECTION HEADERS
   ══════════════════════════════════════════════════════ */
QLabel#section_title {{
    font-size: 22px;
    font-weight: 700;
    color: {C_TEXT};
    letter-spacing: -0.3px;
}}
QLabel#section_sub {{
    font-size: 12px;
    color: {C_TEXT_DIM};
    letter-spacing: 0.2px;
}}
QLabel#sys_key {{
    font-size: 11px;
    font-weight: 600;
    color: {C_TEXT_DIM};
    letter-spacing: 1px;
}}
QLabel#sys_val {{
    font-size: 12px;
    font-weight: 500;
    color: {C_TEXT};
}}

/* ══════════════════════════════════════════════════════
   INPUT FIELDS
   ══════════════════════════════════════════════════════ */
QLineEdit, QSpinBox, QComboBox {{
    background-color: {C_SURFACE};
    border: 1px solid {C_BORDER};
    border-radius: 7px;
    padding: 9px 13px;
    color: {C_TEXT};
    font-size: 13px;
    selection-background-color: {C_ACCENT2};
    min-height: 20px;
}}
QLineEdit:focus, QSpinBox:focus, QComboBox:focus {{
    border: 1px solid {C_ACCENT};
    background-color: {C_CARD2};
}}
QLineEdit:disabled, QSpinBox:disabled, QComboBox:disabled {{
    color: {C_TEXT_DIM};
    background-color: {C_SURFACE};
    border-color: {C_BORDER};
}}
QComboBox::drop-down {{
    border: none;
    width: 30px;
    subcontrol-position: right center;
}}
QComboBox::down-arrow {{
    width: 10px;
    height: 10px;
}}
QComboBox QAbstractItemView {{
    background-color: {C_CARD};
    border: 1px solid {C_BORDER2};
    border-radius: 6px;
    selection-background-color: {C_ACCENT2};
    color: {C_TEXT};
    padding: 4px;
    outline: none;
}}

/* ══════════════════════════════════════════════════════
   BUTTONS
   ══════════════════════════════════════════════════════ */
QPushButton#primary_btn {{
    background-color: {C_ACCENT2};
    color: #FFFFFF;
    border-radius: 7px;
    padding: 10px 22px;
    font-weight: 700;
    font-size: 13px;
    letter-spacing: 0.3px;
    min-width: 110px;
}}
QPushButton#primary_btn:hover {{
    background-color: {C_ACCENT};
}}
QPushButton#primary_btn:pressed {{
    background-color: #0E44A8;
}}
QPushButton#primary_btn:disabled {{
    background-color: {C_BORDER};
    color: {C_TEXT_DIM};
}}

QPushButton#danger_btn {{
    background-color: #5C1111;
    color: #FFFFFF;
    border-radius: 7px;
    padding: 10px 22px;
    font-weight: 700;
    font-size: 13px;
    border: 1px solid {C_DANGER};
}}
QPushButton#danger_btn:hover {{ background-color: {C_DANGER}; }}
QPushButton#danger_btn:disabled {{ background-color: {C_BORDER}; color: {C_TEXT_DIM}; border-color: {C_BORDER}; }}

QPushButton#success_btn {{
    background-color: #0D4A28;
    color: #FFFFFF;
    border-radius: 7px;
    padding: 10px 22px;
    font-weight: 700;
    font-size: 13px;
    border: 1px solid {C_SUCCESS};
}}
QPushButton#success_btn:hover {{ background-color: {C_SUCCESS}; color: #000; }}

QPushButton#ghost_btn {{
    background-color: transparent;
    color: {C_TEXT_DIM};
    border: 1px solid {C_BORDER};
    border-radius: 7px;
    padding: 9px 18px;
    font-size: 13px;
}}
QPushButton#ghost_btn:hover {{
    border-color: {C_ACCENT};
    color: {C_ACCENT};
    background-color: {C_ACCENT_LO};
}}

/* ══════════════════════════════════════════════════════
   PROGRESS BAR
   ══════════════════════════════════════════════════════ */
QProgressBar {{
    background-color: {C_SURFACE};
    border: 1px solid {C_BORDER};
    border-radius: 6px;
    height: 18px;
    text-align: center;
    font-size: 11px;
    font-weight: 600;
    color: {C_TEXT};
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {C_ACCENT2},
        stop:0.5 {C_ACCENT},
        stop:1 #74C0FF);
    border-radius: 6px;
}}

/* ══════════════════════════════════════════════════════
   TABLE
   ══════════════════════════════════════════════════════ */
QTableWidget {{
    background-color: {C_SURFACE};
    gridline-color: {C_BORDER};
    border: 1px solid {C_BORDER};
    border-radius: 8px;
    alternate-background-color: {C_CARD};
    selection-background-color: {C_ACCENT2};
    selection-color: #FFFFFF;
}}
QTableWidget::item {{
    padding: 8px 12px;
    border: none;
}}
QTableWidget::item:selected {{
    background-color: {C_ACCENT2};
    color: #FFFFFF;
}}
QTableWidget::item:hover {{
    background-color: {C_CARD2};
}}
QHeaderView::section {{
    background-color: {C_CARD};
    color: {C_TEXT_DIM};
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.2px;
    padding: 10px 12px;
    border: none;
    border-bottom: 2px solid {C_BORDER2};
    text-transform: uppercase;
}}
QHeaderView::section:hover {{
    background-color: {C_CARD2};
    color: {C_TEXT};
}}

/* ══════════════════════════════════════════════════════
   SCROLL BARS
   ══════════════════════════════════════════════════════ */
QScrollBar:vertical {{
    background: transparent;
    width: 7px;
    margin: 0;
}}
QScrollBar::handle:vertical {{
    background: {C_BORDER2};
    border-radius: 3px;
    min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{ background: {C_TEXT_DIM}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{
    background: transparent;
    height: 7px;
}}
QScrollBar::handle:horizontal {{
    background: {C_BORDER2};
    border-radius: 3px;
}}
QScrollBar::handle:horizontal:hover {{ background: {C_TEXT_DIM}; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

/* ══════════════════════════════════════════════════════
   STATUS BAR
   ══════════════════════════════════════════════════════ */
QStatusBar {{
    background-color: {C_SIDEBAR};
    color: {C_TEXT_DIM};
    border-top: 1px solid {C_BORDER};
    font-size: 11px;
    padding: 2px 10px;
}}
QStatusBar::item {{ border: none; }}

/* ══════════════════════════════════════════════════════
   CHECKBOX
   ══════════════════════════════════════════════════════ */
QCheckBox {{
    color: {C_TEXT};
    spacing: 8px;
    font-size: 13px;
}}
QCheckBox::indicator {{
    width: 17px;
    height: 17px;
    border-radius: 4px;
    border: 1px solid {C_BORDER2};
    background: {C_SURFACE};
}}
QCheckBox::indicator:checked {{
    background: {C_ACCENT2};
    border-color: {C_ACCENT};
}}
QCheckBox::indicator:hover {{
    border-color: {C_ACCENT};
}}

/* ══════════════════════════════════════════════════════
   TOOLTIP
   ══════════════════════════════════════════════════════ */
QToolTip {{
    background-color: {C_CARD2};
    color: {C_TEXT};
    border: 1px solid {C_BORDER2};
    border-radius: 6px;
    padding: 5px 10px;
    font-size: 12px;
}}

/* ══════════════════════════════════════════════════════
   GROUP BOX
   ══════════════════════════════════════════════════════ */
QGroupBox {{
    color: {C_TEXT_DIM};
    border: 1px solid {C_BORDER};
    border-radius: 8px;
    margin-top: 14px;
    padding-top: 10px;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.2px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: {C_TEXT_DIM};
    background-color: {C_BG};
}}

/* ══════════════════════════════════════════════════════
   SPLITTER
   ══════════════════════════════════════════════════════ */
QSplitter::handle {{ background: {C_BORDER}; width: 1px; height: 1px; }}

/* ══════════════════════════════════════════════════════
   MESSAGE BOX
   ══════════════════════════════════════════════════════ */
QMessageBox {{
    background-color: {C_CARD};
}}
QMessageBox QLabel {{
    color: {C_TEXT};
    font-size: 13px;
}}
"""


# ── Helper functions ─────────────────────────────────────────────────────────

def badge_style(color: str, size: int = 11) -> str:
    return (
        f"background-color: {color}22; color: {color}; "
        f"border: 1px solid {color}; border-radius: 5px; "
        f"padding: 3px 10px; font-size: {size}px; font-weight: 700; "
        f"letter-spacing: 0.5px;"
    )


OPEN_BADGE   = badge_style(C_SUCCESS)
CLOSED_BADGE = badge_style(C_TEXT_DIM)
FILTER_BADGE = badge_style(C_WARNING)
LOCK_BADGE   = badge_style(C_SUCCESS, size=10)
BLOCK_BADGE  = badge_style(C_DANGER,  size=10)
