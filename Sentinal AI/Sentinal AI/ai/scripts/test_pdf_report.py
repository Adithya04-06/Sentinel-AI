import sys
import unittest
import os
from pathlib import Path

# Add workspace root to path so we can import validation modules
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

import ai.api.pdf_report as pdf_report

class TestPDFReportGenerator(unittest.TestCase):

    def setUp(self):
        # Setup mock audit parameters
        self.ocr_result = {
            "vendor_name": "Pingle-Dugar",
            "invoice_number": "INV-100234",
            "invoice_date": "2026-07-09",
            "invoice_amount": 44250.0,
            "gst_number": "13DERPK5425A1Z5",
            "payment_terms": "Net 15 days",
            "confidence_score": 0.99,
            "line_items": [
                {"description": "Item A", "quantity": 1.0, "unit_price": 37500.0, "amount": 37500.0}
            ]
        }
        self.validation_result = {
            "validation_status": "Failed",
            "gst_valid": True,
            "duplicate_invoice": True,
            "vendor_exists": True,
            "invoice_date_valid": True,
            "amount_consistent": True,
            "validation_flags": ["Duplicate Invoice"]
        }
        self.prediction_result = {
            "prediction": "Fraudulent",
            "risk_score": 75.0,
            "risk_level": "HIGH"
        }
        self.executive_summary = "Mock narrative summary overview."
        self.investigation_report = {
            "severity": "HIGH",
            "detected_anomalies": ["Duplicate Invoice"],
            "risk_analysis": "Flagged due to duplicate checking.",
            "possible_causes": "System entry lag.",
            "recommended_action": "Hold Payment",
            "audit_notes": "None."
        }

    def test_pdf_generation_flow(self):
        # Generate the PDF
        url = pdf_report.generate_pdf_report(
            ocr=self.ocr_result,
            validation=self.validation_result,
            prediction=self.prediction_result,
            exec_summary={"summary": self.executive_summary},
            investigation=self.investigation_report
        )
        
        # Verify the returned report URL structure
        self.assertTrue(url.startswith("http://127.0.0.1:8000/reports/"))
        filename = url.split("/")[-1]
        
        # Verify file exists on disk
        file_path = pdf_report.REPORTS_DIR / filename
        self.assertTrue(file_path.exists())
        self.assertTrue(file_path.stat().st_size > 0)
        
        # Parse PDF using PyMuPDF to assert page count is EXACTLY 8 pages
        import fitz
        pdf_doc = fitz.open(str(file_path))
        self.assertEqual(pdf_doc.page_count, 8, f"Expected 8 pages, but got {pdf_doc.page_count}")
        pdf_doc.close()
        
        # Cleanup test file
        try:
            os.remove(file_path)
        except PermissionError:
            pass

if __name__ == "__main__":
    unittest.main()
