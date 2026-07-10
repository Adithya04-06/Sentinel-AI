import sys
import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
import json

# Add ai/api to path so we can import validation modules
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

import ai.api.report_summarizer as report_summarizer

class TestReportSummarizer(unittest.TestCase):

    def setUp(self):
        # Create a list of mock processed invoices for testing metrics
        self.mock_invoices = [
            {
                "ocr_result": {"vendor_name": "ABC Tech", "invoice_number": "INV-001", "invoice_amount": 1000.0},
                "validation_result": {"duplicate_invoice": False, "vendor_exists": True, "validation_flags": []},
                "prediction_result": {"prediction": "Legitimate", "risk_level": "LOW"}
            },
            {
                "ocr_result": {"vendor_name": "ABC Tech", "invoice_number": "INV-002", "invoice_amount": 2000.0},
                "validation_result": {"duplicate_invoice": True, "vendor_exists": True, "validation_flags": ["Duplicate Invoice"]},
                "prediction_result": {"prediction": "Fraudulent", "risk_level": "HIGH"}
            },
            {
                "ocr_result": {"vendor_name": "XYZ Corp", "invoice_number": "INV-003", "invoice_amount": 3000.0},
                "validation_result": {"duplicate_invoice": False, "vendor_exists": False, "validation_flags": ["Vendor not found"]},
                "prediction_result": {"prediction": "Fraudulent", "risk_level": "HIGH"}
            },
            {
                "ocr_result": {"vendor_name": "XYZ Corp", "invoice_number": "INV-004", "invoice_amount": 4000.0},
                "validation_result": {"duplicate_invoice": False, "vendor_exists": True, "validation_flags": []},
                "prediction_result": {"prediction": "Legitimate", "risk_level": "MEDIUM"}
            }
        ]

    def test_calculate_report_stats(self):
        stats = report_summarizer.calculate_report_stats(self.mock_invoices)
        self.assertEqual(stats["total_invoices"], 4)
        self.assertEqual(stats["fraud_detected"], 2)
        self.assertEqual(stats["duplicate_invoices"], 1)
        self.assertEqual(stats["ghost_vendor_cases"], 1)
        self.assertEqual(stats["high_risk"], 2)
        self.assertEqual(stats["medium_risk"], 1)
        self.assertEqual(stats["low_risk"], 1)
        self.assertIn(stats["most_suspicious_vendor"], ["XYZ Corp", "ABC Tech"])
        self.assertEqual(stats["overall_risk"], "HIGH")

    def test_input_validations(self):
        with self.assertRaises(ValueError):
            report_summarizer.generate_report_summary("not-a-list")

    @patch("ai.api.report_summarizer.call_gemini")
    def test_generate_report_summary_success(self, mock_call):
        # Configure mock output as a string containing valid JSON
        mock_report = {
            "summary": {
                "total_invoices": 4,
                "fraud_detected": 2,
                "duplicate_invoices": 1,
                "ghost_vendor_cases": 1,
                "high_risk": 2,
                "medium_risk": 1,
                "low_risk": 1,
                "most_suspicious_vendor": "XYZ Corp",
                "overall_risk": "HIGH",
                "executive_summary": "Overall good report.",
                "key_insights": ["Insight 1"],
                "recommendations": ["Recommendation 1"]
            }
        }
        mock_call.return_value = json.dumps(mock_report)
        
        res = report_summarizer.generate_report_summary(self.mock_invoices)
        
        # Verify call arguments
        mock_call.assert_called_once()
        args, kwargs = mock_call.call_args
        self.assertEqual(kwargs["response_mime_type"], "application/json")
        self.assertIn("Total Invoices Processed: 4", kwargs["prompt"])
        self.assertIn("Chief Financial Audit Officer", kwargs["system_instruction"])
        
        # Verify returned JSON content and overrides
        summary = res["summary"]
        self.assertEqual(summary["total_invoices"], 4)
        self.assertEqual(summary["executive_summary"], "Overall good report.")
        self.assertEqual(summary["key_insights"], ["Insight 1"])
        self.assertEqual(summary["recommendations"], ["Recommendation 1"])

    @patch("ai.api.report_summarizer.call_gemini")
    def test_generate_report_summary_fallback(self, mock_call):
        # Configure mock to return malformed string (not valid JSON)
        mock_call.return_value = "Malformed non-JSON output paragraph from LLM."
        
        # Call should parse and recover safely via fallback
        res = report_summarizer.generate_report_summary(self.mock_invoices)
        
        summary = res["summary"]
        self.assertEqual(summary["total_invoices"], 4)
        self.assertEqual(summary["fraud_detected"], 2)
        self.assertIn("Audit summary report of 4", summary["executive_summary"])
        self.assertEqual(len(summary["key_insights"]), 3)
        self.assertEqual(len(summary["recommendations"]), 3)

if __name__ == "__main__":
    unittest.main()
