import qtawesome as qta
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QTableWidget, QTableWidgetItem, QHeaderView, QFrame)
from PySide6.QtCore import Qt, QSize
from ui.theme import (COLORS, card_container_qss, modern_table_qss,
                      search_input_qss, primary_button_qss)


class EmployeeListView(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header row
        header = QHBoxLayout()
        self.lbl = QLabel("Employee Directory")
        header.addWidget(self.lbl)
        header.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by Name or Role...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setFixedWidth(280)
        self.search_input.textChanged.connect(self.load_employees)
        header.addWidget(self.search_input)

        self.btn_add = QPushButton("+ Add Employee")
        self.btn_add.setCursor(Qt.PointingHandCursor)
        header.addWidget(self.btn_add)
        layout.addLayout(header)

        # Table Card
        self.card = QFrame()
        self.card.setObjectName("EmployeesCard")
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(10, 10, 10, 10)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Role", "Phone", "Email", "Joined", "Status"])
        self.table.setColumnHidden(0, True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setFocusPolicy(Qt.NoFocus)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(42)
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
        card_layout.addWidget(self.table)
        layout.addWidget(self.card)

        # Bottom actions
        bottom = QHBoxLayout()
        bottom.addStretch()
        self.btn_edit = QPushButton(" Edit")
        self.btn_edit.setIcon(qta.icon('fa5s.edit', color='white'))
        self.btn_edit.setIconSize(QSize(15, 15))
        self.btn_edit.setEnabled(False)
        self.btn_edit.setCursor(Qt.PointingHandCursor)
        bottom.addWidget(self.btn_edit)

        self.btn_delete = QPushButton(" Delete")
        self.btn_delete.setIcon(qta.icon('fa5s.trash-alt', color='white'))
        self.btn_delete.setIconSize(QSize(15, 15))
        self.btn_delete.setEnabled(False)
        self.btn_delete.setCursor(Qt.PointingHandCursor)
        bottom.addWidget(self.btn_delete)
        layout.addLayout(bottom)

        self.apply_theme()
        self.load_employees()

    def apply_theme(self):
        self.lbl.setStyleSheet(f"font-size: 20px; font-weight: 700; color: {COLORS['text_primary']};")
        self.search_input.setStyleSheet(search_input_qss(COLORS['purple']))
        self.btn_add.setStyleSheet(primary_button_qss(COLORS['purple'], "#8B5CF6"))
        self.card.setStyleSheet(card_container_qss("EmployeesCard"))
        self.table.setStyleSheet(modern_table_qss())
        self.btn_edit.setStyleSheet(primary_button_qss("#D97706", "#F59E0B"))
        self.btn_delete.setStyleSheet(primary_button_qss(COLORS['danger_dark'], COLORS['danger']))

    def load_employees(self):
        query = self.search_input.text().strip()
        employees = self.db.get_all_employees(query if query else None)
        self.table.setRowCount(0)
        for row, e in enumerate(employees):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(e['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(e['name']))
            self.table.setItem(row, 2, QTableWidgetItem(e['role']))
            self.table.setItem(row, 3, QTableWidgetItem(e['phone'] or "-"))
            self.table.setItem(row, 4, QTableWidgetItem(e['email'] or "-"))
            self.table.setItem(row, 5, QTableWidgetItem(e['joined_date'] or "-"))
            status_item = QTableWidgetItem(e['status'] or "Active")
            status_item.setForeground(Qt.darkGreen if status_item.text() == "Active" else Qt.gray)
            self.table.setItem(row, 6, status_item)
        self.on_selection_changed()

    def selected_employee_id(self):
        rows = self.table.selectionModel().selectedRows()
        if not rows:
            return None
        return int(self.table.item(rows[0].row(), 0).text())

    def on_selection_changed(self):
        has = self.selected_employee_id() is not None
        self.btn_edit.setEnabled(has)
        self.btn_delete.setEnabled(has)
