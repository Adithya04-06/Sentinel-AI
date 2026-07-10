import sys
import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
import json

# Add workspace root to path so we can import validation modules
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

import ai.api.investigation as investigation

class TestInvestigationService(unittest.TestCase):

    def setUp(self):
        # Mock invoice details
        self.ocr_data = {
            "vendor_name": "Acme Corp",
            "invoice_number": "INV-88899",
            "invoice_date": "2026-07-09",
            "invoice_amount": 1250.0,
            "line_items": []
        }
        self.validation_data = {
            "validation_status": "Failed",
            "validation_flags": ["Duplicate Invoice", "GST Validation Failed"]
        }
        self.prediction_data = {
            "prediction": "Fraudulent",
            "risk_score": 85.0,
            "risk_level": "HIGH"
        }

    def test_input_validations(self):
        with self.assertRaises(ValueError):
            investigation.generate_investigation_report(None, self.validation_data, self.prediction_data)
        with self.assertRaises(ValueError):
            investigation.generate_investigation_report(self.ocr_data, "invalid", self.prediction_data)
        with self.assertRaises(ValueError):
            investigation.generate_investigation_report(self.ocr_data, self.validation_data, [])

    @patch("ai.api.investigation.call_gemini")
    def test_generate_report_success(self, mock_call):
        # Configure mock output as a string containing valid JSON
        mock_report = {
            "executive_summary": "Summary of audit.",
            "detected_anomalies": ["Duplicate Invoice"],
            "risk_analysis": "High fraud probability.",
            "possible_causes": "Duplicate submission error.",
            "recommended_action": "Reject Invoice",
            "audit_notes": "No comments.",
            "severity": "HIGH"
        }
        mock_call.return_value = json.dumps(mock_report)
        
        res = investigation.generate_investigation_report(
            self.ocr_data, 
            self.validation_data, 
            self.prediction_data
        )
        
        # Verify call arguments
        mock_call.assert_called_once()
        args, kwargs = mock_call.call_args
        self.assertEqual(kwargs["response_mime_type"], "application/json")
        self.assertIn("Acme Corp", kwargs["prompt"])
        self.assertIn("INV-88899", kwargs["prompt"])
        self.assertIn("Duplicate Invoice", kwargs["prompt"])
        self.assertIn("Fraudulent", kwargs["prompt"])
        self.assertIn("Senior Financial Fraud Investigator", kwargs["system_instruction"])
        
        # Verify returned schema structure
        self.assertEqual(res["executive_summary"], "Summary of audit.")
        self.assertEqual(res["detected_anomalies"], ["Duplicate Invoice"])
        self.assertEqual(res["risk_analysis"], "High fraud probability.")
        self.assertEqual(res["possible_causes"], "Duplicate submission error.")
        self.assertEqual(res["recommended_action"], "Reject Invoice")
        self.assertEqual(res["audit_notes"], "No comments.")
        self.assertEqual(res["severity"], "HIGH")

    @patch("ai.api.investigation.call_gemini")
    def test_generate_report_invalid_json_fallback(self, mock_call):
        # Configure mock to return malformed string (not valid JSON)
        mock_call.return_value = "This is not JSON text, this is a plain paragraph."
        
        # Call should not raise an error, but recover via fallback logic!
        res = investigation.generate_investigation_report(
            self.ocr_data, 
            self.validation_data, 
            self.prediction_data
        )
        
        # Check fallback values
        self.assertIn("INV-88899", res["executive_summary"])
        self.assertIn("Acme Corp", res["executive_summary"])
        self.assertEqual(res["severity"], "HIGH")
        self.assertEqual(res["detected_anomalies"], ["Duplicate Invoice", "GST Validation Failed"])
        self.assertIn("Safe fallback", res["audit_notes"])

    @patch("ai.api.investigation.call_gemini")
    def test_generate_report_normalize_severity(self, mock_call):
        mock_report = {
            "executive_summary": "Summary.",
            "detected_anomalies": [],
            "risk_analysis": "Low risk.",
            "possible_causes": "None.",
            "recommended_action": "Approve.",
            "audit_notes": "None.",
            "severity": "invalid_severity_value"  # will be normalized to MEDIUM
        }
        mock_call.return_value = json.dumps(mock_report)
        
        res = investigation.generate_investigation_report(
            self.ocr_data, 
            self.validation_data, 
            self.prediction_data
        )
        self.assertEqual(res["severity"], "MEDIUM")

if __name__ == "__main__":
    unittest.main()
