"""Centralized modern design tokens and QSS helpers for Vet Vibe."""

from PySide6.QtGui import QFontDatabase

# Slate + Sky/Teal brand palette (matches VET VIBE #00ADEF logo)
COLORS = {
    "bg_canvas": "#F1F5F9",
    "surface": "#FFFFFF",
    "surface_translucent": "rgba(255, 255, 255, 0.92)",
    "surface_subtle": "#F8FAFC",
    "border": "#E2E8F0",
    "border_strong": "#CBD5E1",
    "text_primary": "#0F172A",
    "text_secondary": "#475569",
    "text_muted": "#64748B",
    "sidebar_bg": "#0F172A",
    "sidebar_header": "#090E1A",
    "sidebar_hover": "#1E293B",
    "primary": "#0284C7",
    "primary_light": "#0EA5E9",
    "primary_soft": "#E0F2FE",
    "success": "#10B981",
    "success_dark": "#059669",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "danger_dark": "#DC2626",
    "indigo": "#4F46E5",
    "purple": "#7C3AED",
}


def app_font():
    font = QFontDatabase.systemFont(QFontDatabase.GeneralFont)
    font.setPointSize(13)
    return font


GLOBAL_QSS = f"""
    QWidget {{
        font-family: "Helvetica Neue", Arial;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 4px 0;
    }}
    QScrollBar::handle:vertical {{
        background: #CBD5E1;
        border-radius: 4px;
        min-height: 30px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: #94A3B8;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    QScrollBar:horizontal {{
        background: transparent;
        height: 8px;
        margin: 0 4px;
    }}
    QScrollBar::handle:horizontal {{
        background: #CBD5E1;
        border-radius: 4px;
        min-width: 30px;
    }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}
"""


def card_container_qss(object_name="CardContainer"):
    return f"""
        #{object_name} {{
            background-color: {COLORS['surface_translucent']};
            border: 1px solid {COLORS['border']};
            border-radius: 14px;
        }}
    """


def modern_table_qss(accent_soft="#E0F2FE", accent_text="#0369A1"):
    return f"""
        QTableWidget {{
            border: none;
            background-color: transparent;
            alternate-background-color: #F8FAFC;
            color: {COLORS['text_primary']};
            font-size: 13px;
            outline: none;
            selection-background-color: {accent_soft};
            selection-color: {accent_text};
        }}
        QHeaderView::section {{
            background-color: #F8FAFC;
            border: none;
            border-bottom: 1px solid {COLORS['border']};
            padding: 12px 10px;
            font-weight: 700;
            font-size: 12px;
            color: {COLORS['text_muted']};
        }}
        QTableWidget::item {{
            padding: 10px;
            border-bottom: 1px solid #F1F5F9;
        }}
        QTableWidget::item:hover {{
            background-color: #F1F5F9;
        }}
        QTableWidget::item:selected {{
            background-color: {accent_soft};
            color: {accent_text};
        }}
    """


def search_input_qss(focus_color=COLORS["primary_light"]):
    return f"""
        QLineEdit {{
            padding: 9px 16px;
            border: 1px solid {COLORS['border_strong']};
            border-radius: 10px;
            background-color: {COLORS['surface']};
            font-size: 13px;
            color: {COLORS['text_primary']};
        }}
        QLineEdit:focus {{
            border: 2px solid {focus_color};
        }}
    """


def primary_button_qss(start_color=COLORS["primary"], end_color=COLORS["primary_light"]):
    return f"""
        QPushButton {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {start_color}, stop:1 {end_color});
            color: white;
            border: none;
            padding: 9px 18px;
            border-radius: 10px;
            font-weight: 600;
            font-size: 13px;
        }}
        QPushButton:hover {{
            background: {start_color};
        }}
        QPushButton:disabled {{
            background: #CBD5E1;
            color: #F8FAFC;
        }}
    """


def outline_button_qss(color=COLORS["danger"], hover_bg="rgba(239, 68, 68, 0.08)"):
    return f"""
        QPushButton {{
            background-color: {COLORS['surface']};
            border: 1px solid {color};
            color: {color};
            padding: 8px 16px;
            border-radius: 10px;
            font-weight: 600;
            font-size: 13px;
        }}
        QPushButton:hover {{
            background-color: {hover_bg};
        }}
        QPushButton:disabled {{
            border-color: #CBD5E1;
            color: #94A3B8;
            background-color: #F8FAFC;
        }}
    """


def icon_button_qss():
    return f"""
        QPushButton {{
            background-color: {COLORS['surface']};
            border: 1px solid {COLORS['border']};
            border-radius: 10px;
            padding: 8px 10px;
        }}
        QPushButton:hover {{
            background-color: {COLORS['surface_subtle']};
            border-color: {COLORS['border_strong']};
        }}
    """
