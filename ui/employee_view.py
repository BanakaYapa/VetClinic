import qtawesome as qta
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QTableWidget, QTableWidgetItem, QHeaderView)
from PySide6.QtCore import Qt, QSize


def _btn_style(c1, c2):
    return f"""
        QPushButton {{
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {c1}, stop:1 {c2});
            color: white; padding: 10px 20px; border-radius: 15px; font-weight: bold;
        }}
        QPushButton:disabled {{ background: #ccc; }}
    """


class EmployeeListView(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header row
        header = QHBoxLayout()
        lbl = QLabel("Employee Directory")
        lbl.setStyleSheet("font-size: 20px; font-weight: bold; color: #333;")
        header.addWidget(lbl)
        header.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by Name or Role...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setFixedWidth(300)
        self.search_input.setStyleSheet("""
            QLineEdit { padding: 10px 15px; border: 1px solid #ddd; border-radius: 20px;
                        background-color: white; font-size: 14px; color: #333; }
            QLineEdit:focus { border: 2px solid #7B1FA2; }
        """)
        self.search_input.textChanged.connect(self.load_employees)
        header.addWidget(self.search_input)

        self.btn_add = QPushButton("+ Add Employee")
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.setStyleSheet(_btn_style("#7B1FA2", "#AB47BC"))
        header.addWidget(self.btn_add)
        layout.addLayout(header)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Role", "Phone", "Email", "Joined", "Status"])
        self.table.setColumnHidden(0, True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setFocusPolicy(Qt.NoFocus)
        self.table.verticalHeader().setVisible(False)
        self.table.setStyleSheet("""
            QTableWidget { border: none; gridline-color: #eee; background-color: transparent; color: #333; outline: none; }
            QHeaderView::section { background-color: rgba(249, 249, 249, 0.8); border: none; padding: 10px; font-weight: bold; color: #555; }
            QTableWidget::item { padding: 10px; border-bottom: 1px solid #f0f0f0; }
            QTableWidget::item:selected { background-color: rgba(243, 229, 245, 0.9); color: #7B1FA2; }
        """)
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
        layout.addWidget(self.table)

        # Bottom actions
        bottom = QHBoxLayout()
        bottom.addStretch()
        self.btn_edit = QPushButton(" Edit")
        self.btn_edit.setIcon(qta.icon('fa5s.edit', color='white'))
        self.btn_edit.setIconSize(QSize(16, 16))
        self.btn_edit.setEnabled(False)
        self.btn_edit.setCursor(Qt.PointingHandCursor)
        self.btn_edit.setStyleSheet(_btn_style("#FF9800", "#FFB74D"))
        bottom.addWidget(self.btn_edit)

        self.btn_delete = QPushButton(" Delete")
        self.btn_delete.setIcon(qta.icon('fa5s.trash-alt', color='white'))
        self.btn_delete.setIconSize(QSize(16, 16))
        self.btn_delete.setEnabled(False)
        self.btn_delete.setCursor(Qt.PointingHandCursor)
        self.btn_delete.setStyleSheet(_btn_style("#ef5350", "#e53935"))
        bottom.addWidget(self.btn_delete)
        layout.addLayout(bottom)

        self.load_employees()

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
