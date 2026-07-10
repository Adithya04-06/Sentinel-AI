import sys
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
import json

# Add ai/api to path so we can import modules
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

from fastapi.testclient import TestClient
from ai.api.main import app

class TestAnalyzeUnit(unittest.TestCase):

    @patch("ai.api.routes.parse_invoice_data")
    @patch("ai.api.routes.validate_invoice_data")
    @patch("ai.api.routes.predict_invoice")
    @patch("ai.api.routes.generate_executive_summary")
    @patch("ai.api.routes.generate_investigation_report")
    @patch("ai.api.routes.generate_pdf_report")
    def test_analyze_success_registered_vendor(self, mock_pdf, mock_investigation, mock_summary, mock_predict, mock_validate, mock_ocr):
        # 1. Mock OCR output matching a registered vendor
        mock_ocr.return_value = {
            "vendor_name": "Pingle-Dugar",
            "invoice_number": "INV-100234",
            "invoice_date": "2026-07-09",
            "gst_number": "13DERPK5425A1Z5",
            "invoice_amount": 900000.0,
            "line_items": [{"description": "Cloud Servers", "quantity": 1.0, "unit_price": 900000.0, "amount": 900000.0}],
            "payment_terms": "Payment via NEFT Net 15 days",
            "confidence_score": 0.98,
            "ocr_quality_warning": False,
            "missing_fields": []
        }
        
        # 2. Mock Validation engine output
        mock_validate.return_value = {
            "validation_status": "Passed",
            "vendor_exists": True,
            "duplicate_invoice": False,
            "gst_valid": True,
            "invoice_date_valid": True,
            "amount_consistent": True,
            "missing_fields": [],
            "feature_vector": {
                "vendor_exists": 1,
                "duplicate_invoice": 0,
                "gst_valid": 1,
                "amount_consistent": 1,
                "invoice_age_days": 1,
                "invoice_amount": 900000.0,
                "number_of_line_items": 1,
                "ocr_confidence": 0.98,
                "missing_field_count": 0
            },
            "validation_flags": []
        }
        
        # 3. Mock Prediction engine output
        mock_predict.return_value = {
            "prediction": "Legitimate",
            "risk_score": 10.0,
            "risk_level": "LOW",
            "flags": []
        }
        
        # 4. Mock Summarizer output
        mock_summary.return_value = "Overview: invoice INV-100234 from Pingle-Dugar is verified."
        
        # 5. Mock Investigation output
        mock_investigation.return_value = {
            "executive_summary": "Summary details",
            "detected_anomalies": [],
            "risk_analysis": "Low risk profile",
            "possible_causes": "None",
            "recommended_action": "Approve Payment",
            "audit_notes": "All checks passed.",
            "severity": "LOW"
        }
        
        # 6. Mock PDF Generator output
        mock_pdf.return_value = "http://127.0.0.1:8001/reports/report_mock.pdf"

        client = TestClient(app)
        files = {"file": ("mock_invoice.pdf", b"dummy pdf content", "application/pdf")}
        response = client.post("/analyze", files=files)

        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Assert structure
        self.assertIn("ocr_result", data)
        self.assertIn("validation_result", data)
        self.assertIn("prediction_result", data)
        self.assertIn("executive_summary", data)
        self.assertIn("investigation", data)
        self.assertIn("pdf_report_url", data)
        
        # Verify feature mapping called predict_invoice with correct inputs
        mock_predict.assert_called_once()
        pred_args = mock_predict.call_args[0][0]
        # Pingle-Dugar is Cloud industry in vendor master CSV, with rating 4.75, age 2192 days
        self.assertEqual(pred_args.vendor_type, "Trusted")
        self.assertEqual(pred_args.industry, "Cloud")
        self.assertEqual(pred_args.vendor_rating, 4.75)
        self.assertEqual(pred_args.vendor_age_days, 2192)
        # 900000.0 total amount, master avg is 900000.0 -> amount_deviation is 0.0%
        self.assertEqual(pred_args.amount_deviation, 0.0)
        self.assertEqual(pred_args.payment_method, "NEFT")
        
        # Verify response matches mocked values
        self.assertEqual(data["executive_summary"]["summary"], "Overview: invoice INV-100234 from Pingle-Dugar is verified.")
        self.assertEqual(data["pdf_report_url"], "http://127.0.0.1:8001/reports/report_mock.pdf")

    @patch("ai.api.routes.parse_invoice_data")
    @patch("ai.api.routes.validate_invoice_data")
    @patch("ai.api.routes.predict_invoice")
    @patch("ai.api.routes.generate_executive_summary")
    @patch("ai.api.routes.generate_investigation_report")
    @patch("ai.api.routes.generate_pdf_report")
    def test_analyze_success_ghost_vendor(self, mock_pdf, mock_investigation, mock_summary, mock_predict, mock_validate, mock_ocr):
        # OCR output of a ghost vendor (not in CSV registry)
        mock_ocr.return_value = {
            "vendor_name": "Ghost Inc",
            "invoice_number": "INV-99999",
            "invoice_date": "2026-07-09",
            "gst_number": "13DEAAA1111A1Z5",
            "invoice_amount": 50000.0,
            "line_items": [],
            "payment_terms": "Cheque payment",
            "confidence_score": 0.85,
            "ocr_quality_warning": False,
            "missing_fields": []
        }
        mock_validate.return_value = {
            "validation_status": "Failed",
            "vendor_exists": False,
            "duplicate_invoice": False,
            "gst_valid": False,
            "invoice_date_valid": True,
            "amount_consistent": True,
            "missing_fields": [],
            "feature_vector": {
                "vendor_exists": 0,
                "duplicate_invoice": 0,
                "gst_valid": 0,
                "amount_consistent": 1,
                "invoice_age_days": 10,
                "invoice_amount": 50000.0,
                "number_of_line_items": 0,
                "ocr_confidence": 0.85,
                "missing_field_count": 0
            },
            "validation_flags": ["Vendor not found in master database", "GST Validation Failed"]
        }
        mock_predict.return_value = {
            "prediction": "Fraud",
            "risk_score": 85.0,
            "risk_level": "HIGH",
            "flags": ["Ghost Vendor"]
        }
        mock_summary.return_value = "Overview: warning."
        mock_investigation.return_value = {
            "executive_summary": "Warning, ghost vendor detected.",
            "detected_anomalies": ["Vendor not found in master database", "GST Validation Failed"],
            "risk_analysis": "High risk profile because vendor was not found in the master registry.",
            "possible_causes": "Unknown vendor registering for payment.",
            "recommended_action": "Hold Payment & Verify Vendor",
            "audit_notes": "Audit required.",
            "severity": "HIGH"
        }
        mock_pdf.return_value = "http://127.0.0.1:8001/reports/report_mock.pdf"


        client = TestClient(app)
        files = {"file": ("mock_invoice.png", b"dummy image", "image/png")}
        response = client.post("/analyze", files=files)

        self.assertEqual(response.status_code, 200)
        mock_predict.assert_called_once()
        pred_args = mock_predict.call_args[0][0]
        # Should fallback to Suspicious and standard ratings
        self.assertEqual(pred_args.vendor_type, "Suspicious")
        self.assertEqual(pred_args.industry, "Office Supplies")
        self.assertEqual(pred_args.vendor_rating, 1.5)
        self.assertEqual(pred_args.vendor_age_days, 0)
        self.assertEqual(pred_args.amount_deviation, 40.0)
        self.assertEqual(pred_args.payment_method, "Cheque")

    def test_analyze_unsupported_file_format(self):
        client = TestClient(app)
        files = {"file": ("mock_invoice.txt", b"dummy txt", "text/plain")}
        response = client.post("/analyze", files=files)
        self.assertEqual(response.status_code, 400)
        self.assertIn("Only PDF, PNG, and JPG files are supported", response.json()["detail"])

    @patch("ai.api.routes.parse_invoice_data")
    def test_analyze_ocr_failure_handling(self, mock_ocr):
        mock_ocr.side_effect = Exception("System crash during OCR")
        client = TestClient(app)
        files = {"file": ("mock_invoice.jpg", b"dummy content", "image/jpeg")}
        response = client.post("/analyze", files=files)
        self.assertEqual(response.status_code, 500)
        self.assertIn("OCR Service error", response.json()["detail"])

if __name__ == "__main__":
    unittest.main()
