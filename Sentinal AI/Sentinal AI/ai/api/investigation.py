import json
from .gemini_service import call_gemini
# System prompt defining the role, constraints, and audit-friendly tone for fraud investigation
SYSTEM_PROMPT = (
    "You are a Senior Financial Fraud Investigator working for a multinational enterprise.\n"
    "You receive structured invoice validation reports.\n"
    "Never invent facts.\n"
    "Never modify ML predictions.\n"
    "Never generate imaginary vendors.\n"
    "Never fabricate missing information.\n"
    "Only explain supplied structured data.\n"
    "Write concise audit-friendly reports."
)

def generate_investigation_report(ocr_data: dict, validation_data: dict, prediction_data: dict) -> dict:
    """
    Sends compiled structured invoice information to Gemini, forces JSON output formatting,
    parses the JSON response, and normalizes values to match the standard Investigation Pydantic schema.
    """
    # 1. Input validations
    if not ocr_data or not isinstance(ocr_data, dict):
        raise ValueError("Invalid OCR input data provided.")
    if not validation_data or not isinstance(validation_data, dict):
        raise ValueError("Invalid validation engine data provided.")
    if not prediction_data or not isinstance(prediction_data, dict):
        raise ValueError("Invalid ML prediction data provided.")
        
    # 2. Formulate audit compilation prompt
    user_prompt = f"""
Please generate an Investigation Report in structured JSON format based on the invoice report inputs.

### Structured OCR Data:
{json.dumps(ocr_data, indent=2)}

### Validation Rules Engine Output:
{json.dumps(validation_data, indent=2)}

### ML Fraud Model Prediction:
{json.dumps(prediction_data, indent=2)}

### JSON Schema Output Specification:
You must output a JSON object containing EXACTLY the following keys (do not wrap the output in markdown code fence blocks, just output the raw JSON text):
{{
    "executive_summary": "Concise overview of the invoice, vendor, and general status.",
    "detected_anomalies": [
        "List of specific anomalies found. This list MUST strictly contain only the strings present in the 'validation_flags' list of the Validation Rules Engine Output. If validation_flags is empty, this list must be empty []."
    ],
    "risk_analysis": "Detailed explanation of why the invoice received its current risk classification and ML prediction score.",
    "possible_causes": "Explanation of potential causes (e.g., duplicate submission, human error, ghost vendor, abnormal behavior).",
    "recommended_action": "Clear financial auditing recommendation (e.g., Approve Payment, Manual Review, Vendor Verification, Reject Invoice).",
    "audit_notes": "Senior auditor notes and audit trail observations.",
    "severity": "LOW or MEDIUM or HIGH (must be exactly one of these strings, matching the risk level of the prediction and validation inputs)"
}}

Ensure you adhere strictly to these constraints:
- NEVER invent facts (like items, names, or values not in the data).
- NEVER alter ML predictions or risk scores.
- Do not list any anomalies in 'detected_anomalies' that are not in the rules engine 'validation_flags' list. If validation_flags is empty, set detected_anomalies to [].
- Keep the response concise, professional, and audit-friendly.
"""

    # 3. Request structural JSON output from Gemini
    response_text = call_gemini(
        prompt=user_prompt, 
        system_instruction=SYSTEM_PROMPT, 
        response_mime_type="application/json"
    )
    
    # 4. Parse JSON with safe fallbacks
    try:
        report_data = json.loads(response_text)
    except Exception as e:
        print(f"Failed to parse Gemini JSON output: {e}. Raw response content: {response_text}")
        
        # Build safe fallback using known values from inputs
        vendor = ocr_data.get("vendor_name", "Unknown Vendor")
        inv_no = ocr_data.get("invoice_number", "Unknown Invoice")
        status = prediction_data.get("prediction", "Unknown")
        risk_level = prediction_data.get("risk_level", "MEDIUM")
        
        severity = str(risk_level).upper()
        if severity not in ["LOW", "MEDIUM", "HIGH"]:
            severity = "MEDIUM"
            
        report_data = {
            "executive_summary": f"Investigation report for invoice {inv_no} submitted by {vendor}. ML model prediction is {status}.",
            "detected_anomalies": validation_data.get("validation_flags", []),
            "risk_analysis": f"The invoice was classified as {status} (Risk Level: {risk_level}) by the model.",
            "possible_causes": "System error or abnormal validation metrics require inspection.",
            "recommended_action": "Manual Review" if severity != "LOW" else "Approve Payment",
            "audit_notes": "Safe fallback generated due to LLM response formatting anomalies.",
            "severity": severity
        }
        
    # 5. Type and field normalization to match target Pydantic schemas exactly
    standard_keys = [
        "executive_summary", "detected_anomalies", "risk_analysis", 
        "possible_causes", "recommended_action", "audit_notes", "severity"
    ]
    
    final_report = {}
    for key in standard_keys:
        if key == "detected_anomalies":
            final_report[key] = report_data.get(key, [])
            if not isinstance(final_report[key], list):
                final_report[key] = [str(final_report[key])]
        elif key == "severity":
            sev = str(report_data.get(key, "MEDIUM")).upper()
            if sev not in ["LOW", "MEDIUM", "HIGH"]:
                sev = "MEDIUM"
            final_report[key] = sev
        else:
            final_report[key] = str(report_data.get(key, ""))
            
    return final_report
