import json
from .gemini_service import call_gemini
# System prompt defining the role, constraints, and audit-friendly tone
SYSTEM_PROMPT = (
    "You are a Senior Financial Auditor working for a multinational enterprise.\n"
    "You analyze structured invoice validation reports.\n"
    "Never invent facts.\n"
    "Never change risk predictions.\n"
    "Never make fraud decisions.\n"
    "Only explain the supplied structured data.\n"
    "Your tone must be professional, concise and audit-friendly."
)

def generate_executive_summary(ocr_data: dict, validation_data: dict, ml_prediction: dict) -> str:
    """
    Constructs the prompt for the financial report analysis, enforces safety controls,
    and delegates execution to the reusable call_gemini API client.
    """
    # Validation checks
    if not ocr_data or not isinstance(ocr_data, dict):
        raise ValueError("Invalid OCR input data provided.")
    if not validation_data or not isinstance(validation_data, dict):
        raise ValueError("Invalid validation engine data provided.")
    if not ml_prediction or not isinstance(ml_prediction, dict):
        raise ValueError("Invalid ML prediction data provided.")
        
    # User prompt formatting
    user_prompt = f"""
Please generate an Executive Summary for the following invoice analysis report.

### Structured OCR Data:
{json.dumps(ocr_data, indent=2)}

### Validation Rules Engine Output:
{json.dumps(validation_data, indent=2)}

### ML Fraud Model Prediction:
{json.dumps(ml_prediction, indent=2)}

### Instructions:
Create a concise, professional executive summary suitable for finance executives. The summary must contain:
1. Invoice Overview (Invoice number, Vendor, Date, and Amount)
2. Risk Level (State risk level or fraud prediction from the inputs)
3. Why Flagged (Explain validation flags or rules failures. If all validations passed, confirm so)
4. Business Impact (Implications of approving/paying this invoice)
5. Recommended Action (Clear action to take: proceed with payment, hold for audit, or reject)
6. Confidence Explanation (Explanation of the OCR data confidence score)

Ensure you follow these constraints:
- NEVER invent facts (like items, names, or values not in the data).
- NEVER change the risk level or fraud classifications from the inputs.
- NEVER make autonomous fraud decisions; only explain what was predicted by the ML model and rules engine.
- Keep the response concise, professional, and audit-friendly.
"""

    return call_gemini(prompt=user_prompt, system_instruction=SYSTEM_PROMPT)
