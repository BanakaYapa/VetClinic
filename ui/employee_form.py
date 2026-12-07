import qtawesome as qta
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QFormLayout, QLineEdit, QMessageBox,
                               QDateEdit, QFrame, QLabel, QHBoxLayout, QPushButton,
                               QWidget, QComboBox)
from PySide6.QtCore import QDate, Qt, QSize, QRegularExpression
from PySide6.QtGui import QRegularExpressionValidator

ROLES = ["Veterinarian", "Vet Technician", "Receptionist", "Groomer", "Assistant", "Manager", "Other"]


class EmployeeForm(QDialog):
    PRIMARY = "#7B1FA2"
    SECONDARY = "#AB47BC"

    def __init__(self, parent=None, db_manager=None, employee_data=None):
        super().__init__(parent)
        self.db = db_manager
        self.employee_data = employee_data

        self.setWindowTitle("Edit Employee" if employee_data else "Add Employee")
        self.setFixedWidth(500)
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.container = QFrame(self)
        self.container.setObjectName("MainContainer")
        self.container.setStyleSheet("""
            #MainContainer { background-color: white; border-radius: 12px; border: 1px solid #ddd; }
        """)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.addWidget(self.container)

        inner = QVBoxLayout(self.container)
        inner.setContentsMargins(0, 0, 0, 0)
        inner.setSpacing(0)

        # Header
        header = QFrame()
        header.setFixedHeight(100)
        header.setObjectName("HeaderFrame")
        header.setStyleSheet(f"""
            #HeaderFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.PRIMARY}, stop:1 {self.SECONDARY});
                border-top-left-radius: 12px; border-top-right-radius: 12px;
            }}
        """)
        h = QHBoxLayout(header)
        h.setContentsMargins(25, 0, 25, 0)
        icon = QLabel()
        icon.setPixmap(qta.icon('fa5s.id-card', color='white').pixmap(QSize(40, 40)))
        h.addWidget(icon)
        title = QLabel("Edit Employee" if employee_data else "Register Employee")
        title.setStyleSheet("color: white; font-size: 20px; font-weight: bold;")
        h.addWidget(title)
        h.addStretch()
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(30, 30)
        close_btn.clicked.connect(self.reject)
        close_btn.setStyleSheet("""
            QPushButton { background: transparent; color: white; font-size: 18px; border: none; }
            QPushButton:hover { background: rgba(255,255,255,0.2); border-radius: 15px; }
        """)
        h.addWidget(close_btn)
        inner.addWidget(header)

        # Content
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(30, 20, 30, 20)
        content_layout.setSpacing(15)

        self.setStyleSheet(f"""
            QLabel {{ font-size: 13px; color: #555; font-weight: 500; }}
            QLineEdit, QDateEdit, QComboBox {{
                background-color: #fcfcfc; border: 1px solid #e0e0e0; border-radius: 8px;
                padding: 8px 12px; color: #333; font-size: 14px;
            }}
            QLineEdit:focus, QDateEdit:focus, QComboBox:focus {{
                border: 2px solid {self.PRIMARY}; background-color: #fff;
            }}
            QDateEdit::drop-down, QComboBox::drop-down {{ border: none; width: 30px; }}
            QDateEdit::down-arrow, QComboBox::down-arrow {{
                image: none; border-left: 5px solid transparent; border-right: 5px solid transparent;
                border-top: 5px solid {self.PRIMARY}; margin-right: 10px;
            }}
            QComboBox QAbstractItemView {{
                background-color: white; color: #333; border: 1px solid #ddd;
                selection-background-color: {self.PRIMARY}; selection-color: white; outline: 0;
            }}
            QCalendarWidget QWidget#qt_calendar_navigationbar {{ background-color: {self.PRIMARY}; }}
            QCalendarWidget QToolButton {{ color: white; background: transparent; border: none; }}
            QCalendarWidget QAbstractItemView:enabled {{
                color: #333; background-color: white;
                selection-background-color: {self.PRIMARY}; selection-color: white;
            }}
        """)

        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignRight)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Dr. Jane Silva")
        self.role_combo = QComboBox()
        self.role_combo.addItems(ROLES)
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+94 77 123 4567")
        self.phone_input.setValidator(QRegularExpressionValidator(QRegularExpression(r"^[0-9\+\-\s]*$"), self.phone_input))
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("name@example.com")
        self.joined_input = QDateEdit(QDate.currentDate())
        self.joined_input.setCalendarPopup(True)
        self.joined_input.setDisplayFormat("yyyy-MM-dd")
        self.status_combo = QComboBox()
        self.status_combo.addItems(["Active", "Inactive"])

        form.addRow("Full Name", self.name_input)
        form.addRow("Role", self.role_combo)
        form.addRow("Phone", self.phone_input)
        form.addRow("Email", self.email_input)
        form.addRow("Joined", self.joined_input)
        form.addRow("Status", self.status_combo)

        if employee_data:
            self.name_input.setText(employee_data['name'])
            idx = self.role_combo.findText(employee_data['role'])
            if idx == -1:
                self.role_combo.addItem(employee_data['role'])
                idx = self.role_combo.count() - 1
            self.role_combo.setCurrentIndex(idx)
            self.phone_input.setText(employee_data.get('phone') or "")
            self.email_input.setText(employee_data.get('email') or "")
            if employee_data.get('joined_date'):
                self.joined_input.setDate(QDate.fromString(employee_data['joined_date'], "yyyy-MM-dd"))
            self.status_combo.setCurrentText(employee_data.get('status') or "Active")

        content_layout.addLayout(form)

        footer = QHBoxLayout()
        footer.setContentsMargins(0, 10, 0, 0)
        footer.addStretch()
        cancel = QPushButton("Cancel")
        cancel.setMinimumWidth(100)
        cancel.clicked.connect(self.reject)
        cancel.setStyleSheet("""
            QPushButton { background: white; border: 1px solid #ddd; padding: 10px 20px;
                          border-radius: 8px; font-weight: bold; color: #666; }
            QPushButton:hover { background: #f5f5f5; }
        """)
        footer.addWidget(cancel)
        save = QPushButton("Update Employee" if employee_data else "Save Employee")
        save.setMinimumWidth(150)
        save.setCursor(Qt.PointingHandCursor)
        save.clicked.connect(self.save_employee)
        save.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {self.PRIMARY}, stop:1 {self.SECONDARY});
                color: white; border: none; padding: 10px 20px; border-radius: 8px; font-weight: bold;
            }}
            QPushButton:hover {{ background: {self.PRIMARY}; }}
        """)
        footer.addWidget(save)
        content_layout.addLayout(footer)
        inner.addWidget(content)

    def save_employee(self):
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Missing Fields", "Please provide the employee's name.")
            return
        if email and ("@" not in email or "." not in email.split("@")[-1]):
            QMessageBox.warning(self, "Invalid Email", "Please enter a valid email address.")
            return

        args = (
            name,
            self.role_combo.currentText(),
            self.phone_input.text().strip(),
            email,
            self.joined_input.date().toString("yyyy-MM-dd"),
            self.status_combo.currentText(),
        )
        if self.employee_data:
            ok = self.db.update_employee(self.employee_data['id'], *args)
        else:
            ok = self.db.add_employee(*args)
        if ok:
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to save employee.")
