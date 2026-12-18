import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPalette, QColor
from PySide6.QtCore import Qt
from database import DatabaseManager
from ui.main_window import MainWindow
from ui.theme import COLORS, GLOBAL_QSS, app_font

def main():
    app = QApplication(sys.argv)
    
    # 1. Force Fusion style & modern typography
    app.setStyle("Fusion")
    app.setFont(app_font())
    app.setStyleSheet(GLOBAL_QSS)
    
    # 2. Enforce Static Light Palette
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
    palette.setColor(QPalette.Link, QColor(COLORS["primary"]))
    palette.setColor(QPalette.Highlight, QColor(COLORS["primary"]))
    palette.setColor(QPalette.HighlightedText, Qt.white)
    
    app.setPalette(palette)
    
    # Initialize Database
    db_manager = DatabaseManager()
    
    # Show Main Window
    window = MainWindow(db_manager)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
