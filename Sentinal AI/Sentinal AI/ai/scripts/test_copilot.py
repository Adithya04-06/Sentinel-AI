import sys
import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path

# Add ai/api to path so we can import validation modules
SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

import ai.api.copilot as copilot

class TestCopilotService(unittest.TestCase):

    def setUp(self):
        # Clean memory storage before each test
        copilot.SESSION_MEMORY.clear()
        
        self.invoice_context = {
            "ocr_result": {
                "vendor_name": "Test Vendor LLC",
                "invoice_number": "INV-MOCK-999",
                "invoice_amount": 10000.0,
                "gst_number": "13DERPK5425A1Z5"
            },
            "validation_result": {
                "validation_status": "Failed",
                "validation_flags": ["Duplicate Invoice"]
            },
            "prediction_result": {
                "prediction": "Fraudulent",
                "risk_score": 92.5
            }
        }

    def test_input_validations(self):
        with self.assertRaises(ValueError):
            copilot.answer_copilot_question("", self.invoice_context)
        with self.assertRaises(ValueError):
            copilot.answer_copilot_question("How are you?", None)

    @patch("ai.api.copilot.call_gemini")
    def test_answer_copilot_question_success(self, mock_call):
        mock_call.return_value = "Answer to your question."
        
        ans = copilot.answer_copilot_question(
            question="Why was it flagged?", 
            invoice_context=self.invoice_context,
            session_id="session_1"
        )
        
        # Verify call arguments
        mock_call.assert_called_once()
        args, kwargs = mock_call.call_args
        self.assertIn("Test Vendor LLC", kwargs["prompt"])
        self.assertIn("INV-MOCK-999", kwargs["prompt"])
        self.assertIn("Duplicate Invoice", kwargs["prompt"])
        self.assertIn("Why was it flagged?", kwargs["prompt"])
        self.assertIn("Sentinel AI Copilot", kwargs["system_instruction"])
        
        self.assertEqual(ans, "Answer to your question.")
        
        # Verify memory updates
        history = copilot.SESSION_MEMORY["session_1"]
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0], ("User", "Why was it flagged?"))
        self.assertEqual(history[1], ("Assistant", "Answer to your question."))

    @patch("ai.api.copilot.call_gemini")
    def test_session_isolation(self, mock_call):
        mock_call.side_effect = ["Answer 1", "Answer 2"]
        
        # Ask in session 1
        copilot.answer_copilot_question("Q1", self.invoice_context, "session_1")
        
        # Ask in session 2
        copilot.answer_copilot_question("Q2", self.invoice_context, "session_2")
        
        # Verify history lists are separate
        self.assertEqual(len(copilot.SESSION_MEMORY["session_1"]), 2)
        self.assertEqual(copilot.SESSION_MEMORY["session_1"][0][1], "Q1")
        
        self.assertEqual(len(copilot.SESSION_MEMORY["session_2"]), 2)
        self.assertEqual(copilot.SESSION_MEMORY["session_2"][0][1], "Q2")

    @patch("ai.api.copilot.call_gemini")
    def test_conversation_context_flow(self, mock_call):
        mock_call.side_effect = ["First answer.", "Second answer."]
        
        # First turn
        copilot.answer_copilot_question("First Q", self.invoice_context, "session_flow")
        
        # Second turn (must include previous turn context in the prompt!)
        copilot.answer_copilot_question("Second Q", self.invoice_context, "session_flow")
        
        self.assertEqual(mock_call.call_count, 2)
        # Check prompt of the second call
        second_call_kwargs = mock_call.call_args_list[1][1]
        prompt = second_call_kwargs["prompt"]
        self.assertIn("User: First Q", prompt)
        self.assertIn("Assistant: First answer.", prompt)
        self.assertIn("User: Second Q", prompt)

    @patch("ai.api.copilot.call_gemini")
    def test_memory_pruning(self, mock_call):
        mock_call.return_value = "Mock response"
        
        # Ask 12 questions (which represents 24 items in history list)
        for i in range(12):
            copilot.answer_copilot_question(f"Q{i}", self.invoice_context, "session_prune")
            
        history = copilot.SESSION_MEMORY["session_prune"]
        # History cap is MAX_HISTORY_TURNS = 10, meaning at most 20 elements (10 turns of user + assistant)
        self.assertEqual(len(history), 20)
        self.assertEqual(history[0], ("User", "Q2")) # index 0 should represent turn 2, since turns 0 and 1 got pruned!

if __name__ == "__main__":
    unittest.main()
