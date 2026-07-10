import sys
from pathlib import Path
import json

# Add workspace root to path so we can import our service modules
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

import fitz  # PyMuPDF
from ai.api.ocr_parser import parse_invoice_data

def create_mock_invoice():
    """Programmatically generates a mock PDF and renders it to a PNG for OCR testing."""
    # Create PDF
    doc = fitz.open()
    page = doc.new_page(width=595, height=842) # A4 size in points
    
    # Insert text mimicking an invoice layout
    page.insert_text(fitz.Point(50, 60), "Pingle-Dugar", fontsize=18) # Matching vendor_master.csv VEN0001
    page.insert_text(fitz.Point(50, 80), "Cloud Services Provider", fontsize=10)
    page.insert_text(fitz.Point(50, 100), "GSTIN: 13DERPK5425A1Z5", fontsize=10) # Matching vendor_master.csv
    
    page.insert_text(fitz.Point(380, 60), "INVOICE", fontsize=20)
    page.insert_text(fitz.Point(380, 85), "Invoice No: INV-100234", fontsize=10)
    page.insert_text(fitz.Point(380, 105), "Date: 09/07/2026", fontsize=10)
    
    # Bill To section
    page.insert_text(fitz.Point(50, 150), "Bill To:", fontsize=10)
    page.insert_text(fitz.Point(50, 165), "Sentinal AI Inc.", fontsize=10)
    page.insert_text(fitz.Point(50, 180), "Bengaluru, Karnataka", fontsize=10)
    
    # Table headers
    page.insert_text(fitz.Point(50, 240), "Description", fontsize=10)
    page.insert_text(fitz.Point(320, 240), "Qty", fontsize=10)
    page.insert_text(fitz.Point(380, 240), "Unit Price", fontsize=10)
    page.insert_text(fitz.Point(460, 240), "Amount", fontsize=10)
    
    # Table line divider
    page.insert_text(fitz.Point(50, 250), "-----------------------------------------------------------------------------------------", fontsize=10)
    
    # Line items
    page.insert_text(fitz.Point(50, 270), "Cloud Virtual Server VM-Large", fontsize=10)
    page.insert_text(fitz.Point(320, 270), "2.00", fontsize=10)
    page.insert_text(fitz.Point(380, 270), "15000.00", fontsize=10)
    page.insert_text(fitz.Point(460, 270), "30000.00", fontsize=10)
    
    page.insert_text(fitz.Point(50, 290), "Object Storage 5TB Capacity", fontsize=10)
    page.insert_text(fitz.Point(320, 290), "1.00", fontsize=10)
    page.insert_text(fitz.Point(380, 290), "5000.00", fontsize=10)
    page.insert_text(fitz.Point(460, 290), "5000.00", fontsize=10)
    
    page.insert_text(fitz.Point(50, 310), "Database Backup Automation", fontsize=10)
    page.insert_text(fitz.Point(320, 310), "1.00", fontsize=10)
    page.insert_text(fitz.Point(380, 310), "2500.00", fontsize=10)
    page.insert_text(fitz.Point(460, 310), "2500.00", fontsize=10)
    
    # Line divider
    page.insert_text(fitz.Point(50, 330), "-----------------------------------------------------------------------------------------", fontsize=10)
    
    # Totals
    page.insert_text(fitz.Point(350, 360), "Subtotal:", fontsize=10)
    page.insert_text(fitz.Point(460, 360), "37500.00", fontsize=10)
    
    page.insert_text(fitz.Point(350, 380), "GST (18%):", fontsize=10)
    page.insert_text(fitz.Point(460, 380), "6750.00", fontsize=10)
    
    page.insert_text(fitz.Point(350, 400), "Grand Total:", fontsize=10)
    page.insert_text(fitz.Point(460, 400), "44250.00", fontsize=10)
    
    # Payment terms
    page.insert_text(fitz.Point(50, 450), "Payment Terms: Net 15 days", fontsize=10)
    
    # Save PDF
    pdf_path = BASE_DIR / "outputs" / "mock_invoice.pdf"
    doc.save(str(pdf_path))
    
    # Render PDF to PNG (dpi=300)
    pix = page.get_pixmap(dpi=300)
    png_path = BASE_DIR / "outputs" / "mock_invoice.png"
    pix.save(str(png_path))
    
    print(f"Mock invoice generated at:")
    print(f" - PDF: {pdf_path}")
    print(f" - PNG: {png_path}")
    return pdf_path, png_path

def run_tests():
    pdf_path, png_path = create_mock_invoice()
    
    print("\n--- Running PDF parsing test ---")
    with open(pdf_path, "rb") as f:
        pdf_bytes = f.read()
    
    pdf_result = parse_invoice_data(pdf_bytes, "pdf")
    print(json.dumps(pdf_result, indent=2))
    
    print("\n--- Running PNG parsing test ---")
    with open(png_path, "rb") as f:
        png_bytes = f.read()
        
    png_result = parse_invoice_data(png_bytes, "png")
    print(json.dumps(png_result, indent=2))
    
    # Simple assertions
    assert pdf_result["vendor_name"] == "Pingle-Dugar", "Failed: Vendor name mismatch"
    assert pdf_result["invoice_number"] == "INV-100234", "Failed: Invoice number mismatch"
    assert pdf_result["gst_number"] == "13DERPK5425A1Z5", "Failed: GST number mismatch"
    assert pdf_result["invoice_amount"] == 44250.0, "Failed: Invoice amount mismatch"
    assert len(pdf_result["line_items"]) >= 3, "Failed: Line items count mismatch"
    
    print("\nAll assertions passed successfully!")

if __name__ == "__main__":
    run_tests()
