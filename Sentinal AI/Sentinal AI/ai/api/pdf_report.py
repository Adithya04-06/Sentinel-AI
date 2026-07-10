import os
import uuid
import datetime
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib import colors

# Corporate Color Palette matching Deloitte/EY/KPMG report design standards
PRIMARY_COLOR = HexColor("#0f172a")    # Slate 900
SECONDARY_COLOR = HexColor("#1e3a8a")  # Blue 900
ACCENT_COLOR = HexColor("#0d9488")     # Teal 600
LIGHT_BG = HexColor("#f8fafc")         # Slate 50
TEXT_COLOR = HexColor("#334155")       # Slate 700
BORDER_COLOR = HexColor("#cbd5e1")     # Slate 300
GOLD_COLOR = HexColor("#eab308")       # Yellow 500

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "data" / "reports"

def draw_cover(canvas, doc):
    """Draws left vertical decorative color banners on Page 1 (Cover Page)."""
    canvas.saveState()
    canvas.setFillColor(SECONDARY_COLOR)
    canvas.rect(0, 0, 30, 842, fill=True, stroke=False)
    canvas.setFillColor(GOLD_COLOR)
    canvas.rect(30, 0, 10, 842, fill=True, stroke=False)
    canvas.restoreState()

def draw_later(canvas, doc):
    """Draws corporate headers and footers with page numbers on Pages 2-8."""
    canvas.saveState()
    
    # Top header rule
    canvas.setStrokeColor(BORDER_COLOR)
    canvas.setLineWidth(0.5)
    canvas.line(54, 780, 541, 780)
    
    # Header Branding Text
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(PRIMARY_COLOR)
    canvas.drawString(54, 787, "SENTINEL AI AUDIT REPORT")
    
    # Bottom footer rule
    canvas.line(54, 60, 541, 60)
    
    # Footer Metadata
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(TEXT_COLOR)
    canvas.drawString(54, 48, "Sentinel AI | Enterprise Invoice Fraud Detection Platform")
    canvas.drawString(340, 48, "Confidential")
    
    page_num = canvas.getPageNumber()
    canvas.drawRightString(541, 48, f"Page {page_num}")
    canvas.restoreState()

def generate_pdf_report(ocr: dict, validation: dict, prediction: dict, exec_summary: dict, investigation: dict) -> str:
    """
    Creates an 8-page invoice audit report using ReportLab Flowables.
    Saves PDF file to disk and returns download URL.
    """
    # Create static reports folder
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    
    report_id = f"REP-{datetime.datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    filename = f"report_{uuid.uuid4().hex[:10]}.pdf"
    file_path = REPORTS_DIR / filename
    
    # Doc template (A4 standard: 595.27 x 841.89 points)
    doc = SimpleDocTemplate(
        str(file_path),
        pagesize=A4,
        leftMargin=54,
        rightMargin=54,
        topMargin=80,
        bottomMargin=80
    )
    
    styles = getSampleStyleSheet()
    
    # Design custom ParagraphStyles (with matched leading to prevent overlap)
    title_style = ParagraphStyle(
        "CoverTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=30,
        textColor=PRIMARY_COLOR,
        alignment=0,
        spaceAfter=15
    )
    subtitle_style = ParagraphStyle(
        "CoverSubtitle",
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=ACCENT_COLOR,
        alignment=0
    )
    header_style = ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        textColor=PRIMARY_COLOR,
        spaceAfter=15,
        keepWithNext=True
    )
    sub_style = ParagraphStyle(
        "SubHeader",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=SECONDARY_COLOR,
        spaceAfter=10,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=TEXT_COLOR
    )
    confidential_style = ParagraphStyle(
        "ConfidentialNotice",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=8,
        leading=11,
        textColor=HexColor("#64748b")
    )
    
    story = []
    
    # Extract keys safely
    vendor = ocr.get("vendor_name") or "Unknown Vendor"
    inv_no = ocr.get("invoice_number") or "Unknown Invoice"
    inv_date = ocr.get("invoice_date") or "Unknown Date"
    try:
        inv_amount = float(ocr.get("invoice_amount", 0.0) or 0.0)
    except ValueError:
        inv_amount = 0.0
        
    status = prediction.get("prediction") or "Unknown"
    risk_level = str(prediction.get("risk_level") or "LOW").upper()
    try:
        risk_score = float(prediction.get("risk_score", 0.0) or 0.0)
    except ValueError:
        risk_score = 0.0
        
    raw_exec_summary = exec_summary.get("summary") if isinstance(exec_summary, dict) else str(exec_summary)
    
    # ---------------- PAGE 1: COVER PAGE ----------------
    story.append(Spacer(1, 100))
    story.append(Paragraph("SENTINEL AI PLATFORM", subtitle_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("INVOICE AUDIT & RISK ANALYSIS REPORT", title_style))
    story.append(Spacer(1, 30))
    
    metadata_data = [
        [Paragraph("<b>Report ID:</b>", body_style), Paragraph(report_id, body_style)],
        [Paragraph("<b>Invoice Reference:</b>", body_style), Paragraph(inv_no, body_style)],
        [Paragraph("<b>Audited Vendor:</b>", body_style), Paragraph(vendor, body_style)],
        [Paragraph("<b>Audit Date:</b>", body_style), Paragraph(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), body_style)],
        [Paragraph("<b>Risk Status:</b>", body_style), Paragraph(f"<b><font color='red'>{risk_level} RISK</font></b>" if risk_level == "HIGH" else f"<b>{risk_level} RISK</b>", body_style)]
    ]
    t_meta = Table(metadata_data, colWidths=[130, 350])
    t_meta.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('LINEBELOW', (0,0), (-1,-1), 0.5, BORDER_COLOR)
    ]))
    story.append(t_meta)
    
    story.append(Spacer(1, 150))
    story.append(Paragraph("<b>CONFIDENTIALITY NOTICE:</b><br/>This document contains highly sensitive financial audit reports generated automatically by the Sentinel AI Fraud Detection Platform. Distribution, duplication, or dissemination of this document, in whole or in part, without the express written consent of the enterprise Chief Audit Officer is strictly prohibited.", confidential_style))
    
    # Transition to Page 2
    story.append(PageBreak())
    
    # ---------------- PAGE 2: EXECUTIVE SUMMARY ----------------
    story.append(Paragraph("SECTION 1: EXECUTIVE SUMMARY", header_style))
    story.append(Spacer(1, 10))
    
    overview_data = [
        ["Vendor Name", "Invoice No", "Invoice Date", "Invoice Amount", "ML Risk Score", "Risk Level"],
        [vendor, inv_no, inv_date, f"${inv_amount:,.2f}", f"{risk_score}%", risk_level]
    ]
    t_over = Table(overview_data, colWidths=[100, 80, 80, 80, 80, 67])
    t_over.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), SECONDARY_COLOR),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_over)
    story.append(Spacer(1, 30))
    
    story.append(Paragraph("Audit Narrative & Overview", sub_style))
    story.append(Paragraph(raw_exec_summary or "An automated executive summary is not available for this audit report.", body_style))
    
    # Transition to Page 3
    story.append(PageBreak())
    
    # ---------------- PAGE 3: INVOICE METADATA & LINE ITEMS ----------------
    story.append(Paragraph("SECTION 2: INVOICE DATA & LINE ITEMS", header_style))
    story.append(Spacer(1, 10))
    
    meta_info = [
        ["Tax (GST) Number", "Payment Terms", "OCR Read Confidence"],
        [ocr.get("gst_number") or "N/A", ocr.get("payment_terms") or "N/A", f"{ocr.get('confidence_score', 1.0) * 100:.2f}%"]
    ]
    t_meta_info = Table(meta_info, colWidths=[162, 162, 163])
    t_meta_info.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), LIGHT_BG),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_meta_info)
    story.append(Spacer(1, 25))
    
    story.append(Paragraph("Extracted Invoice Line Items", sub_style))
    
    items_header = [["Item Description", "Qty", "Unit Price", "Total Amount"]]
    items_rows = []
    total_items_sum = 0.0
    for item in ocr.get("line_items", []):
        desc = item.get("description") or "N/A"
        try:
            qty = float(item.get("quantity", 0.0) or 0.0)
        except ValueError:
            qty = 0.0
        try:
            price = float(item.get("unit_price", 0.0) or 0.0)
        except ValueError:
            price = 0.0
        try:
            amt = float(item.get("amount", 0.0) or 0.0)
        except ValueError:
            amt = 0.0
            
        total_items_sum += amt
        items_rows.append([desc, f"{qty:,.1f}", f"${price:,.2f}", f"${amt:,.2f}"])
        
    if not items_rows:
        items_rows.append(["No line items extracted by OCR engine.", "-", "-", "-"])
        
    # Totals row
    items_rows.append(["Total Extracted Subtotal", "", "", f"${total_items_sum:,.2f}"])
    
    t_items = Table(items_header + items_rows, colWidths=[247, 60, 90, 90])
    t_items.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY_COLOR),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('ALIGN', (0,1), (0,-1), 'LEFT'),
        ('ALIGN', (1,1), (-1,-1), 'RIGHT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_items)
    
    # Transition to Page 4
    story.append(PageBreak())
    
    # ---------------- PAGE 4: VALIDATION REPORT ----------------
    story.append(Paragraph("SECTION 3: RULES VALIDATION SUMMARY", header_style))
    story.append(Spacer(1, 10))
    
    gst_v = validation.get("gst_valid", False)
    dup_v = validation.get("duplicate_invoice", False)
    vend_v = validation.get("vendor_exists", False)
    date_v = validation.get("invoice_date_valid", False)
    amt_v = validation.get("amount_consistent", False)
    
    validation_rows = [
        ["Audit Rule Check", "Validation Status", "Details / Observations"],
        ["GSTIN Format check", "PASSED" if gst_v else "FAILED", "GST number conforms to standard Indian formats." if gst_v else "GSTIN registration code is invalid or missing."],
        ["Duplicate Invoice check", "PASSED" if not dup_v else "FAILED", "Invoice number is unique in processed ledger." if not dup_v else "Invoice number matches previously processed records in database."],
        ["Vendor Master lookup", "PASSED" if vend_v else "FAILED", "Vendor name resolved in CSV vendor master database." if vend_v else "Vendor name was not found in Master database."],
        ["Invoice Date validation", "PASSED" if date_v else "FAILED", "Date is mathematically valid and in the past." if date_v else "Invoice date is in the future, impossible, or unparseable."],
        ["Amount Math consistency", "PASSED" if amt_v else "FAILED", "Invoice total matches subtotal + standard tax." if amt_v else "Invoice grand total deviates from line items arithmetic."]
    ]
    
    t_val = Table(validation_rows, colWidths=[150, 80, 257])
    t_val.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), LIGHT_BG),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (1,1), (1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    
    for idx in range(1, 6):
        status_text = validation_rows[idx][1]
        t_val.setStyle(TableStyle([
            ('TEXTCOLOR', (1, idx), (1, idx), colors.green if status_text == "PASSED" else colors.red),
            ('FONTNAME', (1, idx), (1, idx), 'Helvetica-Bold'),
        ]))
        
    story.append(t_val)
    story.append(Spacer(1, 35))
    
    story.append(Paragraph("Validation Engine Warning Flags", sub_style))
    flags_list = validation.get("validation_flags", [])
    if not flags_list:
        story.append(Paragraph("No validation flags raised. All engine checks passed successfully.", body_style))
    else:
        flags_text = "<br/>".join([f"- <font color='red'><b>WARNING:</b></font> {flag}" for flag in flags_list])
        story.append(Paragraph(flags_text, body_style))
        
    # Transition to Page 5
    story.append(PageBreak())
    
    # ---------------- PAGE 5: AI INVESTIGATION ----------------
    story.append(Paragraph("SECTION 4: AI FRAUD INVESTIGATION REPORT", header_style))
    story.append(Spacer(1, 10))
    
    inv_report = investigation.get("investigation_report", {}) if "investigation_report" in investigation else investigation
    anomalies = inv_report.get("detected_anomalies", [])
    anomalies_str = ", ".join(anomalies) if isinstance(anomalies, list) else str(anomalies)
    
    investigation_rows = [
        [Paragraph("<b>Investigation Parameter</b>", body_style), Paragraph("<b>Audit Analysis Results</b>", body_style)],
        [Paragraph("<b>Report Severity:</b>", body_style), Paragraph(f"<b>{inv_report.get('severity', risk_level)}</b>", body_style)],
        [Paragraph("<b>Detected Anomalies:</b>", body_style), Paragraph(anomalies_str or "No anomalies detected.", body_style)],
        [Paragraph("<b>Risk Analysis:</b>", body_style), Paragraph(inv_report.get("risk_analysis") or "N/A", body_style)],
        [Paragraph("<b>Possible Causes:</b>", body_style), Paragraph(inv_report.get("possible_causes") or "N/A", body_style)],
        [Paragraph("<b>Recommended Action:</b>", body_style), Paragraph(inv_report.get("recommended_action") or "N/A", body_style)],
        [Paragraph("<b>Audit Notes:</b>", body_style), Paragraph(inv_report.get("audit_notes") or "N/A", body_style)]
    ]
    
    t_inv = Table(investigation_rows, colWidths=[130, 357])
    t_inv.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), LIGHT_BG),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_inv)
    
    # Transition to Page 6
    story.append(PageBreak())
    
    # ---------------- PAGE 6: RISK DASHBOARD ----------------
    story.append(Paragraph("SECTION 5: RISK DASHBOARD", header_style))
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("Audit Risk Meter Indicator", sub_style))
    story.append(Spacer(1, 10))
    
    meter_headers = ["LOW RISK", "MEDIUM RISK", "HIGH RISK"]
    meter_status = ["", "", ""]
    if risk_level == "LOW":
        meter_status[0] = "▶ ACTIVE SELECTION ◀"
    elif risk_level == "MEDIUM":
        meter_status[1] = "▶ ACTIVE SELECTION ◀"
    else:
        meter_status[2] = "▶ ACTIVE SELECTION ◀"
        
    t_meter = Table([meter_headers, meter_status], colWidths=[162, 162, 163])
    t_meter.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,0), colors.green),
        ('BACKGROUND', (1,0), (1,0), colors.orange),
        ('BACKGROUND', (2,0), (2,0), colors.red),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('GRID', (0,0), (-1,-1), 1, PRIMARY_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 12),
        ('BOTTOMPADDING', (0,0), (-1,-1), 12),
        ('FONTNAME', (0,1), (-1,1), 'Helvetica-Bold'),
        ('TEXTCOLOR', (0,1), (-1,1), PRIMARY_COLOR)
    ]))
    story.append(t_meter)
    story.append(Spacer(1, 30))
    
    story.append(Paragraph("Key Fraud Risk Factor Breakdown", sub_style))
    story.append(Spacer(1, 10))
    
    risk_factors = []
    if risk_level == "HIGH":
        risk_factors.append("<b>Primary: High classification risk score:</b> Machine learning prediction flags anomalies in invoice patterns.")
    if dup_v:
        risk_factors.append("<b>Validation: Duplicate invoice warning:</b> Invoice matches previously processed ledger records, raising double-billing alerts.")
    if not vend_v:
        risk_factors.append("<b>Validation: Ghost vendor alert:</b> The vendor name was not matched in the corporate registry master records.")
    if not gst_v:
        risk_factors.append("<b>Validation: Invalid GSTIN registration:</b> The provided GST formatting code is missing or violates Indian tax entity rules.")
    if not amt_v:
        risk_factors.append("<b>Validation: Inconsistent arithmetic total:</b> Invoice grand total deviates from subtotal math.")
        
    if not risk_factors:
        risk_factors.append("No primary fraud risk factors detected. Operating metrics are verified.")
        
    factors_text = "<br/><br/>".join([f"{idx+1}. {factor}" for idx, factor in enumerate(risk_factors)])
    story.append(Paragraph(factors_text, body_style))
    
    # Transition to Page 7
    story.append(PageBreak())
    
    # ---------------- PAGE 7: RECOMMENDATIONS ----------------
    story.append(Paragraph("SECTION 6: AUDIT RECOMMENDATIONS", header_style))
    story.append(Spacer(1, 10))
    
    immediate_actions = []
    monitoring_strategies = []
    
    if risk_level == "HIGH":
        immediate_actions = [
            "<b>HOLD PAYMENT:</b> Issue an immediate payment lock on invoice ID in ERP system.",
            "<b>VENDOR CLARIFICATION:</b> Request business registration verification from vendor.",
            "<b>DUPLICATE AUDIT:</b> Trace bank transaction accounts to check for duplicate payment execution."
        ]
        monitoring_strategies = [
            "<b>VENDOR REGISTRY LOCK:</b> Suspend automatic billing approval for vendor until registry updates.",
            "<b>HISTORICAL INVOICES SCRUB:</b> Review prior payments made to vendor in the past 12 months."
        ]
    elif risk_level == "MEDIUM":
        immediate_actions = [
            "<b>MANUAL VERIFICATION:</b> Assign senior internal auditor to inspect original invoice copy.",
            "<b>AMOUNT RECONCILIATION:</b> Check item quantity pricing values with purchase orders."
        ]
        monitoring_strategies = [
            "<b>SAMPLING FREQUENCY:</b> Increase audit selection weight for the vendor submissions."
        ]
    else:
        immediate_actions = [
            "<b>PROCEED WITH PAYMENT:</b> Standard invoice matches all parameters. Release invoice to payment queue."
        ]
        monitoring_strategies = [
            "<b>ROUTINE SAMPLING:</b> Keep standard automated monitoring active."
        ]
        
    story.append(Paragraph("Immediate Audit Actions", sub_style))
    story.append(Spacer(1, 5))
    story.append(Paragraph("<br/>".join([f"- {action}" for action in immediate_actions]), body_style))
    story.append(Spacer(1, 30))
    
    story.append(Paragraph("Future Monitoring & Controls", sub_style))
    story.append(Spacer(1, 5))
    story.append(Paragraph("<br/>".join([f"- {strategy}" for strategy in monitoring_strategies]), body_style))
    
    # Transition to Page 8
    story.append(PageBreak())
    
    # ---------------- PAGE 8: APPENDIX ----------------
    story.append(Paragraph("SECTION 7: APPENDIX & SYSTEM INFORMATION", header_style))
    story.append(Spacer(1, 15))
    
    system_info = [
        ["Technical Specification", "System Configuration / Version Identifier"],
        ["Platform Name", "Sentinel AI Invoice Auditing Platform"],
        ["Validation Engine", "Validation Rules Engine v1.0"],
        ["ML Fraud Classifier", "Random Forest Classifier (Ensemble Encoder)"],
        ["Generative AI Assistant", "Google Gemini 1.5 Flash API Service"],
        ["OCR Extraction Engine", "PaddleOCR Layout Parser Engine v3"],
        ["Audit Session Unique Hash", str(uuid.uuid5(uuid.NAMESPACE_DNS, report_id))],
        ["Unique Audit Reference ID", report_id],
        ["Audit Timestamp", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S %Z")]
    ]
    t_sys = Table(system_info, colWidths=[180, 307])
    t_sys.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY_COLOR),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,-1), 'Courier'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_sys)
    story.append(Spacer(1, 40))
    
    qr_data = [
        ["[ SYSTEM QR CODE EMBED ]"],
        [f"REF: {report_id}"],
        ["CONFIDENTIAL AUDIT HASH"]
    ]
    t_qr = Table(qr_data, colWidths=[300])
    t_qr.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('FONTNAME', (0,0), (-1,-1), 'Courier'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 1, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 15),
        ('BOTTOMPADDING', (0,0), (-1,-1), 15),
        ('BACKGROUND', (0,0), (-1,-1), LIGHT_BG)
    ]))
    story.append(t_qr)
    
    # 3. Build document with cover page border drawing callbacks
    doc.build(story, onFirstPage=draw_cover, onLaterPages=draw_later)
    
    # 4. Return server download link
    return f"http://127.0.0.1:8000/reports/{filename}"
