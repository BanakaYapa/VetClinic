import qtawesome as qta
from PySide6.QtCore import QDate, Qt, QSize
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDateEdit, QDialog, QFormLayout, QFrame,
    QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QTextEdit,
    QVBoxLayout, QWidget
)
from ui.theme import dialog_cancel_btn_qss, dialog_container_qss, dialog_form_qss

COMMON_PRODUCTS = [
    "Rabies",
    "DHPP / 5-in-1",
    "Parvovirus",
    "FVRCP (Cat 3-in-1)",
    "Deworming (Broad Spectrum)",
    "Tick & Flea Prevention",
]


class VaccinationForm(QDialog):
    PRIMARY = "#0D9488"
    SECONDARY = "#14B8A6"

    def __init__(self, parent=None, db_manager=None, patient_id=None):
        super().__init__(parent)
        self.db = db_manager

        self.setWindowTitle("Record Vaccination / Deworming")
        self.setFixedWidth(540)
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.container = QFrame(self)
        self.container.setObjectName("MainContainer")
        self.container.setStyleSheet(dialog_container_qss("MainContainer", 12))

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.addWidget(self.container)

        inner = QVBoxLayout(self.container)
        inner.setContentsMargins(0, 0, 0, 0)
        inner.setSpacing(0)

        # Header
        header = QFrame()
        header.setFixedHeight(96)
        header.setObjectName("HeaderFrame")
        header.setStyleSheet(f"""
            #HeaderFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {self.PRIMARY}, stop:1 {self.SECONDARY});
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }}
        """)
        h = QHBoxLayout(header)
        h.setContentsMargins(25, 0, 25, 0)
        icon = QLabel()
        icon.setPixmap(qta.icon("fa5s.syringe", color="white").pixmap(QSize(36, 36)))
        h.addWidget(icon)
        title = QLabel("Vaccination / Deworming")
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
        content_layout.setSpacing(14)

        self.setStyleSheet(dialog_form_qss(self.PRIMARY))

        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignRight)

        self.patient_combo = QComboBox()
        self.patient_combo.addItem("Select Patient...", None)
        for p in self.db.get_all_patients():
            self.patient_combo.addItem(f"{p['name']} ({p['owner_name']})", p["id"])
        if patient_id is not None:
            idx = self.patient_combo.findData(patient_id)
            if idx != -1:
                self.patient_combo.setCurrentIndex(idx)

        self.type_combo = QComboBox()
        self.type_combo.addItems(["Vaccination", "Deworming"])
        self.type_combo.currentTextChanged.connect(self._on_type_changed)

        self.product_combo = QComboBox()
        self.product_combo.setEditable(True)
        self.product_combo.addItems(COMMON_PRODUCTS)
        self.product_combo.setCurrentText("")
        self.product_combo.lineEdit().setPlaceholderText("e.g. Rabies, DHPP, Drontal...")

        self.batch_input = QLineEdit()
        self.batch_input.setPlaceholderText("Optional batch / lot number")

        today = QDate.currentDate()
        self.date_given_input = QDateEdit(today)
        self.date_given_input.setCalendarPopup(True)
        self.date_given_input.setDisplayFormat("yyyy-MM-dd")

        self.no_due_cb = QCheckBox("No booster / follow-up due")
        self.no_due_cb.toggled.connect(lambda c: self.due_date_input.setEnabled(not c))

        self.due_date_input = QDateEdit(today.addYears(1))
        self.due_date_input.setCalendarPopup(True)
        self.due_date_input.setDisplayFormat("yyyy-MM-dd")

        due_row = QVBoxLayout()
        due_row.setSpacing(6)
        due_row.addWidget(self.due_date_input)
        due_row.addWidget(self.no_due_cb)

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Optional clinical notes...")
        self.notes_input.setMaximumHeight(85)

        form.addRow("Patient", self.patient_combo)
        form.addRow("Category", self.type_combo)
        form.addRow("Vaccine / Product", self.product_combo)
        form.addRow("Batch / Lot No.", self.batch_input)
        form.addRow("Date Given", self.date_given_input)
        form.addRow("Next Due Date", due_row)
        form.addRow("Notes", self.notes_input)

        content_layout.addLayout(form)

        footer = QHBoxLayout()
        footer.setContentsMargins(0, 10, 0, 0)
        footer.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setMinimumWidth(100)
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setStyleSheet(dialog_cancel_btn_qss())
        footer.addWidget(cancel_btn)

        save_btn = QPushButton("Save Record")
        save_btn.setMinimumWidth(140)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self.save_record)
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {self.PRIMARY}, stop:1 {self.SECONDARY});
                color: white; border: none; padding: 10px 20px; border-radius: 8px; font-weight: bold;
            }}
            QPushButton:hover {{ background: {self.PRIMARY}; }}
        """)
        footer.addWidget(save_btn)
        content_layout.addLayout(footer)
        inner.addWidget(content)

    def _on_type_changed(self, record_type):
        base = self.date_given_input.date()
        if record_type == "Deworming":
            self.due_date_input.setDate(base.addMonths(3))
        else:
            self.due_date_input.setDate(base.addYears(1))

    def save_record(self):
        patient_id = self.patient_combo.currentData()
        product = self.product_combo.currentText().strip()
        if patient_id is None:
            QMessageBox.warning(self, "Invalid Entry", "Please select a patient.")
            return
        if not product:
            QMessageBox.warning(self, "Invalid Entry", "Please enter a vaccine or product name.")
            return

        date_given = self.date_given_input.date().toString("yyyy-MM-dd")
        next_due = "" if self.no_due_cb.isChecked() else self.due_date_input.date().toString("yyyy-MM-dd")

        ok = self.db.add_vaccination(
            patient_id=patient_id,
            vaccine_name=product,
            record_type=self.type_combo.currentText(),
            batch_no=self.batch_input.text().strip(),
            date_given=date_given,
            next_due_date=next_due,
            notes=self.notes_input.toPlainText().strip(),
        )
        if ok:
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to save vaccination record.")
