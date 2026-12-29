"""Branded Vet Vibe PDF preview and export for treatment receipts and medical summaries."""

import base64
import html
import os
import qtawesome as qta
from PySide6.QtCore import QDate, QMarginsF, Qt, QSize
from PySide6.QtGui import QColor, QPageLayout, QPageSize, QTextDocument
from PySide6.QtPrintSupport import QPrintDialog, QPrinter
from PySide6.QtWidgets import (
    QDialog, QFileDialog, QFrame, QGraphicsDropShadowEffect, QHBoxLayout,
    QLabel, QMessageBox, QPushButton, QScrollArea, QTextBrowser, QVBoxLayout, QWidget
)
from ui.theme import COLORS, primary_button_qss
from ui.toast import Toast


def _logo_data_uri():
    logo_path = os.path.join("assets", "logo.jpg")
    if not os.path.exists(logo_path):
        return ""
    try:
        with open(logo_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    except OSError:
        return ""


def _render_html_to_pdf(html_content, output_path):
    printer = QPrinter(QPrinter.HighResolution)
    printer.setOutputFormat(QPrinter.PdfFormat)
    printer.setOutputFileName(output_path)
    printer.setPageSize(QPageSize(QPageSize.A4))
    printer.setPageMargins(QMarginsF(16, 16, 16, 16), QPageLayout.Millimeter)

    doc = QTextDocument()
    doc.setHtml(html_content)
    doc.print_(printer)


def _header_html(doc_title, subtitle):
    logo_uri = _logo_data_uri()
    logo_img = (
        f'<img src="{logo_uri}" width="56" height="56" style="border-radius: 8px;" />'
        if logo_uri
        else ""
    )
    return f"""
    <table width="100%" cellspacing="0" cellpadding="0" style="border-bottom: 2px solid #0284C7; padding-bottom: 12px; margin-bottom: 18px;">
        <tr>
            <td width="68" valign="middle">{logo_img}</td>
            <td valign="middle">
                <div style="font-size: 20pt; font-weight: 800; color: #0F172A;">VET VIBE</div>
                <div style="font-size: 9pt; color: #0284C7; font-weight: 700; letter-spacing: 1px;">ANIMAL HOSPITAL • DR. THIYANGI MADUSHIKA</div>
            </td>
            <td align="right" valign="middle">
                <div style="font-size: 14pt; font-weight: 700; color: #0F172A;">{html.escape(doc_title)}</div>
                <div style="font-size: 9pt; color: #64748B;">{html.escape(subtitle)}</div>
            </td>
        </tr>
    </table>
    """


def build_treatment_receipt_html(record):
    cost = float(record.get("cost") or 0.0)
    weight = f"{record['weight']} kg" if record.get("weight") else "—"
    age = html.escape(record.get("age") or "—")
    breed = html.escape(record.get("breed") or "—")
    contact = html.escape(record.get("contact_info") or "—")
    diagnosis = html.escape(record.get("diagnosis") or "—")
    details = html.escape(record.get("treatment_details") or "—").replace("\n", "<br/>")

    return f"""
    <html>
    <body style="font-family: Helvetica, Arial, sans-serif; color: #1E293B; font-size: 10.5pt;">
        {_header_html("CLINICAL RECEIPT", f"Receipt #{record['id']:04d}  •  Date: {record['date']}")}

        <table width="100%" cellspacing="0" cellpadding="8" style="background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 6px; margin-bottom: 18px;">
            <tr>
                <td width="50%"><b>Patient:</b> {html.escape(record['patient_name'])} ({html.escape(record['species'])})</td>
                <td width="50%"><b>Owner:</b> {html.escape(record['owner_name'])}</td>
            </tr>
            <tr>
                <td><b>Breed:</b> {breed}</td>
                <td><b>Contact:</b> {contact}</td>
            </tr>
            <tr>
                <td><b>Age at Visit:</b> {age}</td>
                <td><b>Weight:</b> {weight}</td>
            </tr>
        </table>

        <div style="font-size: 12pt; font-weight: 700; color: #0F172A; margin-bottom: 6px;">Diagnosis</div>
        <div style="padding: 10px 12px; background-color: #FFFFFF; border: 1px solid #E2E8F0; margin-bottom: 16px;">
            {diagnosis}
        </div>

        <div style="font-size: 12pt; font-weight: 700; color: #0F172A; margin-bottom: 6px;">Treatment &amp; Medications</div>
        <div style="padding: 10px 12px; background-color: #FFFFFF; border: 1px solid #E2E8F0; margin-bottom: 20px; line-height: 1.5;">
            {details}
        </div>

        <table width="100%" cellspacing="0" cellpadding="12" style="background-color: #0F172A; color: #FFFFFF;">
            <tr>
                <td style="font-size: 12pt; font-weight: 700;">TOTAL AMOUNT</td>
                <td align="right" style="font-size: 14pt; font-weight: 800; color: #38BDF8;">Rs. {cost:,.2f}</td>
            </tr>
        </table>

        <div style="margin-top: 28px; font-size: 9pt; color: #64748B; text-align: center;">
            Thank you for trusting Vet Vibe Animal Hospital with your pet's care.
        </div>
    </body>
    </html>
    """


def build_patient_summary_html(p, treatments, gces, age_str=""):
    total_spent = sum(float(t["cost"] or 0.0) for t in treatments)

    t_rows = ""
    for t in treatments:
        w = f"{t['weight']} kg" if t["weight"] else "—"
        t_rows += f"""
        <tr>
            <td>{html.escape(t['date'])}</td>
            <td>{html.escape(t['diagnosis'] or '—')}</td>
            <td>{html.escape(t['treatment_details'] or '—')}</td>
            <td>{w}</td>
            <td align="right">Rs. {float(t['cost'] or 0.0):,.2f}</td>
        </tr>
        """
    if not t_rows:
        t_rows = '<tr><td colspan="5" align="center" style="color:#64748B;">No treatment records.</td></tr>'

    g_rows = ""
    for g in gces:
        temp = f"{g['temperature']}°C" if g["temperature"] is not None else "—"
        g_rows += f"""
        <tr>
            <td>{html.escape(g['date'])}</td>
            <td>{temp}</td>
            <td>{html.escape(g['description'] or '—')}</td>
        </tr>
        """
    if not g_rows:
        g_rows = '<tr><td colspan="3" align="center" style="color:#64748B;">No GCE examination records.</td></tr>'

    generated_on = QDate.currentDate().toString("yyyy-MM-dd")
    return f"""
    <html>
    <body style="font-family: Helvetica, Arial, sans-serif; color: #1E293B; font-size: 10pt;">
        {_header_html("MEDICAL SUMMARY", f"Generated on {generated_on}")}

        <table width="100%" cellspacing="0" cellpadding="7" style="background-color: #F8FAFC; border: 1px solid #E2E8F0; margin-bottom: 18px;">
            <tr>
                <td width="50%"><b>Patient:</b> {html.escape(p['name'])} ({html.escape(p['species'])})</td>
                <td width="50%"><b>Owner:</b> {html.escape(p['owner_name'])}</td>
            </tr>
            <tr>
                <td><b>Breed:</b> {html.escape(p.get('breed') or '—')}</td>
                <td><b>Contact:</b> {html.escape(p.get('contact_info') or '—')}</td>
            </tr>
            <tr>
                <td><b>DOB / Age:</b> {html.escape(p.get('dob') or '—')} ({html.escape(age_str or '—')})</td>
                <td><b>Total Clinical Spend:</b> Rs. {total_spent:,.2f}</td>
            </tr>
        </table>

        <div style="font-size: 12pt; font-weight: 700; color: #0F172A; margin-bottom: 6px;">Treatment History ({len(treatments)})</div>
        <table width="100%" cellspacing="0" cellpadding="6" border="1" style="border-collapse: collapse; border-color: #E2E8F0; margin-bottom: 18px;">
            <tr style="background-color: #F1F5F9; font-weight: bold;">
                <th align="left">Date</th>
                <th align="left">Diagnosis</th>
                <th align="left">Details</th>
                <th align="left">Weight</th>
                <th align="right">Cost</th>
            </tr>
            {t_rows}
        </table>

        <div style="font-size: 12pt; font-weight: 700; color: #0F172A; margin-bottom: 6px;">General Clinic Examinations ({len(gces)})</div>
        <table width="100%" cellspacing="0" cellpadding="6" border="1" style="border-collapse: collapse; border-color: #E2E8F0;">
            <tr style="background-color: #F1F5F9; font-weight: bold;">
                <th align="left" width="18%">Date</th>
                <th align="left" width="14%">Temp</th>
                <th align="left">Observations</th>
            </tr>
            {g_rows}
        </table>
    </body>
    </html>
    """


class PdfPreviewDialog(QDialog):
    def __init__(self, parent, title, html_content, default_filename):
        super().__init__(parent)
        self.html_content = html_content
        self.default_filename = default_filename

        self.setWindowTitle(title)
        self.resize(780, 740)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 12, 12, 12)

        container = QFrame()
        container.setObjectName("PreviewContainer")
        container.setStyleSheet(f"""
            #PreviewContainer {{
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
        container.setGraphicsEffect(shadow)
        outer.addWidget(container)

        root = QVBoxLayout(container)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Header
        header = QFrame()
        header.setFixedHeight(62)
        header.setObjectName("PreviewHeader")
        header.setStyleSheet("""
            #PreviewHeader {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0F172A, stop:1 #0284C7);
                border-top-left-radius: 16px;
                border-top-right-radius: 16px;
            }
            QLabel { background: transparent; border: none; color: white; }
        """)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(20, 0, 20, 0)
        h_layout.setSpacing(10)

        icon_lbl = QLabel()
        icon_lbl.setPixmap(qta.icon("fa5s.file-invoice", color="#38BDF8").pixmap(QSize(22, 22)))
        h_layout.addWidget(icon_lbl)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: white;")
        h_layout.addWidget(title_lbl)
        h_layout.addStretch()

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(30, 30)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.reject)
        close_btn.setStyleSheet("""
            QPushButton { background: transparent; color: white; font-size: 16px; border: none; border-radius: 15px; }
            QPushButton:hover { background: rgba(255, 255, 255, 0.2); }
        """)
        h_layout.addWidget(close_btn)
        root.addWidget(header)

        # Paper Preview Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background: transparent; border: none;")

        sheet_host = QWidget()
        sheet_host.setStyleSheet("background: transparent;")
        sheet_layout = QVBoxLayout(sheet_host)
        sheet_layout.setContentsMargins(28, 22, 28, 22)
        sheet_layout.setAlignment(Qt.AlignHCenter)

        paper = QFrame()
        paper.setObjectName("PaperSheet")
        paper.setFixedWidth(660)
        paper.setStyleSheet("""
            #PaperSheet {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E1;
                border-radius: 8px;
            }
        """)
        paper_shadow = QGraphicsDropShadowEffect(paper)
        paper_shadow.setBlurRadius(20)
        paper_shadow.setXOffset(0)
        paper_shadow.setYOffset(4)
        paper_shadow.setColor(QColor(15, 23, 42, 35))
        paper.setGraphicsEffect(paper_shadow)

        paper_layout = QVBoxLayout(paper)
        paper_layout.setContentsMargins(24, 24, 24, 24)

        self.viewer = QTextBrowser()
        self.viewer.setOpenExternalLinks(False)
        self.viewer.setFrameShape(QFrame.NoFrame)
        self.viewer.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.viewer.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.viewer.setStyleSheet("background-color: #FFFFFF; color: #1E293B; border: none;")
        self.viewer.setHtml(html_content)
        self.viewer.document().setTextWidth(612)
        doc_height = int(self.viewer.document().size().height()) + 20
        self.viewer.setMinimumHeight(max(520, doc_height))
        paper_layout.addWidget(self.viewer)

        sheet_layout.addWidget(paper)
        scroll.setWidget(sheet_host)
        root.addWidget(scroll, 1)

        # Footer Actions
        footer = QFrame()
        footer.setFixedHeight(68)
        footer.setObjectName("PreviewFooter")
        footer.setStyleSheet(f"""
            #PreviewFooter {{
                background-color: {COLORS['surface']};
                border-top: 1px solid {COLORS['border']};
                border-bottom-left-radius: 16px;
                border-bottom-right-radius: 16px;
            }}
        """)
        f_layout = QHBoxLayout(footer)
        f_layout.setContentsMargins(20, 0, 20, 0)
        f_layout.setSpacing(10)

        self.btn_print = QPushButton(" Print...")
        self.btn_print.setIcon(qta.icon("fa5s.print", color="white"))
        self.btn_print.setCursor(Qt.PointingHandCursor)
        self.btn_print.setStyleSheet(primary_button_qss(COLORS["primary"], COLORS["primary_light"]))
        self.btn_print.clicked.connect(self.print_document)
        f_layout.addWidget(self.btn_print)

        self.btn_save_pdf = QPushButton(" Save PDF...")
        self.btn_save_pdf.setIcon(qta.icon("fa5s.file-pdf", color="white"))
        self.btn_save_pdf.setCursor(Qt.PointingHandCursor)
        self.btn_save_pdf.setStyleSheet(primary_button_qss(COLORS["success_dark"], COLORS["success"]))
        self.btn_save_pdf.clicked.connect(self.save_pdf)
        f_layout.addWidget(self.btn_save_pdf)

        f_layout.addStretch()

        btn_close = QPushButton("Close")
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.setMinimumWidth(100)
        btn_close.clicked.connect(self.accept)
        btn_close.setStyleSheet(f"""
            QPushButton {{
                background: {COLORS['surface_subtle']};
                border: 1px solid {COLORS['border_strong']};
                color: {COLORS['text_primary']};
                padding: 8px 18px;
                border-radius: 10px;
                font-weight: 600;
            }}
            QPushButton:hover {{ background: {COLORS['surface_hover']}; }}
        """)
        f_layout.addWidget(btn_close)
        root.addWidget(footer)

    def print_document(self):
        printer = QPrinter(QPrinter.HighResolution)
        printer.setPageSize(QPageSize(QPageSize.A4))
        printer.setPageMargins(QMarginsF(16, 16, 16, 16), QPageLayout.Millimeter)
        dlg = QPrintDialog(printer, self)
        if dlg.exec():
            doc = QTextDocument()
            doc.setHtml(self.html_content)
            doc.print_(printer)

    def save_pdf(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save PDF", self.default_filename, "PDF Files (*.pdf)"
        )
        if not file_path:
            return
        try:
            _render_html_to_pdf(self.html_content, file_path)
            Toast.show_message(self.parent().window() if self.parent() else self, "PDF saved successfully.")
        except Exception as e:
            QMessageBox.critical(self, "PDF Error", f"Failed to generate PDF:\n{e}")


def export_treatment_receipt_pdf(parent, db, treatment_id, output_path=None, preview=True):
    record = db.get_treatment_with_patient(treatment_id)
    if not record:
        QMessageBox.warning(parent, "Not Found", "Could not load the selected treatment record.")
        return None

    html_content = build_treatment_receipt_html(record)
    safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in (record["patient_name"] or "patient"))
    default_name = f"receipt_{safe_name}_{record['date']}.pdf"

    if preview and not output_path:
        dlg = PdfPreviewDialog(parent, f"Receipt Preview — {record['patient_name']}", html_content, default_name)
        dlg.exec()
        return None

    if not output_path:
        output_path, _ = QFileDialog.getSaveFileName(
            parent, "Save Treatment Receipt (PDF)", default_name, "PDF Files (*.pdf)"
        )
        if not output_path:
            return None

    try:
        _render_html_to_pdf(html_content, output_path)
        Toast.show_message(parent.window() if parent else parent, "Receipt PDF saved.")
        return output_path
    except Exception as e:
        QMessageBox.critical(parent, "PDF Error", f"Failed to generate receipt PDF:\n{e}")
        return None


def export_patient_summary_pdf(parent, db, patient_id, age_str="", output_path=None, preview=True):
    patient = db.get_patient(patient_id)
    if not patient:
        QMessageBox.warning(parent, "Not Found", "Patient record not found.")
        return None

    p = dict(patient)
    treatments = db.get_patient_treatments(patient_id)
    gces = db.get_patient_gce(patient_id)
    html_content = build_patient_summary_html(p, treatments, gces, age_str=age_str)

    safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in (p["name"] or "patient"))
    today_str = QDate.currentDate().toString("yyyy-MM-dd")
    default_name = f"medical_summary_{safe_name}_{today_str}.pdf"

    if preview and not output_path:
        dlg = PdfPreviewDialog(parent, f"Medical Summary Preview — {p['name']}", html_content, default_name)
        dlg.exec()
        return None

    if not output_path:
        output_path, _ = QFileDialog.getSaveFileName(
            parent, "Export Patient Medical Summary (PDF)", default_name, "PDF Files (*.pdf)"
        )
        if not output_path:
            return None

    try:
        _render_html_to_pdf(html_content, output_path)
        Toast.show_message(parent.window() if parent else parent, "Medical summary PDF saved.")
        return output_path
    except Exception as e:
        QMessageBox.critical(parent, "PDF Error", f"Failed to generate medical summary PDF:\n{e}")
        return None
