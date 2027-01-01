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
from ui.theme import (
    COLORS, _ensure_arrow_icons, card_container_qss, icon_button_qss,
    modern_table_qss, primary_button_qss
)


class ReportsView(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Row 1: Title & Primary Actions
        header = QHBoxLayout()
        self.title_lbl = QLabel("Clinic Reports & Analytics")
        header.addWidget(self.title_lbl)
        header.addStretch()

        self.btn_refresh = QPushButton(" Refresh")
        self.btn_refresh.setIconSize(QSize(14, 14))
        self.btn_refresh.setToolTip("Refresh Reports")
        self.btn_refresh.setCursor(Qt.PointingHandCursor)
        self.btn_refresh.clicked.connect(self.load_reports)
        header.addWidget(self.btn_refresh)

        self.btn_export = QPushButton(" Export CSV")
        self.btn_export.setIcon(qta.icon('fa5s.file-csv', color='white'))
        self.btn_export.setIconSize(QSize(15, 15))
        self.btn_export.setCursor(Qt.PointingHandCursor)
        self.btn_export.clicked.connect(self.export_csv)
        header.addWidget(self.btn_export)
        layout.addLayout(header)

        # Row 2: Clean Filter Bar Card
        self.filter_bar = QFrame()
        self.filter_bar.setObjectName("ReportsFilterBar")
        fb_layout = QHBoxLayout(self.filter_bar)
        fb_layout.setContentsMargins(16, 10, 16, 10)
        fb_layout.setSpacing(14)

        self.all_time_cb = QCheckBox("All Time")
        self.all_time_cb.setChecked(True)
        self.all_time_cb.setCursor(Qt.PointingHandCursor)
        self.all_time_cb.toggled.connect(self._on_all_time_toggled)
        fb_layout.addWidget(self.all_time_cb)

        self.lbl_from = QLabel("From:")
        fb_layout.addWidget(self.lbl_from)

        today = QDate.currentDate()
        self.start_date = QDateEdit(QDate(today.year(), today.month(), 1))
        self.start_date.setCalendarPopup(True)
        self.start_date.setDisplayFormat("yyyy-MM-dd")
        self.start_date.setMinimumWidth(130)
        self.start_date.setEnabled(False)
        self.start_date.dateChanged.connect(self.load_reports)
        fb_layout.addWidget(self.start_date)

        self.lbl_to = QLabel("To:")
        fb_layout.addWidget(self.lbl_to)

        self.end_date = QDateEdit(today)
        self.end_date.setCalendarPopup(True)
        self.end_date.setDisplayFormat("yyyy-MM-dd")
        self.end_date.setMinimumWidth(130)
        self.end_date.setEnabled(False)
        self.end_date.dateChanged.connect(self.load_reports)
        fb_layout.addWidget(self.end_date)

        fb_layout.addStretch()
        self.range_hint_lbl = QLabel("Showing all recorded clinic data")
        fb_layout.addWidget(self.range_hint_lbl)
        layout.addWidget(self.filter_bar)

        # Summary KPI Cards
        cards_row = QHBoxLayout()
        cards_row.setSpacing(14)
        self.card_revenue = StatCard("Total Revenue", "Rs. 0.00", "From treatments", COLORS['success'], "fa5s.coins")
        self.card_treatments = StatCard("Treatments", 0, "Recorded cases", COLORS['primary'], "fa5s.stethoscope")
        self.card_avg = StatCard("Avg. Cost", "Rs. 0.00", "Per treatment", COLORS['indigo'], "fa5s.calculator")
        self.card_appts = StatCard("Appointments", 0, "0 done • 0 pending", "#0D9488", "fa5s.calendar-check")

        for card in (self.card_revenue, self.card_treatments, self.card_avg, self.card_appts):
            card.setMinimumWidth(160)
            cards_row.addWidget(card, 1)
        layout.addLayout(cards_row)

        # Tables Row
        tables_row = QHBoxLayout()
        tables_row.setSpacing(16)

        # Left Panel: Revenue by Period
        self.rev_panel = QFrame()
        self.rev_panel.setObjectName("RevPanel")
        rev_layout = QVBoxLayout(self.rev_panel)
        rev_layout.setContentsMargins(16, 14, 16, 14)
        rev_layout.setSpacing(10)

        rev_header = QHBoxLayout()
        rev_header.setContentsMargins(0, 0, 0, 0)
        self.rev_lbl = QLabel("Revenue Breakdown")
        rev_header.addWidget(self.rev_lbl)
        rev_header.addStretch()

        self.period_combo = QComboBox()
        self.period_combo.addItems(["Monthly", "Daily"])
        self.period_combo.setMinimumWidth(110)
        self.period_combo.setFixedHeight(32)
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
        diag_layout.setContentsMargins(16, 14, 16, 14)
        diag_layout.setSpacing(10)

        diag_header = QHBoxLayout()
        diag_header.setContentsMargins(0, 0, 0, 0)
        self.diag_lbl = QLabel("Top Diagnoses")
        diag_header.addWidget(self.diag_lbl)
        diag_header.addStretch()
        self.diag_count_lbl = QLabel("Top 15")
        self.diag_count_lbl.setFixedHeight(32)
        self.diag_count_lbl.setAlignment(Qt.AlignVCenter | Qt.AlignRight)
        diag_header.addWidget(self.diag_count_lbl)
        diag_layout.addLayout(diag_header)

        self.diagnosis_table = self._create_table(["Diagnosis", "Cases", "Revenue (Rs.)"])
        diag_layout.addWidget(self.diagnosis_table)
        tables_row.addWidget(self.diag_panel, 1)

        layout.addLayout(tables_row, 1)

        self.apply_theme()
        self.load_reports()

    def apply_theme(self):
        _, down_icon = _ensure_arrow_icons(COLORS['primary_light'])
        self.title_lbl.setStyleSheet(f"font-size: 20px; font-weight: 700; color: {COLORS['text_primary']};")
        self.filter_bar.setStyleSheet(card_container_qss("ReportsFilterBar"))
        self.all_time_cb.setStyleSheet(f"font-size: 13px; color: {COLORS['text_primary']}; font-weight: 600; background: transparent;")
        self.lbl_from.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 13px; font-weight: 500; background: transparent;")
        self.lbl_to.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 13px; font-weight: 500; background: transparent;")
        self.range_hint_lbl.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 12px; background: transparent;")

        date_style = f"""
            QDateEdit {{
                background-color: {COLORS['surface_subtle']}; border: 1px solid {COLORS['border_strong']}; border-radius: 8px;
                padding: 5px 10px; color: {COLORS['text_primary']}; font-size: 13px;
            }}
            QDateEdit:disabled {{ background-color: {COLORS['surface_subtle']}; color: {COLORS['text_muted']}; opacity: 0.6; }}
            QDateEdit::drop-down {{ border: none; width: 24px; }}
            QDateEdit::down-arrow {{ image: url("{down_icon}"); width: 11px; height: 11px; }}
        """
        self.start_date.setStyleSheet(date_style)
        self.end_date.setStyleSheet(date_style)
        self.btn_refresh.setIcon(qta.icon('fa5s.sync-alt', color=COLORS['text_secondary']))
        self.btn_refresh.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['surface']}; border: 1px solid {COLORS['border_strong']};
                border-radius: 10px; padding: 8px 14px; color: {COLORS['text_primary']}; font-weight: 600; font-size: 13px;
            }}
            QPushButton:hover {{ background-color: {COLORS['surface_hover']}; }}
        """)
        self.btn_export.setStyleSheet(primary_button_qss(COLORS['primary'], COLORS['primary_light']))
        for card in (self.card_revenue, self.card_treatments, self.card_avg, self.card_appts):
            card.apply_theme()
            card.lbl_value.setStyleSheet(
                f"font-size: 24px; font-weight: 800; color: {card._accent_color or COLORS['text_primary']};"
            )
        self.rev_panel.setStyleSheet(card_container_qss("RevPanel"))
        self.diag_panel.setStyleSheet(card_container_qss("DiagPanel"))
        self.rev_lbl.setStyleSheet(f"font-size: 16px; font-weight: 700; color: {COLORS['text_primary']}; border: none; background: transparent;")
        self.diag_lbl.setStyleSheet(f"font-size: 16px; font-weight: 700; color: {COLORS['text_primary']}; border: none; background: transparent;")
        self.diag_count_lbl.setStyleSheet(f"font-size: 12px; font-weight: 600; color: {COLORS['text_muted']}; border: none; background: transparent;")
        self.period_combo.setStyleSheet(f"""
            QComboBox {{
                background: {COLORS['surface_subtle']}; border: 1px solid {COLORS['border_strong']};
                border-radius: 8px; padding: 4px 12px; color: {COLORS['text_primary']}; font-weight: 600; font-size: 12px;
            }}
            QComboBox::drop-down {{ border: none; width: 22px; }}
            QComboBox::down-arrow {{ image: url("{down_icon}"); width: 10px; height: 10px; }}
            QComboBox QAbstractItemView {{
                background-color: {COLORS['surface']}; color: {COLORS['text_primary']};
                border: 1px solid {COLORS['border_strong']}; selection-background-color: {COLORS['primary']}; selection-color: white;
            }}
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
        if start and end:
            self.range_hint_lbl.setText(f"Filtered: {start} → {end}")
        else:
            self.range_hint_lbl.setText("Showing all recorded clinic data")

        summary = self.db.get_revenue_summary(start, end)
        appts = self.db.get_appointment_status_counts(start, end)

        self.card_revenue.set_value(f"Rs. {summary['total_revenue']:,.2f}")
        self.card_treatments.set_value(summary['treatment_count'])
        self.card_avg.set_value(f"Rs. {summary['avg_cost']:,.2f}")
        self.card_appts.set_value(appts['Total'])
        if self.card_appts.lbl_sub:
            self.card_appts.lbl_sub.setText(
                f"{appts['Completed']} done • {appts['Scheduled']} pending • {appts['Cancelled']} cancelled"
            )

        period_mode = self.period_combo.currentText().lower()
        rev_rows = self.db.get_revenue_by_period(period_mode, start, end)
        self.revenue_table.setRowCount(0)
        for idx, r in enumerate(rev_rows):
            self.revenue_table.insertRow(idx)
            self.revenue_table.setItem(idx, 0, QTableWidgetItem(r['period']))
            cnt_item = QTableWidgetItem(str(r['count']))
            cnt_item.setTextAlignment(Qt.AlignCenter)
            self.revenue_table.setItem(idx, 1, cnt_item)
            rev_item = QTableWidgetItem(f"Rs. {r['revenue']:,.2f}")
            rev_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.revenue_table.setItem(idx, 2, rev_item)

        diag_rows = self.db.get_top_diagnoses(start, end)
        self.diagnosis_table.setRowCount(0)
        for idx, d in enumerate(diag_rows):
            self.diagnosis_table.insertRow(idx)
            self.diagnosis_table.setItem(idx, 0, QTableWidgetItem(d['diagnosis']))
            cases_item = QTableWidgetItem(str(d['count']))
            cases_item.setTextAlignment(Qt.AlignCenter)
            self.diagnosis_table.setItem(idx, 1, cases_item)
            d_rev_item = QTableWidgetItem(f"Rs. {d['revenue']:,.2f}")
            d_rev_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.diagnosis_table.setItem(idx, 2, d_rev_item)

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
