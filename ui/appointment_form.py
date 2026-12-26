import qtawesome as qta
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QLineEdit, 
                               QDateEdit, QTimeEdit, QComboBox, QPushButton, 
                               QHBoxLayout, QLabel, QMessageBox, QFrame, QWidget)
from PySide6.QtCore import QDate, QTime, Qt, QSize
from ui.theme import dialog_container_qss, dialog_form_qss, dialog_cancel_btn_qss

class AppointmentForm(QDialog):
    def __init__(self, parent, db_manager, selected_date=None, patient_id=None):
        super().__init__(parent)
        self.db = db_manager
        
        self.setWindowTitle("Schedule Appointment")
        self.setFixedWidth(500)
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        # Main container
        self.container = QFrame(self)
        self.container.setObjectName("MainContainer")
        self.container.setStyleSheet(dialog_container_qss("MainContainer", 12))
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.addWidget(self.container)
        
        inner_layout = QVBoxLayout(self.container)
        inner_layout.setContentsMargins(0, 0, 0, 0)
        inner_layout.setSpacing(0)

        # 1. Header with Gradient (Teal)
        self.header = QFrame()
        self.header.setFixedHeight(100)
        self.header.setObjectName("HeaderFrame")
        self.header.setStyleSheet("""
            #HeaderFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #00897B, stop:1 #26A69A);
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }
        """)
        
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(25, 0, 25, 0)
        
        icon_lbl = QLabel()
        icon_lbl.setPixmap(qta.icon('fa5s.calendar-check', color='white').pixmap(QSize(40, 40)))
        header_layout.addWidget(icon_lbl)
        
        title_lbl = QLabel("Schedule Appointment")
        title_lbl.setStyleSheet("color: white; font-size: 20px; font-weight: bold;")
        header_layout.addWidget(title_lbl)
        header_layout.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(30, 30)
        close_btn.clicked.connect(self.reject)
        close_btn.setStyleSheet("""
            QPushButton { background: transparent; color: white; font-size: 18px; border: none; }
            QPushButton:hover { background: rgba(255,255,255,0.2); border-radius: 15px; }
        """)
        header_layout.addWidget(close_btn)
        
        inner_layout.addWidget(self.header)

        # 2. Content Area
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(30, 20, 30, 20)
        content_layout.setSpacing(15)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        form_layout.setLabelAlignment(Qt.AlignRight)

        self.setStyleSheet(dialog_form_qss("#00897B"))

        # Patient Selection
        self.patient_combo = QComboBox()
        self.patient_combo.addItem("General Event (No Patient)", None)
        patients = self.db.get_all_patients()
        for p in patients:
            self.patient_combo.addItem(f"{p['name']} ({p['species']})", p['id'])
        if patient_id is not None:
            idx = self.patient_combo.findData(patient_id)
            if idx != -1:
                self.patient_combo.setCurrentIndex(idx)
        
        # Title / Reason
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("e.g. Vaccination, Surgery, Meeting")
        
        # Date & Time
        self.date_input = QDateEdit(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        if selected_date:
            self.date_input.setDate(selected_date)
            
        self.time_input = QTimeEdit(QTime.currentTime())
        self.time_input.setMinimumWidth(150)
        
        form_layout.addRow("Patient", self.patient_combo)
        form_layout.addRow("Reason", self.title_input)
        form_layout.addRow("Date", self.date_input)
        form_layout.addRow("Time", self.time_input)
        
        content_layout.addLayout(form_layout)
        
        # Footer
        footer_layout = QHBoxLayout()
        footer_layout.setContentsMargins(0, 10, 0, 0)
        footer_layout.addStretch()
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setMinimumWidth(100)
        self.cancel_btn.clicked.connect(self.reject)
        self.cancel_btn.setStyleSheet(dialog_cancel_btn_qss())
        footer_layout.addWidget(self.cancel_btn)
        
        self.save_btn = QPushButton("Schedule")
        self.save_btn.setMinimumWidth(140)
        self.save_btn.clicked.connect(self.save_appointment)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00897B, stop:1 #26A69A);
                color: white; border: none; padding: 10px 20px; border-radius: 8px; font-weight: bold;
            }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00695C, stop:1 #00897B); }
        """)
        footer_layout.addWidget(self.save_btn)
        
        content_layout.addLayout(footer_layout)
        inner_layout.addWidget(content_widget)

    def save_appointment(self):
        title = self.title_input.text().strip()
        if not title:
            QMessageBox.warning(self, "Invalid Entry", "Please provide a reason for the appointment.")
            return
            
        date = self.date_input.date().toString("yyyy-MM-dd")
        time = self.time_input.time().toString("HH:mm")
        patient_id = self.patient_combo.currentData()
        
        self.db.add_appointment(patient_id, title, date, time)
        self.accept()
