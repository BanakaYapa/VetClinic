from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QPushButton, QStackedWidget, QLabel, QFrame, QMenu,
                               QWidgetAction, QMessageBox, QFileDialog, QComboBox)
from PySide6.QtCore import Qt, QDate, QSize
import qtawesome as qta
from ui.sidebar import Sidebar
from ui.dashboard import Dashboard
from ui.patient_form import PatientForm
from ui.treatment_form import TreatmentForm
from ui.appointment_form import AppointmentForm
from ui.complaint_form import ComplaintForm
from ui.gce_form import GceForm
from ui.views import PatientListView, PatientDetailView, TreatmentListView, ComplaintListView, GceListView
from ui.schedule_view import ScheduleView
from ui.custom_dialogs import ConfirmationDialog
from ui.toast import Toast
from ui.employee_form import EmployeeForm
from ui.employee_view import EmployeeListView
from ui.reports_view import ReportsView
from ui.patient_profile_dialog import PatientProfileDialog
from ui.theme import COLORS, card_container_qss, modern_table_qss, primary_button_qss, theme_manager

class MainWindow(QMainWindow):
    def __init__(self, db_manager):
        super().__init__()
        self.setWindowTitle("Veterinary Clinic Management")
        self.resize(1200, 800)
        self.db = db_manager
        
        # Main Layout: Sidebar + Content
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.page_selected.connect(self.switch_page)
        main_layout.addWidget(self.sidebar)

        # 2. Right Side (Top Bar + Stacked Content)
        self.right_panel = QWidget()
        self.right_panel.setObjectName("MainContentPanel")
        right_layout = QVBoxLayout(self.right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)
        
        # Top Bar
        self.setup_top_bar(right_layout)

        # Content Stack
        self.stack = QStackedWidget()
        right_layout.addWidget(self.stack)
        
        # Page 1: Dashboard
        self.dashboard_page = Dashboard(self.db)
        self.stack.addWidget(self.dashboard_page)
        
        # Page 2: Clients (Split View: List + Details)
        self.clients_page = QWidget()
        self.setup_clients_page()
        self.stack.addWidget(self.clients_page)

        # Page 3: Treatments (Global List)
        self.treatments_page = TreatmentListView(self.db)
        self.treatments_page.treatments_changed.connect(self.dashboard_page.refresh)
        self.stack.addWidget(self.treatments_page)

        # Page 4: Schedule
        self.schedule_page = ScheduleView(self.db)
        self.schedule_page.appointments_changed.connect(self.dashboard_page.refresh)
        self.stack.addWidget(self.schedule_page)

        # Page 5+: Placeholders & Reports
        self.stack.addWidget(self.create_placeholder("Medicines"))
        self.stack.addWidget(self.create_placeholder("Inventory"))
        self.reports_page = ReportsView(self.db)
        self.stack.addWidget(self.reports_page)
        
        # Page 8: Complaints
        self.complaints_page = ComplaintListView(self.db)
        self.complaints_page.btn_add.clicked.connect(self.open_add_complaint)
        self.complaints_page.btn_resolve.clicked.connect(self.resolve_complaint)
        self.complaints_page.btn_delete.clicked.connect(self.delete_complaint)
        self.stack.addWidget(self.complaints_page)
        
        # Page 9: GCE
        self.gce_page = GceListView(self.db)
        self.gce_page.btn_add.clicked.connect(self.open_add_gce)
        self.gce_page.btn_delete.clicked.connect(self.delete_gce_record)
        self.stack.addWidget(self.gce_page)
        
        # Page 10: Employees
        self.employees_page = EmployeeListView(self.db)
        self.employees_page.btn_add.clicked.connect(self.open_add_employee)
        self.employees_page.btn_edit.clicked.connect(self.edit_employee)
        self.employees_page.btn_delete.clicked.connect(self.delete_employee)
        self.employees_page.table.cellDoubleClicked.connect(lambda *_: self.edit_employee())
        self.stack.addWidget(self.employees_page)
        
        main_layout.addWidget(self.right_panel)
        
        # Apply initial theme and subscribe to live theme changes
        theme_manager.theme_changed.connect(self.apply_global_styles)
        self.apply_global_styles()

    def setup_top_bar(self, layout):
        self.top_bar = QFrame()
        self.top_bar.setFixedHeight(64)
        self.top_bar.setObjectName("TopBar")
        
        tb_layout = QHBoxLayout(self.top_bar)
        tb_layout.setContentsMargins(24, 0, 24, 0)
        tb_layout.setSpacing(12)
        
        title = QLabel("Dashboard")
        self.lbl_page_title = title
        tb_layout.addWidget(title)
        
        tb_layout.addStretch()

        # Theme Switcher (System / Light / Dark)
        self.theme_combo = QComboBox()
        self.theme_combo.addItem(qta.icon("fa5s.desktop", color="#64748B"), "System", "system")
        self.theme_combo.addItem(qta.icon("fa5s.sun", color="#F59E0B"), "Light", "light")
        self.theme_combo.addItem(qta.icon("fa5s.moon", color="#38BDF8"), "Dark", "dark")
        idx = self.theme_combo.findData(theme_manager.mode)
        if idx != -1:
            self.theme_combo.setCurrentIndex(idx)
        self.theme_combo.setToolTip("Appearance: System, Light, or Dark")
        self.theme_combo.setCursor(Qt.PointingHandCursor)
        self.theme_combo.currentIndexChanged.connect(self._on_theme_changed)
        tb_layout.addWidget(self.theme_combo)
        
        # Notification Bell
        self.btn_notif = QPushButton()
        self.btn_notif.setIconSize(QSize(17, 17))
        self.btn_notif.setFixedSize(38, 38)
        self.btn_notif.setToolTip("Today's Notifications")
        self.btn_notif.setCursor(Qt.PointingHandCursor)
        self.btn_notif.clicked.connect(self.show_notifications)
        tb_layout.addWidget(self.btn_notif)
        
        # Admin User Pill with Dropdown
        self.btn_user = QPushButton("  Admin  ▾")
        self.btn_user.setIconSize(QSize(16, 16))
        self.btn_user.setCursor(Qt.PointingHandCursor)
        
        # Create Dropdown Menu
        self.admin_menu = QMenu(self)

        menu_action = QWidgetAction(self.admin_menu)
        btn_container = QWidget()
        btn_layout = QVBoxLayout(btn_container)
        btn_layout.setContentsMargins(4, 4, 4, 4)
        btn_layout.setSpacing(6)

        def add_menu_btn(text, icon_name, color, bg_rgba, border_rgba, hover_rgba, handler):
            btn = QPushButton(f" {text}")
            btn.setIcon(qta.icon(icon_name, color=color))
            btn.setCursor(Qt.PointingHandCursor)
            btn.setMinimumWidth(185)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {bg_rgba};
                    border: 1px solid {border_rgba};
                    border-radius: 8px;
                    padding: 8px 14px;
                    font-weight: 600;
                    font-size: 13px;
                    color: {color};
                    text-align: left;
                }}
                QPushButton:hover {{
                    background-color: {hover_rgba};
                }}
            """)
            btn.clicked.connect(lambda: (self.admin_menu.close(), handler()))
            btn_layout.addWidget(btn)

        add_menu_btn(
            "Backup Database", "fa5s.download", "#0284C7",
            "rgba(2, 132, 199, 0.08)", "rgba(2, 132, 199, 0.25)", "rgba(2, 132, 199, 0.16)",
            self.backup_database,
        )
        add_menu_btn(
            "Restore Database", "fa5s.upload", "#D97706",
            "rgba(217, 119, 6, 0.08)", "rgba(217, 119, 6, 0.25)", "rgba(217, 119, 6, 0.16)",
            self.restore_database,
        )
        add_menu_btn(
            "Clear Cache", "fa5s.broom", "#EF4444",
            "rgba(239, 68, 68, 0.08)", "rgba(239, 68, 68, 0.25)", "rgba(239, 68, 68, 0.16)",
            self.clear_cache,
        )

        menu_action.setDefaultWidget(btn_container)
        self.admin_menu.addAction(menu_action)
        
        self.btn_user.setMenu(self.admin_menu)
        tb_layout.addWidget(self.btn_user)

        layout.addWidget(self.top_bar)

    def _on_theme_changed(self):
        mode = self.theme_combo.currentData()
        if mode:
            theme_manager.set_mode(mode)

    def show_notifications(self):
        today = QDate.currentDate().toString("yyyy-MM-dd")
        soon = QDate.currentDate().addDays(14).toString("yyyy-MM-dd")
        appts = self.db.get_appointments_by_date(today)
        scheduled_count = sum(1 for a in appts if a.get('status', 'Scheduled') == 'Scheduled')
        open_complaints = sum(1 for c in self.db.get_all_complaints() if c.get('status') != 'Resolved')
        due_vaccs = len(self.db.get_due_vaccinations(soon))

        parts = []
        if appts:
            parts.append(f"{len(appts)} appointment{'s' if len(appts) != 1 else ''} today ({scheduled_count} pending)")
        else:
            parts.append("No appointments today")

        if due_vaccs:
            parts.append(f"{due_vaccs} booster{'s' if due_vaccs != 1 else ''} due")

        if open_complaints:
            parts.append(f"{open_complaints} open complaint{'s' if open_complaints != 1 else ''}")

        Toast.show_message(self, " • ".join(parts), duration=4500)

    def show_admin_info(self):
        # User requested to remove alerts
        pass

    def setup_clients_page(self):
        layout = QVBoxLayout(self.clients_page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Top Actions Row
        actions_layout = QHBoxLayout()
        
        # Add Patient Button
        btn_add = QPushButton("+ Add New Client")
        btn_add.setCursor(Qt.PointingHandCursor)
        btn_add.setStyleSheet(primary_button_qss(COLORS["success_dark"], COLORS["success"]))
        btn_add.clicked.connect(self.open_add_patient)
        actions_layout.addWidget(btn_add)
        
        # Add Treatment Button
        self.btn_add_treatment = QPushButton("+ Add Treatment")
        self.btn_add_treatment.setEnabled(False)
        self.btn_add_treatment.setCursor(Qt.PointingHandCursor)
        self.btn_add_treatment.setStyleSheet(primary_button_qss(COLORS["primary"], COLORS["primary_light"]))
        self.btn_add_treatment.clicked.connect(self.open_add_treatment)
        actions_layout.addWidget(self.btn_add_treatment)

        # View Profile Button
        self.btn_view_profile = QPushButton(" View Profile")
        self.btn_view_profile.setIcon(qta.icon("fa5s.id-badge", color="white"))
        self.btn_view_profile.setIconSize(QSize(15, 15))
        self.btn_view_profile.setEnabled(False)
        self.btn_view_profile.setCursor(Qt.PointingHandCursor)
        self.btn_view_profile.setStyleSheet(primary_button_qss(COLORS["indigo"], "#6366F1"))
        self.btn_view_profile.clicked.connect(self.open_patient_profile)
        actions_layout.addWidget(self.btn_view_profile)

        
        actions_layout.addStretch() # Push buttons to left
        layout.addLayout(actions_layout)

        # Patient List (Elevated Card Container)
        self.clients_card = QFrame()
        self.clients_card.setObjectName("ClientsCard")
        lc_layout = QVBoxLayout(self.clients_card)
        lc_layout.setContentsMargins(10, 10, 10, 10)
        
        self.patient_list = PatientListView(self.db)
        self.patient_list.patient_selected.connect(self.on_patient_selected)
        self.patient_list.patient_activated.connect(self.open_patient_profile)
        self.patient_list.table.setFocusPolicy(Qt.NoFocus)
        self.patient_list.table.setShowGrid(False)
        self.patient_list.table.setAlternatingRowColors(True)
        self.patient_list.table.verticalHeader().setVisible(False)
        self.patient_list.table.verticalHeader().setDefaultSectionSize(42)
        lc_layout.addWidget(self.patient_list)
        
        layout.addWidget(self.clients_card)
        
        # Bottom Actions Row
        bottom_layout = QHBoxLayout()
        bottom_layout.addStretch() # Push to right
        
        # Edit Client Button
        self.btn_edit_client = QPushButton(" Edit Client")
        self.btn_edit_client.setIcon(qta.icon('fa5s.edit', color='white'))
        self.btn_edit_client.setIconSize(QSize(15, 15))
        self.btn_edit_client.setEnabled(False)
        self.btn_edit_client.setCursor(Qt.PointingHandCursor)
        self.btn_edit_client.setStyleSheet(primary_button_qss("#D97706", "#F59E0B"))
        self.btn_edit_client.clicked.connect(self.edit_current_client)
        bottom_layout.addWidget(self.btn_edit_client)

        # Delete Client Button
        self.btn_delete_client = QPushButton(" Delete Client")
        self.btn_delete_client.setIcon(qta.icon('fa5s.trash-alt', color='white'))
        self.btn_delete_client.setIconSize(QSize(15, 15))
        self.btn_delete_client.setEnabled(False)
        self.btn_delete_client.setCursor(Qt.PointingHandCursor)
        self.btn_delete_client.setStyleSheet(primary_button_qss(COLORS["danger_dark"], COLORS["danger"]))
        self.btn_delete_client.clicked.connect(self.delete_current_client)
        bottom_layout.addWidget(self.btn_delete_client)
        
        layout.addLayout(bottom_layout)
        
        self.selected_patient_id = None

    def create_placeholder(self, text):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        lbl = QLabel(f"{text} Page\n(Under Construction)")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("font-size: 24px; color: #ccc; font-weight: bold;")
        layout.addWidget(lbl)
        return widget

    def switch_page(self, page_id):
        page_map = {
            "dashboard": 0,
            "clients": 1,
            "treatments": 2,
            "schedule": 3,
            "medicines": 4,
            "inventory": 5,
            "reports": 6,
            "complaints": 7,
            "gce": 8,
            "employees": 9
        }
        idx = page_map.get(page_id, 0)
        self.stack.setCurrentIndex(idx)
        
        # Determine Title
        titles = {
            "gce": "GCE",
            "dashboard": "Dashboard",
            "clients": "Clients",
            "treatments": "Treatments",
            "schedule": "Schedule",
            "medicines": "Medicines",
            "inventory": "Inventory",
            "reports": "Reports",
            "complaints": "Complaints",
            "employees": "Employees"
        }
        self.lbl_page_title.setText(titles.get(page_id, page_id.capitalize()))
        
        # Auto-refresh active page data
        if page_id == "dashboard":
            self.dashboard_page.refresh()
        elif page_id == "clients":
            self.patient_list.load_patients()
            self.selected_patient_id = None
            self.btn_add_treatment.setEnabled(False)
            self.btn_edit_client.setEnabled(False)
            self.btn_delete_client.setEnabled(False)
        elif page_id == "treatments":
            self.treatments_page.load_treatments()
        elif page_id == "reports":
            self.reports_page.load_reports()
        elif page_id == "schedule":
            self.schedule_page.load_appointments()
        elif page_id == "complaints":
            self.complaints_page.load_complaints()
        elif page_id == "gce":
            self.gce_page.load_gce()
        elif page_id == "employees":
            self.employees_page.load_employees()

    def open_add_employee(self):
        form = EmployeeForm(self, self.db)
        if form.exec():
            self.employees_page.load_employees()
            Toast.show_message(self, "Employee added.")

    def edit_employee(self):
        emp_id = self.employees_page.selected_employee_id()
        if emp_id is None:
            return
        emp = self.db.get_employee(emp_id)
        if emp:
            form = EmployeeForm(self, self.db, employee_data=emp)
            if form.exec():
                self.employees_page.load_employees()
                Toast.show_message(self, "Employee updated.")

    def delete_employee(self):
        emp_id = self.employees_page.selected_employee_id()
        if emp_id is None:
            return
        dialog = ConfirmationDialog(self, "Confirm Delete", "Permanently delete this employee record?")
        if dialog.exec():
            if self.db.delete_employee(emp_id):
                self.employees_page.load_employees()
                Toast.show_message(self, "Employee deleted.")

    def open_add_patient(self):
        form = PatientForm(self, self.db)
        if form.exec():
            self.patient_list.load_patients()
            self.dashboard_page.refresh()
            Toast.show_message(self, "New client added successfully.")
            
    def edit_current_client(self):
        if not self.selected_patient_id:
            return
        
        patient = self.db.get_patient(self.selected_patient_id)
        if patient:
            form = PatientForm(self, self.db, patient_data=dict(patient))
            if form.exec():
                self.patient_list.load_patients()
                self.dashboard_page.refresh()
                self.selected_patient_id = None
                self.btn_add_treatment.setEnabled(False)
                self.btn_delete_client.setEnabled(False)
                self.btn_edit_client.setEnabled(False)
                Toast.show_message(self, "Client profile updated.")

    def open_add_treatment(self):
        if not self.selected_patient_id:
            return
        
        form = TreatmentForm(self, self.db, self.selected_patient_id)
        if form.exec():
            self.dashboard_page.refresh()
            Toast.show_message(self, "Treatment record saved.")

    def on_patient_selected(self, patient_id):
        self.selected_patient_id = patient_id
        self.btn_add_treatment.setEnabled(True)
        self.btn_view_profile.setEnabled(True)
        self.btn_edit_client.setEnabled(True)
        self.btn_delete_client.setEnabled(True)

    def open_patient_profile(self, patient_id=None):
        if isinstance(patient_id, bool) or patient_id is None:
            pid = self.selected_patient_id
        else:
            pid = patient_id
        if not pid:
            return
        dlg = PatientProfileDialog(self, self.db, pid)
        dlg.data_changed.connect(self.dashboard_page.refresh)
        dlg.exec()

    def delete_current_client(self):
        if not self.selected_patient_id:
            return
            
        dialog = ConfirmationDialog(self, "Confirm Delete", 
                                  "Are you sure you want to delete this client?\nThis will permanently delete profile, treatments, GCE exams, and appointments.")
        
        if dialog.exec():
            if self.db.delete_patient(self.selected_patient_id):
                self.patient_list.load_patients()
                self.dashboard_page.refresh()
                self.selected_patient_id = None
                self.btn_add_treatment.setEnabled(False)
                self.btn_edit_client.setEnabled(False)
                self.btn_delete_client.setEnabled(False)
                Toast.show_message(self, "Client deleted.")
            else:
                QMessageBox.critical(self, "Error", "Failed to delete patient.")

    def open_add_complaint(self):
        form = ComplaintForm(self, self.db)
        if form.exec():
            self.complaints_page.load_complaints()
            Toast.show_message(self, "Complaint registered.")

    def resolve_complaint(self):
        selection = self.complaints_page.table.selectionModel().selectedRows()
        if not selection: return
        complaint_id = int(self.complaints_page.table.item(selection[0].row(), 0).text())
        if self.db.update_complaint_status(complaint_id, "Resolved"):
            self.complaints_page.load_complaints()
            Toast.show_message(self, "Complaint marked as resolved.")

    def delete_complaint(self):
        selection = self.complaints_page.table.selectionModel().selectedRows()
        if not selection: return
        
        dialog = ConfirmationDialog(self, "Confirm Delete", "Permanently delete this complaint record?")
        if dialog.exec():
            complaint_id = int(self.complaints_page.table.item(selection[0].row(), 0).text())
            if self.db.delete_complaint(complaint_id):
                self.complaints_page.load_complaints()
                Toast.show_message(self, "Complaint deleted.")

    def open_add_gce(self):
        form = GceForm(self, self.db)
        if form.exec():
            self.gce_page.load_gce()
            Toast.show_message(self, "GCE examination saved.")

    def delete_gce_record(self):
        selection = self.gce_page.table.selectionModel().selectedRows()
        if not selection: return
        
        dialog = ConfirmationDialog(self, "Confirm Delete", "Permanently delete this GCE record?")
        if dialog.exec():
            gce_id = int(self.gce_page.table.item(selection[0].row(), 0).text())
            if self.db.delete_gce(gce_id):
                self.gce_page.load_gce()
                Toast.show_message(self, "GCE record deleted.")

    def refresh_all_views(self):
        self.dashboard_page.refresh()
        self.patient_list.load_patients()
        self.treatments_page.load_treatments()
        self.schedule_page.load_appointments()
        self.complaints_page.load_complaints()
        self.gce_page.load_gce()
        self.employees_page.load_employees()
        self.reports_page.load_reports()
        self.selected_patient_id = None
        self.btn_add_treatment.setEnabled(False)
        self.btn_view_profile.setEnabled(False)
        self.btn_edit_client.setEnabled(False)
        self.btn_delete_client.setEnabled(False)

    def backup_database(self):
        default_name = f"vet_clinic_backup_{QDate.currentDate().toString('yyyy-MM-dd')}.db"
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Backup Clinic Database", default_name, "SQLite Database (*.db)"
        )
        if not file_path:
            return
        if self.db.backup_database(file_path):
            Toast.show_message(self, "Database backup saved successfully.")
        else:
            QMessageBox.critical(self, "Backup Failed", "Could not save the database backup.")

    def restore_database(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Restore Clinic Database", "", "SQLite Database (*.db *.sqlite3)"
        )
        if not file_path:
            return

        dialog = ConfirmationDialog(
            self,
            "Confirm Restore",
            "Restoring will replace all current clinic records with the selected backup.\n\nProceed?",
        )
        if dialog.exec():
            ok, message = self.db.restore_database(file_path)
            if ok:
                self.refresh_all_views()
                Toast.show_message(self, message)
            else:
                QMessageBox.critical(self, "Restore Failed", message)

    def clear_cache(self):
        """Clears temporary files (e.g. __pycache__)."""
        dialog = ConfirmationDialog(self, "Clear App Cache", 
                                  "This will clear temporary files and session data.\n"
                                  "No patient or clinical records will be affected.\n\n"
                                  "Proceed?")
        
        if dialog.exec():
            import shutil
            import os
            
            cleared_count = 0
            # 1. Clear __pycache__ and .pyc files
            for root, dirs, files in os.walk("."):
                # Skip virtualenv and git internals
                dirs[:] = [d for d in dirs if d not in (".venv", "venv", ".git")]
                for d in list(dirs):
                    if d == "__pycache__":
                        shutil.rmtree(os.path.join(root, d))
                        dirs.remove(d)
                        cleared_count += 1
                for f in files:
                    if f.endswith(".pyc"):
                        try:
                            os.remove(os.path.join(root, f))
                            cleared_count += 1
                        except OSError:
                            pass
            
            Toast.show_message(self, f"Application cache ({cleared_count} items) cleared.")

    def apply_global_styles(self, _resolved=None):
        self.right_panel.setStyleSheet(f"""
            #MainContentPanel {{
                background-color: {COLORS['bg_canvas']};
                background-image: url(assets/watermark_bg.png);
                background-position: center;
                background-repeat: no-repeat;
            }}
        """)
        self.top_bar.setStyleSheet(
            f"#TopBar {{ background-color: {COLORS['surface']}; border-bottom: 1px solid {COLORS['border']}; }}"
        )
        self.lbl_page_title.setStyleSheet(
            f"font-size: 19px; font-weight: 700; color: {COLORS['text_primary']}; background: transparent;"
        )
        self.theme_combo.setStyleSheet(f"""
            QComboBox {{
                background-color: {COLORS['surface_subtle']};
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
                padding: 6px 12px;
                color: {COLORS['text_primary']};
                font-size: 12px;
                font-weight: 600;
            }}
            QComboBox:hover {{ border-color: {COLORS['border_strong']}; }}
            QComboBox::drop-down {{ border: none; width: 18px; }}
            QComboBox QAbstractItemView {{
                background-color: {COLORS['surface']};
                color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border']};
                selection-background-color: {COLORS['primary']};
                selection-color: white;
            }}
        """)
        self.btn_notif.setIcon(qta.icon("fa5s.bell", color=COLORS["text_secondary"]))
        self.btn_notif.setStyleSheet(f"""
            QPushButton {{ background-color: {COLORS['surface_subtle']}; border: 1px solid {COLORS['border']}; border-radius: 10px; }}
            QPushButton:hover {{ background-color: {COLORS['primary_soft']}; border-color: {COLORS['primary_light']}; }}
        """)
        self.btn_user.setIcon(qta.icon("fa5s.user-shield", color=COLORS["primary_light"]))
        self.btn_user.setStyleSheet(f"""
            QPushButton {{
                border: 1px solid {COLORS['border']}; font-weight: 600; color: {COLORS['text_primary']}; padding: 7px 14px;
                border-radius: 10px; background-color: {COLORS['surface_subtle']}; font-size: 13px;
            }}
            QPushButton:hover {{ background-color: {COLORS['surface_hover']}; border-color: {COLORS['border_strong']}; }}
            QPushButton::menu-indicator {{ image: none; }}
        """)
        self.admin_menu.setStyleSheet(f"""
            QMenu {{
                background-color: {COLORS['surface']};
                border: 1px solid {COLORS['border']};
                border-radius: 12px;
                padding: 6px;
            }}
        """)
        self.clients_card.setStyleSheet(card_container_qss("ClientsCard"))
        self.patient_list.table.setStyleSheet(modern_table_qss())

        for view in (
            self.dashboard_page,
            self.patient_list,
            self.treatments_page,
            self.schedule_page,
            self.complaints_page,
            self.gce_page,
            self.employees_page,
            self.reports_page,
        ):
            if hasattr(view, "apply_theme"):
                view.apply_theme()
