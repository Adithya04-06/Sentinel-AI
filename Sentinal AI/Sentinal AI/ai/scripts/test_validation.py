import sys
import os
import unittest
import sqlite3
import datetime
from pathlib import Path

# Add workspace root to path so we can import validation modules
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

import ai.api.validation as validation

class TestValidationEngine(unittest.TestCase):

    def setUp(self):
        # Override database path for testing to avoid polluting actual DB
        self.test_db = BASE_DIR / "data" / "invoices_test.db"
        validation.DB_PATH = self.test_db
        # Clean up database if it exists
        if self.test_db.exists():
            os.remove(self.test_db)
        validation.init_db()

    def tearDown(self):
        if self.test_db.exists():
            try:
                os.remove(self.test_db)
            except PermissionError:
                pass

    def test_gst_validation(self):
        # Valid GSTIN formats
        valid_gst = "13DERPK5425A1Z5"
        valid_gst_spaced = "13 DERPK 5425 A1Z5"
        
        # Invalid formats
        invalid_gst_short = "13DERPK5425"
        invalid_gst_char = "13DERPK5425A1AZ"
        
        # Test valid
        res = validation.validate_invoice_data({"gst_number": valid_gst})
        self.assertTrue(res["gst_valid"])
        self.assertNotIn("GST Validation Failed", res["validation_flags"])
        
        res = validation.validate_invoice_data({"gst_number": valid_gst_spaced})
        self.assertTrue(res["gst_valid"])
        self.assertNotIn("GST Validation Failed", res["validation_flags"])
        
        # Test invalid
        res = validation.validate_invoice_data({"gst_number": invalid_gst_short})
        self.assertFalse(res["gst_valid"])
        self.assertIn("GST Validation Failed", res["validation_flags"])
        
        res = validation.validate_invoice_data({"gst_number": invalid_gst_char})
        self.assertFalse(res["gst_valid"])
        self.assertIn("GST Validation Failed", res["validation_flags"])

    def test_duplicate_detection(self):
        inv_no = "INV-TEST-001"
        
        # Initially not duplicate
        self.assertFalse(validation.is_duplicate(inv_no))
        res = validation.validate_invoice_data({"invoice_number": inv_no})
        self.assertFalse(res["duplicate_invoice"])
        self.assertNotIn("Duplicate Invoice", res["validation_flags"])
        
        # Store it
        validation.store_invoice_number(inv_no)
        
        # Now duplicate
        self.assertTrue(validation.is_duplicate(inv_no))
        res = validation.validate_invoice_data({"invoice_number": inv_no})
        self.assertTrue(res["duplicate_invoice"])
        self.assertIn("Duplicate Invoice", res["validation_flags"])

    def test_vendor_validation(self):
        valid_vendor = "Pingle-Dugar"
        valid_vendor_suffix = "Pingle-Dugar Ltd"
        invalid_vendor = "NonExistent Vendor Corp"
        
        res = validation.validate_invoice_data({"vendor_name": valid_vendor})
        self.assertTrue(res["vendor_exists"])
        self.assertNotIn("Vendor not found in master database", res["validation_flags"])
        
        res = validation.validate_invoice_data({"vendor_name": valid_vendor_suffix})
        self.assertTrue(res["vendor_exists"])
        self.assertNotIn("Vendor not found in master database", res["validation_flags"])
        
        res = validation.validate_invoice_data({"vendor_name": invalid_vendor})
        self.assertFalse(res["vendor_exists"])
        self.assertIn("Vendor not found in master database", res["validation_flags"])

    def test_date_validation(self):
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        past_str = (datetime.date.today() - datetime.timedelta(days=10)).strftime("%Y-%m-%d")
        future_str = (datetime.date.today() + datetime.timedelta(days=2)).strftime("%Y-%m-%d")
        impossible_str = "1885-01-01"
        invalid_format_str = "not-a-date"
        
        # Today
        res = validation.validate_invoice_data({"invoice_date": today_str})
        self.assertTrue(res["invoice_date_valid"])
        self.assertNotIn("Invalid or future invoice date", res["validation_flags"])
        self.assertEqual(res["feature_vector"]["invoice_age_days"], 0)
        
        # Past
        res = validation.validate_invoice_data({"invoice_date": past_str})
        self.assertTrue(res["invoice_date_valid"])
        self.assertNotIn("Invalid or future invoice date", res["validation_flags"])
        self.assertEqual(res["feature_vector"]["invoice_age_days"], 10)
        
        # Future
        res = validation.validate_invoice_data({"invoice_date": future_str})
        self.assertFalse(res["invoice_date_valid"])
        self.assertIn("Invalid or future invoice date", res["validation_flags"])
        
        # Impossible (year < 1990)
        res = validation.validate_invoice_data({"invoice_date": impossible_str})
        self.assertFalse(res["invoice_date_valid"])
        self.assertIn("Invalid or future invoice date", res["validation_flags"])
        
        # Invalid format
        res = validation.validate_invoice_data({"invoice_date": invalid_format_str})
        self.assertFalse(res["invoice_date_valid"])
        self.assertIn("Invalid or future invoice date", res["validation_flags"])

    def test_amount_validation(self):
        # 1. Negative or zero amount
        res = validation.validate_invoice_data({"invoice_amount": 0})
        self.assertFalse(res["amount_consistent"])
        self.assertIn("Invoice Amount is zero or negative", res["validation_flags"])
        
        # 2. Consistent amounts without line items (automatically consistent)
        res = validation.validate_invoice_data({"invoice_amount": 100.0, "line_items": []})
        self.assertTrue(res["amount_consistent"])
        
        # 3. Exact matching line items
        res = validation.validate_invoice_data({
            "invoice_amount": 350.0,
            "line_items": [
                {"description": "Item 1", "amount": 150.0},
                {"description": "Item 2", "amount": 200.0}
            ]
        })
        self.assertTrue(res["amount_consistent"])
        self.assertNotIn("Invoice Amount is inconsistent with line items", res["validation_flags"])
        
        # 4. Tax matching (subtotal + 18% GST)
        res = validation.validate_invoice_data({
            "invoice_amount": 118.0,
            "line_items": [
                {"description": "Item 1", "amount": 100.0}
            ]
        })
        self.assertTrue(res["amount_consistent"])
        self.assertNotIn("Invoice Amount is inconsistent with line items", res["validation_flags"])
        
        # 5. Inconsistent amounts
        res = validation.validate_invoice_data({
            "invoice_amount": 500.0,
            "line_items": [
                {"description": "Item 1", "amount": 100.0}
            ]
        })
        self.assertFalse(res["amount_consistent"])
        self.assertIn("Invoice Amount is inconsistent with line items", res["validation_flags"])

    def test_missing_fields_validation(self):
        # Missing all mandatory fields
        res = validation.validate_invoice_data({})
        self.assertEqual(len(res["missing_fields"]), 5)
        self.assertIn("Missing mandatory fields", res["validation_flags"])
        self.assertEqual(res["feature_vector"]["missing_field_count"], 5)
        
        # Missing one
        res = validation.validate_invoice_data({
            "vendor_name": "Pingle-Dugar",
            "invoice_number": "INV-123",
            "invoice_date": "2026-07-09",
            "gst_number": "13DERPK5425A1Z5"
        })
        self.assertIn("Invoice Amount", res["missing_fields"])
        self.assertEqual(len(res["missing_fields"]), 1)
        self.assertEqual(res["feature_vector"]["missing_field_count"], 1)

    def test_ocr_confidence_validation(self):
        # Good confidence
        res = validation.validate_invoice_data({"confidence_score": 0.85})
        self.assertNotIn("Low OCR quality", res["validation_flags"])
        
        # Low confidence
        res = validation.validate_invoice_data({"confidence_score": 0.60})
        self.assertIn("Low OCR quality", res["validation_flags"])

    def test_feature_vector_structure(self):
        res = validation.validate_invoice_data({
            "vendor_name": "Pingle-Dugar",
            "invoice_number": "INV-100234",
            "invoice_date": "2026-07-09",
            "gst_number": "13DERPK5425A1Z5",
            "invoice_amount": 44250.0,
            "line_items": [
                {"description": "Item 1", "amount": 37500.0}
            ],
            "confidence_score": 0.99
        })
        
        fv = res["feature_vector"]
        self.assertEqual(fv["vendor_exists"], 1)
        self.assertEqual(fv["duplicate_invoice"], 0)
        self.assertEqual(fv["gst_valid"], 1)
        self.assertEqual(fv["amount_consistent"], 1) # matches 18% GST (37500 * 1.18 = 44250)
        self.assertEqual(fv["invoice_amount"], 44250.0)
        self.assertEqual(fv["number_of_line_items"], 1)
        self.assertEqual(fv["ocr_confidence"], 0.99)
        self.assertEqual(fv["missing_field_count"], 0)

if __name__ == "__main__":
    unittest.main()
