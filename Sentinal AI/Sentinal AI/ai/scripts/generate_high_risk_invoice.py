import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

import fitz  # PyMuPDF

def create_high_risk_invoice():
    pdf_path = BASE_DIR / "outputs" / "high_risk_invoice.pdf"
    png_path = BASE_DIR / "outputs" / "high_risk_invoice.png"
    
    # Create PDF
    doc = fitz.open()
    page = doc.new_page(width=595, height=842) # A4 size in points
    
    # Insert text mimicking an invoice layout but with multiple anomalies
    page.insert_text(fitz.Point(50, 60), "Unregistered Fake Vendor LLC", fontsize=18) 
    page.insert_text(fitz.Point(50, 80), "Illegal Services Provider", fontsize=10)
    page.insert_text(fitz.Point(50, 100), "GSTIN: INVALID_GST_12345", fontsize=10) 
    
    page.insert_text(fitz.Point(380, 60), "INVOICE", fontsize=20)
    # Using a duplicate invoice number
    page.insert_text(fitz.Point(380, 85), "Invoice No: INV-100234", fontsize=10)
    page.insert_text(fitz.Point(380, 105), "Date: 09/07/2027", fontsize=10) # future date
    
    # Bill To section
    page.insert_text(fitz.Point(50, 150), "Bill To:", fontsize=10)
    page.insert_text(fitz.Point(50, 165), "Sentinal AI Inc.", fontsize=10)
    
    # Table headers
    page.insert_text(fitz.Point(50, 240), "Description", fontsize=10)
    page.insert_text(fitz.Point(460, 240), "Amount", fontsize=10)
    page.insert_text(fitz.Point(50, 250), "-----------------------------------------------------------------------------------------", fontsize=10)
    
    # Line items
    page.insert_text(fitz.Point(50, 270), "Shady Consultancy Fees", fontsize=10)
    page.insert_text(fitz.Point(460, 270), "100.00", fontsize=10)
    page.insert_text(fitz.Point(50, 330), "-----------------------------------------------------------------------------------------", fontsize=10)
    
    # Grand Total (Inconsistent with line items: total is 999999.00 but sum of line items is 100.00)
    page.insert_text(fitz.Point(350, 360), "Grand Total: 999999.00", fontsize=10)
    page.insert_text(fitz.Point(350, 380), "Payment Terms: Immediate cash only", fontsize=10)
    
    # Save PDF
    pdf_path.parent.mkdir(exist_ok=True, parents=True)
    doc.save(str(pdf_path))
    doc.close()
    
    # Render PDF page to image PNG for OCR tests
    doc = fitz.open(str(pdf_path))
    page = doc[0]
    pix = page.get_pixmap(dpi=150)
    pix.save(str(png_path))
    doc.close()
    print("Generated high risk mock invoice at", pdf_path)

if __name__ == "__main__":
    create_high_risk_invoice()
