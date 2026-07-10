import sys
import os
import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
import requests

# Add workspace root to path so we can import validation modules
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

import ai.api.gemini_service as gemini_service
import ai.api.executive_summary as executive_summary

class TestGeminiService(unittest.TestCase):

    @patch("ai.api.gemini_service.requests.post")
    def test_call_gemini_success(self, mock_post):
        # Configure mock response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {"text": "Mock summary text."}
                        ]
                    }
                }
            ]
        }
        mock_post.return_value = mock_response
        
        # Override environment variables for test stability
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test_api_key"}):
            res = gemini_service.call_gemini(
                prompt="Hello", 
                system_instruction="Instruction"
            )
            self.assertEqual(res, "Mock summary text.")
            
        # Assert parameters sent to POST
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        self.assertIn("generateContent", args[0])
        self.assertEqual(kwargs["json"]["contents"][0]["parts"][0]["text"], "Hello")
        self.assertEqual(kwargs["json"]["systemInstruction"]["parts"][0]["text"], "Instruction")

    @patch("ai.api.gemini_service.requests.post")
    @patch("ai.api.gemini_service.time.sleep")  # mock sleep to avoid running slow
    def test_call_gemini_retry_success(self, mock_sleep, mock_post):
        # Configure mock to raise requests.Timeout twice, then succeed on 3rd attempt
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "candidates": [{"content": {"parts": [{"text": "Succeeded after retries."}]}}]
        }
        
        # Side effect: two failures, then success
        mock_post.side_effect = [
            requests.Timeout("Connection timed out"),
            requests.HTTPError("503 Service Unavailable"),
            mock_response
        ]
        
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test_api_key"}):
            res = gemini_service.call_gemini(prompt="Retry Test")
            self.assertEqual(res, "Succeeded after retries.")
            
        self.assertEqual(mock_post.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)

    @patch("ai.api.gemini_service.requests.post")
    @patch("ai.api.gemini_service.time.sleep")
    def test_call_gemini_exhaust_retries(self, mock_sleep, mock_post):
        # Configure mock to always fail
        mock_post.side_effect = requests.Timeout("Timeout error")
        
        with patch.dict(os.environ, {"GEMINI_API_KEY": "test_api_key"}):
            with self.assertRaises(RuntimeError) as context:
                gemini_service.call_gemini(prompt="Fail Test")
                
            self.assertIn("Gemini API unavailable after 3 attempts", str(context.exception))
            
        self.assertEqual(mock_post.call_count, 3)

    def test_executive_summary_prompt_construction(self):
        # Mock inputs
        ocr_data = {
            "vendor_name": "Test Vendor",
            "invoice_number": "INV-111",
            "invoice_date": "2026-07-09",
            "invoice_amount": 1000.0,
            "line_items": []
        }
        validation_data = {
            "validation_status": "Passed",
            "validation_flags": []
        }
        ml_prediction = {
            "prediction": "Legitimate",
            "risk_score": 10.0
        }
        
        # Test input type validation
        with self.assertRaises(ValueError):
            executive_summary.generate_executive_summary(None, validation_data, ml_prediction)
        with self.assertRaises(ValueError):
            executive_summary.generate_executive_summary(ocr_data, "invalid", ml_prediction)
            
        # Test calling the generation prompt formatting
        with patch("ai.api.executive_summary.call_gemini") as mock_call:
            mock_call.return_value = "Prompt compiled."
            res = executive_summary.generate_executive_summary(ocr_data, validation_data, ml_prediction)
            self.assertEqual(res, "Prompt compiled.")
            
            # Assert prompt contains critical invoice details
            args, kwargs = mock_call.call_args
            prompt = kwargs["prompt"]
            self.assertIn("Test Vendor", prompt)
            self.assertIn("INV-111", prompt)
            self.assertIn("1000.0", prompt)
            self.assertIn("Legitimate", prompt)
            
            # Assert correct system prompt
            system_instruction = kwargs["system_instruction"]
            self.assertIn("Senior Financial Auditor", system_instruction)
            self.assertIn("Never invent facts", system_instruction)

if __name__ == "__main__":
    unittest.main()
