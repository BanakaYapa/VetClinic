from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QGridLayout, QFrame, QGraphicsDropShadowEffect, QPushButton)
from PySide6.QtCore import Qt, QTimer, QDate, QTime, QSize
from PySide6.QtGui import QColor
import qtawesome as qta
from ui.theme import COLORS, card_container_qss, icon_button_qss

class StatCard(QFrame):
    def __init__(self, title, value, subtitle, color=None, icon_name=None):
        super().__init__()
        self._accent_color = color  # None means follow text_primary
        self._icon_name = icon_name
        self.setObjectName("StatCard")
        self.setMinimumWidth(200)
        
        # Soft elevation shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(15, 23, 42, 18))
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(6)
        
        top_row = QHBoxLayout()
        self.lbl_title = QLabel(title.upper())
        top_row.addWidget(self.lbl_title)
        top_row.addStretch()

        self.badge = None
        if icon_name:
            self.badge = QLabel()
            self.badge.setFixedSize(34, 34)
            self.badge.setAlignment(Qt.AlignCenter)
            top_row.addWidget(self.badge)
        layout.addLayout(top_row)

        # Value
        self.lbl_value = QLabel(str(value))
        layout.addWidget(self.lbl_value)
        
        # Subtitle
        self.lbl_sub = None
        if subtitle:
            self.lbl_sub = QLabel(subtitle)
            layout.addWidget(self.lbl_sub)

        self.apply_theme()

    def apply_theme(self):
        val_color = self._accent_color or COLORS["text_primary"]
        self.setStyleSheet(f"""
            #StatCard {{
                background-color: {COLORS['surface_translucent']};
                border-radius: 16px;
                border: 1px solid {COLORS['border']};
            }}
            QLabel {{ border: none; background: transparent; }}
        """)
        self.lbl_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {COLORS['text_muted']}; letter-spacing: 0.8px;")
        self.lbl_value.setStyleSheet(f"font-size: 30px; font-weight: 800; color: {val_color};")
        if self.lbl_sub:
            self.lbl_sub.setStyleSheet(f"font-size: 12px; color: {COLORS['text_muted']}; font-weight: 500;")
        if self.badge and self._icon_name:
            self.badge.setPixmap(qta.icon(self._icon_name, color=val_color).pixmap(QSize(16, 16)))
            self.badge.setStyleSheet(f"background-color: {COLORS['surface_subtle']}; border-radius: 10px;")

    def set_value(self, value):
        self.lbl_value.setText(str(value))

class ClockCard(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("ClockCard")
        self.setStyleSheet("""
            #ClockCard {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0F172A, stop:1 #0369A1);
                border-radius: 16px;
                color: white;
            }
            QLabel { background: transparent; color: white; border: none; }
        """)
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(24)
        shadow.setXOffset(0)
        shadow.setYOffset(6)
        shadow.setColor(QColor(2, 132, 199, 45))
        self.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setAlignment(Qt.AlignCenter)
        
        self.time_lbl = QLabel()
        self.time_lbl.setAlignment(Qt.AlignCenter)
        self.time_lbl.setStyleSheet("font-size: 42px; font-weight: 800; letter-spacing: 1px;")
        
        self.date_lbl = QLabel()
        self.date_lbl.setAlignment(Qt.AlignCenter)
        self.date_lbl.setStyleSheet("font-size: 13px; color: #BAE6FD; font-weight: 500;")
        
        layout.addWidget(self.time_lbl)
        layout.addWidget(self.date_lbl)
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)
        self.update_time()

    def update_time(self):
        now = QTime.currentTime()
        self.time_lbl.setText(now.toString("HH:mm"))
        self.date_lbl.setText(QDate.currentDate().toString("dddd, MMMM d, yyyy"))

class Dashboard(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # HEADER
        self.header_lbl = QLabel("Overview")
        layout.addWidget(self.header_lbl)
        
        # CARDS ROW
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)
        
        # Count Queries
        conn = self.db.connect()
        cursor = conn.cursor()
        
        cursor.execute("SELECT count(*) FROM treatments")
        treatment_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT count(*) FROM patients")
        patient_count = cursor.fetchone()[0]
        
        self.card_treatments = StatCard("Treatments", treatment_count, "Total records", "#0284C7", "fa5s.stethoscope")
        self.card_clients = StatCard("Clients", patient_count, "Registered patients", None, "fa5s.paw")
        self.card_clock = ClockCard()
        
        cards_layout.addWidget(self.card_clients)
        cards_layout.addWidget(self.card_treatments)
        cards_layout.addWidget(self.card_clock)
        
        layout.addLayout(cards_layout)
        
        # MAIN CONTENT AREA
        layout.addSpacing(18)
        
        # Activities Header
        act_header_layout = QHBoxLayout()
        
        self.sched_lbl = QLabel("Today's Activities & Due Boosters")
        act_header_layout.addWidget(self.sched_lbl)
        
        act_header_layout.addStretch()
        
        self.refresh_btn = QPushButton()
        self.refresh_btn.setIconSize(QSize(15, 15))
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.setToolTip("Refresh Activities")
        self.refresh_btn.clicked.connect(self.load_appointments)
        act_header_layout.addWidget(self.refresh_btn)
        
        layout.addLayout(act_header_layout)
        
        # Schedule Box
        self.schedule_box = QFrame()
        self.schedule_box.setObjectName("ScheduleBox")
        self.schedule_box.setMinimumHeight(300)
        
        self.sched_layout = QVBoxLayout(self.schedule_box)
        self.sched_layout.setContentsMargins(16, 16, 16, 16)
        self.sched_layout.setSpacing(10)
        layout.addWidget(self.schedule_box)
        
        layout.addStretch()
        
        # Initial Load
        self.apply_theme()

    def apply_theme(self):
        self.header_lbl.setStyleSheet(f"font-size: 22px; font-weight: 700; color: {COLORS['text_primary']};")
        self.sched_lbl.setStyleSheet(f"font-size: 17px; font-weight: 700; color: {COLORS['text_secondary']};")
        self.refresh_btn.setIcon(qta.icon('fa5s.sync-alt', color=COLORS['text_muted']))
        self.refresh_btn.setStyleSheet(icon_button_qss())
        self.schedule_box.setStyleSheet(card_container_qss("ScheduleBox"))
        self.card_treatments.apply_theme()
        self.card_clients.apply_theme()
        self.load_appointments()

    def load_appointments(self):
        # Clear existing items
        while self.sched_layout.count():
            item = self.sched_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        
        today = QDate.currentDate().toString("yyyy-MM-dd")
        soon = QDate.currentDate().addDays(14).toString("yyyy-MM-dd")
        appointments = self.db.get_appointments_by_date(today)
        due_vaccs = self.db.get_due_vaccinations(soon)
        
        if not appointments and not due_vaccs:
            msg = QLabel("No appointments scheduled for today and no boosters due.")
            msg.setAlignment(Qt.AlignCenter)
            msg.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 14px; border: none; background: transparent;")
            self.sched_layout.addWidget(msg)
            self.sched_layout.addStretch()
        else:
            for appt in appointments:
                # Create a modern row widget
                row = QFrame()
                row.setStyleSheet(f"""
                    QFrame {{ background-color: {COLORS['surface_subtle']}; border: 1px solid {COLORS['border']}; border-radius: 10px; }}
                    QLabel {{ border: none; background: transparent; }}
                """)
                row_layout = QHBoxLayout(row)
                row_layout.setContentsMargins(16, 11, 16, 11)
                
                # Time
                time_lbl = QLabel(appt['time'])
                time_lbl.setStyleSheet(f"font-weight: 700; color: {COLORS['primary_light']}; min-width: 56px; font-size: 13px;")
                
                # Info
                info_text = f"{appt['title']}"
                if appt.get('patient_name'):
                    info_text += f"  •  {appt['patient_name']}"
                    
                info_lbl = QLabel(info_text)
                info_lbl.setStyleSheet(f"font-size: 14px; color: {COLORS['text_primary']}; font-weight: 500;")
                
                # Status
                status = appt.get('status', 'Scheduled')
                status_colors = {
                    'Completed': '#10B981',
                    'Cancelled': '#EF4444',
                    'Scheduled': '#F59E0B',
                }
                status_color = status_colors.get(status, '#F59E0B')
                status_lbl = QLabel(status)
                status_lbl.setStyleSheet(f"font-size: 11px; font-weight: 700; color: white; background-color: {status_color}; padding: 4px 10px; border-radius: 10px;")
                
                row_layout.addWidget(time_lbl)
                row_layout.addWidget(info_lbl, 1) # Stretch
                row_layout.addWidget(status_lbl)
                
                self.sched_layout.addWidget(row)

            for v in due_vaccs:
                row = QFrame()
                row.setStyleSheet(f"""
                    QFrame {{ background-color: {COLORS['surface_subtle']}; border: 1px solid {COLORS['border']}; border-radius: 10px; }}
                    QLabel {{ border: none; background: transparent; }}
                """)
                row_layout = QHBoxLayout(row)
                row_layout.setContentsMargins(16, 11, 16, 11)

                due_date = v["next_due_date"]
                is_overdue = due_date < today
                tag_lbl = QLabel("OVERDUE" if is_overdue else "DUE SOON")
                tag_color = "#EF4444" if is_overdue else "#F59E0B"
                tag_lbl.setStyleSheet(f"font-size: 11px; font-weight: 700; color: white; background-color: {tag_color}; padding: 4px 10px; border-radius: 10px;")

                due_lbl = QLabel(due_date)
                due_lbl.setStyleSheet(f"font-weight: 700; color: {tag_color}; min-width: 82px; font-size: 13px;")

                info_lbl = QLabel(f"{v['vaccine_name']} ({v.get('record_type', 'Vaccination')})  •  {v['patient_name']} — {v['owner_name']}")
                info_lbl.setStyleSheet(f"font-size: 14px; color: {COLORS['text_primary']}; font-weight: 500;")

                row_layout.addWidget(due_lbl)
                row_layout.addWidget(info_lbl, 1)
                row_layout.addWidget(tag_lbl)
                self.sched_layout.addWidget(row)
            
            self.sched_layout.addStretch()

    def refresh(self):
        # Refresh counts
        conn = self.db.connect()
        cursor = conn.cursor()
        
        cursor.execute("SELECT count(*) FROM treatments")
        treatment_count = cursor.fetchone()[0]
        self.card_treatments.set_value(treatment_count)

        cursor.execute("SELECT count(*) FROM patients")
        patient_count = cursor.fetchone()[0]
        self.card_clients.set_value(patient_count)
        
        # Refresh schedule
        self.load_appointments()
