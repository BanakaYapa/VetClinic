import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPalette, QColor
from PySide6.QtCore import Qt
from database import DatabaseManager
from ui.main_window import MainWindow
from ui.theme import app_font, theme_manager

def main():
    app = QApplication(sys.argv)
    
    # 1. Force Fusion style & modern typography
    app.setStyle("Fusion")
    app.setFont(app_font())
    
    # 2. Apply saved theme (System / Light / Dark)
    theme_manager.apply_to_app(app)
    
    # Initialize Database
    db_manager = DatabaseManager()
    
    # Show Main Window in Fullscreen
    window = MainWindow(db_manager)
    window.showFullScreen()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
