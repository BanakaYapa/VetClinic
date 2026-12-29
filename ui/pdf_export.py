"""Branded Vet Vibe PDF generation for treatment receipts and patient medical summaries."""

import base64
import html
import os
from PySide6.QtCore import QDate, QMarginsF
from PySide6.QtGui import QPageLayout, QPageSize, QTextDocument
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtWidgets import QFileDialog, QMessageBox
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


def export_treatment_receipt_pdf(parent, db, treatment_id, output_path=None):
    record = db.get_treatment_with_patient(treatment_id)
    if not record:
        QMessageBox.warning(parent, "Not Found", "Could not load the selected treatment record.")
        return None

    if not output_path:
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in (record["patient_name"] or "patient"))
        default_name = f"receipt_{safe_name}_{record['date']}.pdf"
        output_path, _ = QFileDialog.getSaveFileName(
            parent, "Save Treatment Receipt (PDF)", default_name, "PDF Files (*.pdf)"
        )
        if not output_path:
            return None

    cost = float(record.get("cost") or 0.0)
    weight = f"{record['weight']} kg" if record.get("weight") else "—"
    age = html.escape(record.get("age") or "—")
    breed = html.escape(record.get("breed") or "—")
    contact = html.escape(record.get("contact_info") or "—")
    diagnosis = html.escape(record.get("diagnosis") or "—")
    details = html.escape(record.get("treatment_details") or "—").replace("\n", "<br/>")

    html_content = f"""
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

    try:
        _render_html_to_pdf(html_content, output_path)
        Toast.show_message(parent.window() if parent else parent, "Receipt PDF saved.")
        return output_path
    except Exception as e:
        QMessageBox.critical(parent, "PDF Error", f"Failed to generate receipt PDF:\n{e}")
        return None


def export_patient_summary_pdf(parent, db, patient_id, age_str="", output_path=None):
    patient = db.get_patient(patient_id)
    if not patient:
        QMessageBox.warning(parent, "Not Found", "Patient record not found.")
        return None

    p = dict(patient)
    if not output_path:
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in (p["name"] or "patient"))
        today_str = QDate.currentDate().toString("yyyy-MM-dd")
        default_name = f"medical_summary_{safe_name}_{today_str}.pdf"
        output_path, _ = QFileDialog.getSaveFileName(
            parent, "Export Patient Medical Summary (PDF)", default_name, "PDF Files (*.pdf)"
        )
        if not output_path:
            return None

    treatments = db.get_patient_treatments(patient_id)
    gces = db.get_patient_gce(patient_id)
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
    html_content = f"""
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

    try:
        _render_html_to_pdf(html_content, output_path)
        Toast.show_message(parent.window() if parent else parent, "Medical summary PDF saved.")
        return output_path
    except Exception as e:
        QMessageBox.critical(parent, "PDF Error", f"Failed to generate medical summary PDF:\n{e}")
        return None
