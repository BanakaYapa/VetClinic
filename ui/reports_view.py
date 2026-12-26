import csv
import qtawesome as qta
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QDateEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QFileDialog,
    QCheckBox, QFrame, QMessageBox
)
from PySide6.QtCore import Qt, QDate, QSize
from ui.dashboard import StatCard
from ui.toast import Toast
from ui.theme import COLORS, card_container_qss, modern_table_qss, primary_button_qss, icon_button_qss


class ReportsView(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header & Filter Bar
        header = QHBoxLayout()
        self.title_lbl = QLabel("Clinic Reports & Analytics")
        header.addWidget(self.title_lbl)
        header.addStretch()

        self.all_time_cb = QCheckBox("All Time")
        self.all_time_cb.setChecked(True)
        self.all_time_cb.setCursor(Qt.PointingHandCursor)
        self.all_time_cb.toggled.connect(self._on_all_time_toggled)
        header.addWidget(self.all_time_cb)

        self.lbl_from = QLabel("From:")
        header.addWidget(self.lbl_from)

        today = QDate.currentDate()
        self.start_date = QDateEdit(QDate(today.year(), today.month(), 1))
        self.start_date.setCalendarPopup(True)
        self.start_date.setDisplayFormat("yyyy-MM-dd")
        self.start_date.setEnabled(False)
        self.start_date.dateChanged.connect(self.load_reports)
        header.addWidget(self.start_date)

        self.lbl_to = QLabel("To:")
        header.addWidget(self.lbl_to)

        self.end_date = QDateEdit(today)
        self.end_date.setCalendarPopup(True)
        self.end_date.setDisplayFormat("yyyy-MM-dd")
        self.end_date.setEnabled(False)
        self.end_date.dateChanged.connect(self.load_reports)
        header.addWidget(self.end_date)

        self.btn_refresh = QPushButton()
        self.btn_refresh.setIcon(qta.icon('fa5s.sync-alt', color=COLORS['text_muted']))
        self.btn_refresh.setIconSize(QSize(15, 15))
        self.btn_refresh.setToolTip("Refresh Reports")
        self.btn_refresh.setCursor(Qt.PointingHandCursor)
        self.btn_refresh.setStyleSheet(icon_button_qss())
        self.btn_refresh.clicked.connect(self.load_reports)
        header.addWidget(self.btn_refresh)

        self.btn_export = QPushButton(" Export CSV")
        self.btn_export.setIcon(qta.icon('fa5s.file-csv', color='white'))
        self.btn_export.setIconSize(QSize(15, 15))
        self.btn_export.setCursor(Qt.PointingHandCursor)
        self.btn_export.setStyleSheet(primary_button_qss(COLORS['primary'], COLORS['primary_light']))
        self.btn_export.clicked.connect(self.export_csv)
        header.addWidget(self.btn_export)

        layout.addLayout(header)

        # Summary KPI Cards
        cards_row = QHBoxLayout()
        cards_row.setSpacing(15)
        self.card_revenue = StatCard("Total Revenue", "Rs. 0.00", "From treatments", COLORS['success'], "fa5s.coins")
        self.card_treatments = StatCard("Treatments", 0, "Recorded cases", COLORS['primary'], "fa5s.stethoscope")
        self.card_avg = StatCard("Avg. Cost", "Rs. 0.00", "Per treatment", COLORS['indigo'], "fa5s.calculator")
        self.card_appts = StatCard("Appointments", 0, "0 done • 0 pending", "#0D9488", "fa5s.calendar-check")

        for card in (self.card_revenue, self.card_treatments, self.card_avg, self.card_appts):
            cards_row.addWidget(card)
        layout.addLayout(cards_row)

        # Tables Row
        tables_row = QHBoxLayout()
        tables_row.setSpacing(20)

        # Left Panel: Revenue by Period
        self.rev_panel = QFrame()
        self.rev_panel.setObjectName("RevPanel")
        rev_layout = QVBoxLayout(self.rev_panel)
        rev_layout.setContentsMargins(16, 16, 16, 16)

        rev_header = QHBoxLayout()
        self.rev_lbl = QLabel("Revenue Breakdown")
        rev_header.addWidget(self.rev_lbl)
        rev_header.addStretch()

        self.period_combo = QComboBox()
        self.period_combo.addItems(["Monthly", "Daily"])
        self.period_combo.setCursor(Qt.PointingHandCursor)
        self.period_combo.currentTextChanged.connect(self.load_reports)
        rev_header.addWidget(self.period_combo)
        rev_layout.addLayout(rev_header)

        self.revenue_table = self._create_table(["Period", "Treatments", "Revenue (Rs.)"])
        rev_layout.addWidget(self.revenue_table)
        tables_row.addWidget(self.rev_panel, 1)

        # Right Panel: Top Diagnoses
        self.diag_panel = QFrame()
        self.diag_panel.setObjectName("DiagPanel")
        diag_layout = QVBoxLayout(self.diag_panel)
        diag_layout.setContentsMargins(16, 16, 16, 16)

        self.diag_lbl = QLabel("Top Diagnoses")
        diag_layout.addWidget(self.diag_lbl)

        self.diagnosis_table = self._create_table(["Diagnosis", "Cases", "Revenue (Rs.)"])
        diag_layout.addWidget(self.diagnosis_table)
        tables_row.addWidget(self.diag_panel, 1)

        layout.addLayout(tables_row, 1)

        self.apply_theme()
        self.load_reports()

    def apply_theme(self):
        self.title_lbl.setStyleSheet(f"font-size: 20px; font-weight: 700; color: {COLORS['text_primary']};")
        self.all_time_cb.setStyleSheet(f"font-size: 13px; color: {COLORS['text_secondary']}; font-weight: 500;")
        self.lbl_from.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 13px;")
        self.lbl_to.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 13px;")
        date_style = f"""
            QDateEdit {{
                background-color: {COLORS['surface']}; border: 1px solid {COLORS['border_strong']}; border-radius: 8px;
                padding: 6px 10px; color: {COLORS['text_primary']}; font-size: 13px;
            }}
            QDateEdit:disabled {{ background-color: {COLORS['surface_subtle']}; color: {COLORS['text_muted']}; }}
        """
        self.start_date.setStyleSheet(date_style)
        self.end_date.setStyleSheet(date_style)
        self.btn_refresh.setIcon(qta.icon('fa5s.sync-alt', color=COLORS['text_muted']))
        self.btn_refresh.setStyleSheet(icon_button_qss())
        self.btn_export.setStyleSheet(primary_button_qss(COLORS['primary'], COLORS['primary_light']))
        for card in (self.card_revenue, self.card_treatments, self.card_avg, self.card_appts):
            card.apply_theme()
        self.rev_panel.setStyleSheet(card_container_qss("RevPanel"))
        self.diag_panel.setStyleSheet(card_container_qss("DiagPanel"))
        self.rev_lbl.setStyleSheet(f"font-size: 16px; font-weight: 700; color: {COLORS['text_primary']}; border: none; background: transparent;")
        self.diag_lbl.setStyleSheet(f"font-size: 16px; font-weight: 700; color: {COLORS['text_primary']}; border: none; background: transparent;")
        self.period_combo.setStyleSheet(f"""
            QComboBox {{ background: {COLORS['surface_subtle']}; border: 1px solid {COLORS['border_strong']}; border-radius: 8px; padding: 5px 12px; color: {COLORS['text_primary']}; font-weight: 500; }}
        """)
        self.revenue_table.setStyleSheet(modern_table_qss())
        self.diagnosis_table.setStyleSheet(modern_table_qss())

    def _create_table(self, headers):
        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setFocusPolicy(Qt.NoFocus)
        table.setShowGrid(False)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(40)
        table.setStyleSheet(modern_table_qss())
        return table

    def _on_all_time_toggled(self, checked):
        self.start_date.setEnabled(not checked)
        self.end_date.setEnabled(not checked)
        self.load_reports()

    def _current_range(self):
        if self.all_time_cb.isChecked():
            return None, None
        return (
            self.start_date.date().toString("yyyy-MM-dd"),
            self.end_date.date().toString("yyyy-MM-dd"),
        )

    def load_reports(self):
        start, end = self._current_range()
        summary = self.db.get_revenue_summary(start, end)
        appts = self.db.get_appointment_status_counts(start, end)

        self.card_revenue.set_value(f"Rs. {summary['total_revenue']:,.2f}")
        self.card_treatments.set_value(summary['treatment_count'])
        self.card_avg.set_value(f"Rs. {summary['avg_cost']:,.2f}")
        self.card_appts.set_value(appts['Total'])

        # Update appointment subtitle if present
        sub_labels = self.card_appts.findChildren(QLabel)
        if len(sub_labels) >= 3:
            sub_labels[2].setText(
                f"{appts['Completed']} done • {appts['Scheduled']} pending • {appts['Cancelled']} cancelled"
            )

        period_mode = self.period_combo.currentText().lower()
        rev_rows = self.db.get_revenue_by_period(period_mode, start, end)
        self.revenue_table.setRowCount(0)
        for idx, r in enumerate(rev_rows):
            self.revenue_table.insertRow(idx)
            self.revenue_table.setItem(idx, 0, QTableWidgetItem(r['period']))
            self.revenue_table.setItem(idx, 1, QTableWidgetItem(str(r['count'])))
            self.revenue_table.setItem(idx, 2, QTableWidgetItem(f"Rs. {r['revenue']:,.2f}"))

        diag_rows = self.db.get_top_diagnoses(start, end)
        self.diagnosis_table.setRowCount(0)
        for idx, d in enumerate(diag_rows):
            self.diagnosis_table.insertRow(idx)
            self.diagnosis_table.setItem(idx, 0, QTableWidgetItem(d['diagnosis']))
            self.diagnosis_table.setItem(idx, 1, QTableWidgetItem(str(d['count'])))
            self.diagnosis_table.setItem(idx, 2, QTableWidgetItem(f"Rs. {d['revenue']:,.2f}"))

    def export_csv(self):
        start, end = self._current_range()
        rows = self.db.get_treatments_for_export(start, end)
        if not rows:
            Toast.show_message(self, "No treatment records in this range to export.")
            return

        default_name = f"vet_clinic_report_{QDate.currentDate().toString('yyyy-MM-dd')}.csv"
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Treatment Report", default_name, "CSV Files (*.csv)"
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Date", "Patient", "Species", "Owner", "Age", "Weight (kg)", "Diagnosis", "Details", "Cost (Rs.)"])
                for r in rows:
                    writer.writerow([
                        r.get("id"),
                        r.get("date"),
                        r.get("patient_name") or "",
                        r.get("species") or "",
                        r.get("owner_name") or "",
                        r.get("age") or "",
                        r.get("weight") if r.get("weight") is not None else "",
                        r.get("diagnosis") or "",
                        r.get("treatment_details") or "",
                        f"{float(r.get('cost') or 0.0):.2f}",
                    ])
            Toast.show_message(self, f"Exported {len(rows)} records to CSV.")
        except OSError as e:
            QMessageBox.critical(self, "Export Failed", f"Could not write CSV file:\n{e}")
