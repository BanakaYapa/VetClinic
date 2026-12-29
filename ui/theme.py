"""Centralized modern design tokens, Light/Dark/System theme manager, and QSS helpers."""

import os
import tempfile
from PySide6.QtCore import QObject, QPointF, QSettings, Qt, Signal
from PySide6.QtGui import QColor, QFontDatabase, QPainter, QPalette, QPen, QPixmap
from PySide6.QtWidgets import QApplication

LIGHT_COLORS = {
    "bg_canvas": "#F1F5F9",
    "surface": "#FFFFFF",
    "surface_translucent": "rgba(255, 255, 255, 0.92)",
    "surface_subtle": "#F8FAFC",
    "surface_hover": "#F1F5F9",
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
    "primary_soft_text": "#0369A1",
    "success": "#10B981",
    "success_dark": "#059669",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "danger_dark": "#DC2626",
    "indigo": "#4F46E5",
    "purple": "#7C3AED",
    "scrollbar": "#CBD5E1",
    "scrollbar_hover": "#94A3B8",
    "tab_bg": "#E2E8F0",
}

DARK_COLORS = {
    "bg_canvas": "#0B1120",
    "surface": "#111827",
    "surface_translucent": "rgba(17, 24, 39, 0.92)",
    "surface_subtle": "#1E293B",
    "surface_hover": "#263449",
    "border": "#1F2937",
    "border_strong": "#334155",
    "text_primary": "#F8FAFC",
    "text_secondary": "#CBD5E1",
    "text_muted": "#94A3B8",
    "sidebar_bg": "#070B14",
    "sidebar_header": "#04070D",
    "sidebar_hover": "#1E293B",
    "primary": "#0284C7",
    "primary_light": "#38BDF8",
    "primary_soft": "rgba(14, 165, 233, 0.20)",
    "primary_soft_text": "#7DD3FC",
    "success": "#10B981",
    "success_dark": "#059669",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "danger_dark": "#DC2626",
    "indigo": "#6366F1",
    "purple": "#8B5CF6",
    "scrollbar": "#334155",
    "scrollbar_hover": "#475569",
    "tab_bg": "#1E293B",
}

# Mutable dict kept in sync with the active theme so existing imports stay current
COLORS = dict(LIGHT_COLORS)


def app_font():
    font = QFontDatabase.systemFont(QFontDatabase.GeneralFont)
    font.setPointSize(13)
    return font


def build_global_qss(c=None):
    c = c or COLORS
    return f"""
        QWidget {{
            font-family: "Helvetica Neue", Arial;
        }}
        QScrollBar:vertical {{
            background: transparent;
            width: 8px;
            margin: 4px 0;
        }}
        QScrollBar::handle:vertical {{
            background: {c['scrollbar']};
            border-radius: 4px;
            min-height: 30px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: {c['scrollbar_hover']};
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
            background: {c['scrollbar']};
            border-radius: 4px;
            min-width: 30px;
        }}
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
            width: 0px;
        }}
    """


GLOBAL_QSS = build_global_qss(LIGHT_COLORS)


class ThemeManager(QObject):
    theme_changed = Signal(str)  # emits "light" or "dark"

    def __init__(self):
        super().__init__()
        self._settings = QSettings("VetVibe", "VetClinic")
        saved = self._settings.value("theme_mode", "system")
        self._mode = saved if saved in ("system", "light", "dark") else "system"
        self._hooked_app = False

    @property
    def mode(self):
        return self._mode

    def is_dark(self):
        if self._mode == "dark":
            return True
        if self._mode == "light":
            return False
        app = QApplication.instance()
        if app is not None:
            try:
                return app.styleHints().colorScheme() == Qt.ColorScheme.Dark
            except Exception:
                pass
        return False

    def resolved_theme(self):
        return "dark" if self.is_dark() else "light"

    def set_mode(self, mode):
        if mode not in ("system", "light", "dark"):
            mode = "system"
        self._mode = mode
        self._settings.setValue("theme_mode", mode)
        self.apply_to_app()
        self.theme_changed.emit(self.resolved_theme())

    def apply_to_app(self, app=None):
        app = app or QApplication.instance()
        dark = self.is_dark()
        palette_src = DARK_COLORS if dark else LIGHT_COLORS
        COLORS.clear()
        COLORS.update(palette_src)

        if app is None:
            return

        if not self._hooked_app:
            try:
                app.styleHints().colorSchemeChanged.connect(self._on_system_scheme_changed)
                self._hooked_app = True
            except Exception:
                pass

        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(COLORS["bg_canvas"]))
        palette.setColor(QPalette.WindowText, QColor(COLORS["text_primary"]))
        palette.setColor(QPalette.Base, QColor(COLORS["surface"]))
        palette.setColor(QPalette.AlternateBase, QColor(COLORS["surface_subtle"]))
        palette.setColor(QPalette.ToolTipBase, QColor(COLORS["surface"]))
        palette.setColor(QPalette.ToolTipText, QColor(COLORS["text_primary"]))
        palette.setColor(QPalette.Text, QColor(COLORS["text_primary"]))
        palette.setColor(QPalette.Button, QColor(COLORS["surface"]))
        palette.setColor(QPalette.ButtonText, QColor(COLORS["text_primary"]))
        palette.setColor(QPalette.BrightText, Qt.red)
        palette.setColor(QPalette.Link, QColor(COLORS["primary_light"]))
        palette.setColor(QPalette.Highlight, QColor(COLORS["primary"]))
        palette.setColor(QPalette.HighlightedText, Qt.white)
        app.setPalette(palette)
        app.setStyleSheet(build_global_qss(COLORS))

    def _on_system_scheme_changed(self, _scheme):
        if self._mode == "system":
            self.apply_to_app()
            self.theme_changed.emit(self.resolved_theme())


theme_manager = ThemeManager()


def card_container_qss(object_name="CardContainer"):
    return f"""
        #{object_name} {{
            background-color: {COLORS['surface_translucent']};
            border: 1px solid {COLORS['border']};
            border-radius: 14px;
        }}
    """


def modern_table_qss(accent_soft=None, accent_text=None):
    accent_soft = accent_soft or COLORS["primary_soft"]
    accent_text = accent_text or COLORS["primary_soft_text"]
    return f"""
        QTableWidget {{
            border: none;
            background-color: transparent;
            alternate-background-color: {COLORS['surface_subtle']};
            color: {COLORS['text_primary']};
            font-size: 13px;
            outline: none;
            selection-background-color: {accent_soft};
            selection-color: {accent_text};
        }}
        QHeaderView::section {{
            background-color: {COLORS['surface_subtle']};
            border: none;
            border-bottom: 1px solid {COLORS['border']};
            padding: 12px 10px;
            font-weight: 700;
            font-size: 12px;
            color: {COLORS['text_muted']};
        }}
        QTableWidget::item {{
            padding: 10px;
            border-bottom: 1px solid {COLORS['border']};
        }}
        QTableWidget::item:hover {{
            background-color: {COLORS['surface_hover']};
        }}
        QTableWidget::item:selected {{
            background-color: {accent_soft};
            color: {accent_text};
        }}
    """


def search_input_qss(focus_color=None):
    focus_color = focus_color or COLORS["primary_light"]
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


def primary_button_qss(start_color=None, end_color=None):
    start_color = start_color or COLORS["primary"]
    end_color = end_color or COLORS["primary_light"]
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
            background: {COLORS['border_strong']};
            color: {COLORS['text_muted']};
        }}
    """


def outline_button_qss(color=None, hover_bg="rgba(239, 68, 68, 0.12)"):
    color = color or COLORS["danger"]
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
            border-color: {COLORS['border_strong']};
            color: {COLORS['text_muted']};
            background-color: {COLORS['surface_subtle']};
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


def dialog_container_qss(object_name="MainContainer", radius=12):
    return f"""
        #{object_name} {{
            background-color: {COLORS['surface']};
            border-radius: {radius}px;
            border: 1px solid {COLORS['border_strong']};
        }}
    """


def _ensure_arrow_icons(color_hex):
    """Generates crisp up/down chevron PNGs for QSS subcontrols and returns forward-slash paths."""
    tag = color_hex.lstrip("#").lower()
    tmp_dir = tempfile.gettempdir()
    up_path = os.path.join(tmp_dir, f"vetvibe_arrow_up_{tag}.png").replace("\\", "/")
    down_path = os.path.join(tmp_dir, f"vetvibe_arrow_down_{tag}.png").replace("\\", "/")

    for path, is_up in ((up_path, True), (down_path, False)):
        if os.path.exists(path):
            continue
        pix = QPixmap(12, 12)
        pix.fill(Qt.transparent)
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(QColor(color_hex), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen)
        if is_up:
            painter.drawPolyline([QPointF(2.5, 8.0), QPointF(6.0, 4.0), QPointF(9.5, 8.0)])
        else:
            painter.drawPolyline([QPointF(2.5, 4.0), QPointF(6.0, 8.0), QPointF(9.5, 4.0)])
        painter.end()
        pix.save(path, "PNG")

    return up_path, down_path


def dialog_form_qss(accent_color):
    up_icon, down_icon = _ensure_arrow_icons(accent_color)
    return f"""
        QLabel {{
            font-size: 13px;
            color: {COLORS['text_secondary']};
            font-weight: 500;
            background: transparent;
        }}
        QLineEdit, QTextEdit, QDateEdit, QTimeEdit, QComboBox, QDoubleSpinBox {{
            background-color: {COLORS['surface_subtle']};
            border: 1px solid {COLORS['border_strong']};
            border-radius: 8px;
            padding: 8px 12px;
            color: {COLORS['text_primary']};
            font-size: 14px;
        }}
        QLineEdit:focus, QTextEdit:focus, QDateEdit:focus, QTimeEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {{
            border: 2px solid {accent_color};
            background-color: {COLORS['surface']};
        }}
        QDateEdit::drop-down, QComboBox::drop-down {{
            border: none;
            width: 30px;
            subcontrol-origin: border;
            subcontrol-position: center right;
        }}
        QDateEdit::down-arrow, QComboBox::down-arrow {{
            image: url("{down_icon}");
            width: 12px;
            height: 12px;
        }}
        QDoubleSpinBox, QTimeEdit {{
            padding-right: 30px;
        }}
        QDoubleSpinBox::up-button, QTimeEdit::up-button {{
            subcontrol-origin: border;
            subcontrol-position: top right;
            width: 28px;
            background: {COLORS['surface_subtle']};
            border-left: 1px solid {COLORS['border_strong']};
            border-bottom: 1px solid {COLORS['border']};
            border-top-right-radius: 8px;
        }}
        QDoubleSpinBox::down-button, QTimeEdit::down-button {{
            subcontrol-origin: border;
            subcontrol-position: bottom right;
            width: 28px;
            background: {COLORS['surface_subtle']};
            border-left: 1px solid {COLORS['border_strong']};
            border-bottom-right-radius: 8px;
        }}
        QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover,
        QTimeEdit::up-button:hover, QTimeEdit::down-button:hover {{
            background: {COLORS['surface_hover']};
        }}
        QDoubleSpinBox::up-button:pressed, QDoubleSpinBox::down-button:pressed,
        QTimeEdit::up-button:pressed, QTimeEdit::down-button:pressed {{
            background: {COLORS['primary_soft']};
        }}
        QDoubleSpinBox::up-arrow, QTimeEdit::up-arrow {{
            image: url("{up_icon}");
            width: 12px;
            height: 12px;
        }}
        QDoubleSpinBox::down-arrow, QTimeEdit::down-arrow {{
            image: url("{down_icon}");
            width: 12px;
            height: 12px;
        }}
        QComboBox QAbstractItemView {{
            background-color: {COLORS['surface']};
            color: {COLORS['text_primary']};
            border: 1px solid {COLORS['border_strong']};
            selection-background-color: {accent_color};
            selection-color: white;
            outline: 0;
        }}
        QCalendarWidget QWidget {{
            alternate-background-color: {COLORS['surface_subtle']};
            background-color: {COLORS['surface']};
            color: {COLORS['text_primary']};
        }}
        QCalendarWidget QWidget#qt_calendar_navigationbar {{
            background-color: {accent_color};
        }}
        QCalendarWidget QToolButton {{
            color: white;
            font-weight: bold;
            background: transparent;
            border: none;
            padding: 5px;
        }}
        QCalendarWidget QAbstractItemView:enabled {{
            color: {COLORS['text_primary']};
            background-color: {COLORS['surface']};
            selection-background-color: {accent_color};
            selection-color: white;
            outline: 0;
        }}
    """


def dialog_cancel_btn_qss():
    return f"""
        QPushButton {{
            background: {COLORS['surface_subtle']};
            border: 1px solid {COLORS['border_strong']};
            padding: 10px 20px;
            border-radius: 8px;
            font-weight: bold;
            color: {COLORS['text_secondary']};
        }}
        QPushButton:hover {{
            background: {COLORS['surface_hover']};
        }}
    """
