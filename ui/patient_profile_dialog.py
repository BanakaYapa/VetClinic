import qtawesome as qta
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame,
    QWidget, QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView,
    QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QDate, QSize, Signal
from PySide6.QtGui import QColor
from ui.theme import COLORS, modern_table_qss, primary_button_qss
from ui.treatment_form import TreatmentForm
from ui.gce_form import GceForm
from ui.appointment_form import AppointmentForm
from ui.vaccination_form import VaccinationForm
from ui.custom_dialogs import RecordDetailsDialog
from ui.pdf_export import export_patient_summary_pdf
from ui.toast import Toast


def calculate_age(dob_str):
    if not dob_str:
        return "DOB not set"
    dob = QDate.fromString(dob_str, "yyyy-MM-dd")
    if not dob.isValid():
        return "DOB not set"
    today = QDate.currentDate()
    if dob > today:
        return "DOB in future"

    years = today.year() - dob.year()
    months = today.month() - dob.month()
    if today.day() < dob.day():
        months -= 1
    if months < 0:
        years -= 1
        months += 12

    if years > 0 and months > 0:
        return f"{years} yr{'s' if years != 1 else ''} {months} mo{'s' if months != 1 else ''}"
    if years > 0:
        return f"{years} yr{'s' if years != 1 else ''}"
    if months > 0:
        return f"{months} mo{'s' if months != 1 else ''}"
    days = dob.daysTo(today)
    return f"{days} day{'s' if days != 1 else ''}"


class PatientProfileDialog(QDialog):
    data_changed = Signal()

    def __init__(self, parent, db_manager, patient_id):
        super().__init__(parent)
        self.db = db_manager
        self.patient_id = patient_id

        self.setWindowTitle("Patient Profile")
        self.resize(900, 660)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 12, 12, 12)

        self.container = QFrame()
        self.container.setObjectName("ProfileContainer")
        self.container.setStyleSheet(f"""
            #ProfileContainer {{
                background-color: {COLORS['bg_canvas']};
                border-radius: 16px;
                border: 1px solid {COLORS['border_strong']};
            }}
        """)
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(28)
        shadow.setXOffset(0)
        shadow.setYOffset(8)
        shadow.setColor(QColor(15, 23, 42, 60))
        self.container.setGraphicsEffect(shadow)
        outer.addWidget(self.container)

        root = QVBoxLayout(self.container)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Header
        header = QFrame()
        header.setObjectName("ProfileHeader")
        header.setStyleSheet("""
            #ProfileHeader {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0F172A, stop:1 #0284C7);
                border-top-left-radius: 16px;
                border-top-right-radius: 16px;
            }
            QLabel { background: transparent; border: none; color: white; }
        """)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(24, 20, 24, 20)
        h_layout.setSpacing(16)

        avatar = QLabel()
        avatar.setFixedSize(56, 56)
        avatar.setAlignment(Qt.AlignCenter)
        avatar.setPixmap(qta.icon("fa5s.paw", color="#38BDF8").pixmap(QSize(28, 28)))
        avatar.setStyleSheet("background-color: rgba(255, 255, 255, 0.12); border-radius: 16px;")
        h_layout.addWidget(avatar)

        info_col = QVBoxLayout()
        info_col.setSpacing(4)
        self.lbl_name = QLabel("Patient")
        self.lbl_name.setStyleSheet("font-size: 22px; font-weight: 800; color: white;")
        self.lbl_meta = QLabel("")
        self.lbl_meta.setStyleSheet("font-size: 13px; color: #BAE6FD; font-weight: 500;")
        self.lbl_owner = QLabel("")
        self.lbl_owner.setStyleSheet("font-size: 13px; color: #E2E8F0;")
        info_col.addWidget(self.lbl_name)
        info_col.addWidget(self.lbl_meta)
        info_col.addWidget(self.lbl_owner)
        h_layout.addLayout(info_col, 1)

        # Spend Badge
        self.lbl_spend = QLabel("Total Spent: Rs. 0.00")
        self.lbl_spend.setStyleSheet("""
            background-color: rgba(255, 255, 255, 0.14);
            color: #F8FAFC;
            padding: 8px 14px;
            border-radius: 10px;
            font-size: 13px;
            font-weight: 700;
        """)
        h_layout.addWidget(self.lbl_spend)

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(32, 32)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.accept)
        close_btn.setStyleSheet("""
            QPushButton { background: transparent; color: white; font-size: 18px; border: none; border-radius: 16px; }
            QPushButton:hover { background: rgba(255, 255, 255, 0.2); }
        """)
        h_layout.addWidget(close_btn, alignment=Qt.AlignTop)
        root.addWidget(header)

        # Body
        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(20, 16, 20, 16)
        body_layout.setSpacing(14)

        # Quick Actions
        actions = QHBoxLayout()
        actions.setSpacing(10)

        self.btn_add_treatment = QPushButton("+ Add Treatment")
        self.btn_add_treatment.setCursor(Qt.PointingHandCursor)
        self.btn_add_treatment.setStyleSheet(primary_button_qss(COLORS["primary"], COLORS["primary_light"]))
        self.btn_add_treatment.clicked.connect(self.open_add_treatment)
        actions.addWidget(self.btn_add_treatment)

        self.btn_add_gce = QPushButton("+ New GCE Exam")
        self.btn_add_gce.setCursor(Qt.PointingHandCursor)
        self.btn_add_gce.setStyleSheet(primary_button_qss(COLORS["indigo"], "#6366F1"))
        self.btn_add_gce.clicked.connect(self.open_add_gce)
        actions.addWidget(self.btn_add_gce)

        self.btn_add_appt = QPushButton("+ Schedule Appointment")
        self.btn_add_appt.setCursor(Qt.PointingHandCursor)
        self.btn_add_appt.setStyleSheet(primary_button_qss("#0D9488", "#14B8A6"))
        self.btn_add_appt.clicked.connect(self.open_add_appointment)
        actions.addWidget(self.btn_add_appt)

        self.btn_add_vacc = QPushButton("+ Vaccine / Deworming")
        self.btn_add_vacc.setCursor(Qt.PointingHandCursor)
        self.btn_add_vacc.setStyleSheet(primary_button_qss("#0F766E", "#0D9488"))
        self.btn_add_vacc.clicked.connect(self.open_add_vaccination)
        actions.addWidget(self.btn_add_vacc)

        actions.addStretch()

        self.btn_export_pdf = QPushButton(" Medical Summary PDF")
        self.btn_export_pdf.setIcon(qta.icon("fa5s.file-pdf", color="white"))
        self.btn_export_pdf.setCursor(Qt.PointingHandCursor)
        self.btn_export_pdf.setStyleSheet(primary_button_qss(COLORS["success_dark"], COLORS["success"]))
        self.btn_export_pdf.clicked.connect(self.export_summary_pdf)
        actions.addWidget(self.btn_export_pdf)

        body_layout.addLayout(actions)

        # Clinical History Tabs
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(f"""
            QTabWidget::pane {{
                background-color: {COLORS['surface']};
                border: 1px solid {COLORS['border']};
                border-radius: 12px;
                padding: 8px;
            }}
            QTabBar::tab {{
                background: {COLORS['tab_bg']};
                color: {COLORS['text_secondary']};
                padding: 9px 18px;
                margin-right: 6px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                font-weight: 600;
                font-size: 13px;
            }}
            QTabBar::tab:selected {{
                background: {COLORS['surface']};
                color: {COLORS['primary_light']};
                border: 1px solid {COLORS['border']};
                border-bottom: none;
            }}
        """)

        self.treatments_table = self._make_table(["Date", "Age", "Weight", "Diagnosis", "Details", "Cost"])
        self.treatments_table.cellDoubleClicked.connect(self._view_treatment_details)

        self.gce_table = self._make_table(["Date", "Temp (°C)", "Examination Details"])
        self.gce_table.cellDoubleClicked.connect(self._view_gce_details)

        self.appts_table = self._make_table(["Date", "Time", "Reason", "Status"])
        self.vacc_table = self._make_table(["Date Given", "Category", "Vaccine / Product", "Batch #", "Next Due", "Notes"])
        self.complaints_table = self._make_table(["Date", "Status", "Description"])

        self.tabs.addTab(self.treatments_table, "Treatments (0)")
        self.tabs.addTab(self.gce_table, "GCE Exams (0)")
        self.tabs.addTab(self.appts_table, "Appointments (0)")
        self.tabs.addTab(self.vacc_table, "Vaccinations (0)")
        self.tabs.addTab(self.complaints_table, "Complaints (0)")
        body_layout.addWidget(self.tabs, 1)

        # Footer
        footer = QHBoxLayout()
        footer.addStretch()
        btn_close = QPushButton("Close")
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.setMinimumWidth(110)
        btn_close.clicked.connect(self.accept)
        btn_close.setStyleSheet(f"""
            QPushButton {{
                background: {COLORS['surface']}; border: 1px solid {COLORS['border_strong']}; color: {COLORS['text_primary']};
                padding: 8px 18px; border-radius: 10px; font-weight: 600;
            }}
            QPushButton:hover {{ background: {COLORS['surface_hover']}; }}
        """)
        footer.addWidget(btn_close)
        body_layout.addLayout(footer)

        root.addWidget(body, 1)
        self.load_profile()

    def _make_table(self, headers):
        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setFocusPolicy(Qt.NoFocus)
        table.setShowGrid(False)
        table.setAlternatingRowColors(True)
        table.setWordWrap(True)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(40)
        table.setStyleSheet(modern_table_qss())
        return table

    def load_profile(self):
        patient = self.db.get_patient(self.patient_id)
        if not patient:
            return

        p = dict(patient)
        self.lbl_name.setText(p["name"])
        breed = p.get("breed") or "Unspecified breed"
        dob = p.get("dob") or "-"
        age_str = calculate_age(p.get("dob"))
        self.lbl_meta.setText(f"{p['species']} • {breed}  |  Age: {age_str} (DOB: {dob})")
        contact = p.get("contact_info") or "No contact"
        self.lbl_owner.setText(f"Owner: {p['owner_name']}  •  {contact}")

        # Treatments
        treatments = self.db.get_patient_treatments(self.patient_id)
        total_spent = sum(float(t["cost"] or 0.0) for t in treatments)
        self.lbl_spend.setText(f"Total Spent: Rs. {total_spent:,.2f}")
        self.tabs.setTabText(0, f"Treatments ({len(treatments)})")
        self.treatments_table.setRowCount(0)
        for row, t in enumerate(treatments):
            self.treatments_table.insertRow(row)
            self.treatments_table.setItem(row, 0, QTableWidgetItem(t["date"]))
            self.treatments_table.setItem(row, 1, QTableWidgetItem(t["age"] or "-"))
            self.treatments_table.setItem(row, 2, QTableWidgetItem(f"{t['weight']} kg" if t["weight"] else "-"))
            self.treatments_table.setItem(row, 3, QTableWidgetItem(t["diagnosis"] or "-"))
            self.treatments_table.setItem(row, 4, QTableWidgetItem(t["treatment_details"] or "-"))
            self.treatments_table.setItem(row, 5, QTableWidgetItem(f"Rs. {float(t['cost'] or 0.0):,.2f}"))

        # GCE Exams
        gces = self.db.get_patient_gce(self.patient_id)
        self.tabs.setTabText(1, f"GCE Exams ({len(gces)})")
        self.gce_table.setRowCount(0)
        for row, g in enumerate(gces):
            self.gce_table.insertRow(row)
            self.gce_table.setItem(row, 0, QTableWidgetItem(g["date"]))
            temp = g["temperature"]
            temp_item = QTableWidgetItem(f"{temp}°C" if temp is not None else "-")
            if temp is not None:
                if temp > 39.5:
                    temp_item.setForeground(Qt.red)
                elif temp < 37.5:
                    temp_item.setForeground(Qt.blue)
                else:
                    temp_item.setForeground(Qt.darkGreen)
            self.gce_table.setItem(row, 1, temp_item)
            self.gce_table.setItem(row, 2, QTableWidgetItem(g["description"]))

        # Appointments
        appts = self.db.get_patient_appointments(self.patient_id)
        self.tabs.setTabText(2, f"Appointments ({len(appts)})")
        self.appts_table.setRowCount(0)
        for row, a in enumerate(appts):
            self.appts_table.insertRow(row)
            self.appts_table.setItem(row, 0, QTableWidgetItem(a["date"]))
            self.appts_table.setItem(row, 1, QTableWidgetItem(a["time"]))
            self.appts_table.setItem(row, 2, QTableWidgetItem(a["title"]))
            status = a.get("status") or "Scheduled"
            st_item = QTableWidgetItem(status)
            if status == "Completed":
                st_item.setForeground(Qt.darkGreen)
            elif status == "Cancelled":
                st_item.setForeground(Qt.red)
            self.appts_table.setItem(row, 3, st_item)

        # Vaccinations
        vaccs = self.db.get_patient_vaccinations(self.patient_id)
        self.tabs.setTabText(3, f"Vaccinations ({len(vaccs)})")
        self.vacc_table.setRowCount(0)
        today_str = QDate.currentDate().toString("yyyy-MM-dd")
        soon_str = QDate.currentDate().addDays(14).toString("yyyy-MM-dd")
        for row, v in enumerate(vaccs):
            self.vacc_table.insertRow(row)
            self.vacc_table.setItem(row, 0, QTableWidgetItem(v["date_given"]))
            self.vacc_table.setItem(row, 1, QTableWidgetItem(v.get("record_type") or "Vaccination"))
            self.vacc_table.setItem(row, 2, QTableWidgetItem(v["vaccine_name"]))
            self.vacc_table.setItem(row, 3, QTableWidgetItem(v.get("batch_no") or "-"))
            due = v.get("next_due_date") or "-"
            due_item = QTableWidgetItem(due)
            if due != "-":
                if due < today_str:
                    due_item.setText(f"{due} (Overdue)")
                    due_item.setForeground(Qt.red)
                elif due <= soon_str:
                    due_item.setText(f"{due} (Due Soon)")
                    due_item.setForeground(QColor("#D97706"))
                else:
                    due_item.setForeground(Qt.darkGreen)
            self.vacc_table.setItem(row, 4, due_item)
            self.vacc_table.setItem(row, 5, QTableWidgetItem(v.get("notes") or "-"))

        # Complaints
        complaints = self.db.get_patient_complaints(self.patient_id)
        self.tabs.setTabText(4, f"Complaints ({len(complaints)})")
        self.complaints_table.setRowCount(0)
        for row, c in enumerate(complaints):
            self.complaints_table.insertRow(row)
            self.complaints_table.setItem(row, 0, QTableWidgetItem(c["date"]))
            st_item = QTableWidgetItem(c["status"])
            st_item.setForeground(Qt.darkGreen if c["status"] == "Resolved" else Qt.red)
            self.complaints_table.setItem(row, 1, st_item)
            self.complaints_table.setItem(row, 2, QTableWidgetItem(c["description"]))

    def _view_treatment_details(self, row, _col):
        data = {
            "Date": self.treatments_table.item(row, 0).text(),
            "Patient": self.lbl_name.text(),
            "Age": self.treatments_table.item(row, 1).text(),
            "Weight": self.treatments_table.item(row, 2).text(),
            "Diagnosis": self.treatments_table.item(row, 3).text(),
            "Treatment Details": self.treatments_table.item(row, 4).text(),
            "Cost": self.treatments_table.item(row, 5).text(),
        }
        RecordDetailsDialog(self, "Treatment Details", data, icon_name="fa5s.stethoscope").exec()

    def _view_gce_details(self, row, _col):
        data = {
            "Date": self.gce_table.item(row, 0).text(),
            "Patient": self.lbl_name.text(),
            "Temperature": self.gce_table.item(row, 1).text(),
            "Examination Details": self.gce_table.item(row, 2).text(),
        }
        RecordDetailsDialog(self, "Examination Details", data, icon_name="fa5s.notes-medical").exec()

    def open_add_treatment(self):
        form = TreatmentForm(self, self.db, self.patient_id)
        if form.exec():
            self.load_profile()
            self.tabs.setCurrentIndex(0)
            self.data_changed.emit()
            Toast.show_message(self.parent() or self, "Treatment record saved.")

    def open_add_gce(self):
        form = GceForm(self, self.db, patient_id=self.patient_id)
        if form.exec():
            self.load_profile()
            self.tabs.setCurrentIndex(1)
            self.data_changed.emit()
            Toast.show_message(self.parent() or self, "GCE examination saved.")

    def open_add_appointment(self):
        form = AppointmentForm(self, self.db, patient_id=self.patient_id)
        if form.exec():
            self.load_profile()
            self.tabs.setCurrentIndex(2)
            self.data_changed.emit()
            Toast.show_message(self.parent() or self, "Appointment scheduled.")

    def open_add_vaccination(self):
        form = VaccinationForm(self, self.db, patient_id=self.patient_id)
        if form.exec():
            self.load_profile()
            self.tabs.setCurrentIndex(3)
            self.data_changed.emit()
            Toast.show_message(self.parent() or self, "Vaccination / deworming record saved.")

    def export_summary_pdf(self):
        patient = self.db.get_patient(self.patient_id)
        age_str = calculate_age(patient["dob"]) if patient and "dob" in patient.keys() else ""
        export_patient_summary_pdf(self, self.db, self.patient_id, age_str=age_str)
