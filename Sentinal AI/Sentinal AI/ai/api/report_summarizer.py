import json
from .gemini_service import call_gemini

# System prompt defining the role, constraints, and audit-friendly tone for CFO reports
SYSTEM_PROMPT = (
    "You are the Chief Financial Audit Officer of a multinational company.\n"
    "Generate concise executive reports.\n"
    "Never fabricate statistics.\n"
    "Only summarize supplied structured data.\n"
    "Your audience is CFOs, Finance Managers and Internal Auditors.\n"
    "The report must be professional, concise and business-friendly."
)

def calculate_report_stats(invoices: list) -> dict:
    """
    Computes summary metrics recursively in Python to ensure 100% mathematical accuracy
    and avoid LLM math hallucinations.
    """
    total_invoices = len(invoices)
    fraud_detected = 0
    duplicate_invoices = 0
    ghost_vendor_cases = 0
    high_risk = 0
    medium_risk = 0
    low_risk = 0
    
    vendor_flag_scores = {}
    
    for item in invoices:
        ocr = item.get("ocr_result") or item.get("ocr_data") or {}
        val = item.get("validation_result") or item.get("validation_data") or {}
        ml = item.get("prediction_result") or item.get("ml_prediction") or {}
        
        vendor = ocr.get("vendor_name") or "Unknown"
        
        # Risk level mapping
        risk_level = str(ml.get("risk_level") or val.get("severity") or "LOW").upper()
        if risk_level == "HIGH" or ml.get("prediction") in ["Fraudulent", "Fraud"]:
            high_risk += 1
            fraud_detected += 1
            vendor_flag_scores[vendor] = vendor_flag_scores.get(vendor, 0) + 2
        elif risk_level == "MEDIUM":
            medium_risk += 1
            vendor_flag_scores[vendor] = vendor_flag_scores.get(vendor, 0) + 1
        else:
            low_risk += 1
            
        # Duplicates check
        if val.get("duplicate_invoice") is True or val.get("duplicate_invoice") == 1:
            duplicate_invoices += 1
            vendor_flag_scores[vendor] = vendor_flag_scores.get(vendor, 0) + 1
            
        # Ghost vendor check
        exists = val.get("vendor_exists")
        if exists is False or exists == 0:
            ghost_vendor_cases += 1
            vendor_flag_scores[vendor] = vendor_flag_scores.get(vendor, 0) + 1
            
    # Find most suspicious vendor based on flag weights
    most_suspicious_vendor = "None"
    if vendor_flag_scores:
        most_suspicious_vendor = max(vendor_flag_scores, key=vendor_flag_scores.get)
        if vendor_flag_scores[most_suspicious_vendor] == 0:
            most_suspicious_vendor = "None"
            
    # Compute overall risk level
    if total_invoices == 0:
        overall_risk = "LOW"
    elif high_risk > 0.1 * total_invoices or fraud_detected > 5:
        overall_risk = "HIGH"
    elif high_risk > 0 or medium_risk > 0.2 * total_invoices:
        overall_risk = "MEDIUM"
    else:
        overall_risk = "LOW"
        
    return {
        "total_invoices": total_invoices,
        "fraud_detected": fraud_detected,
        "duplicate_invoices": duplicate_invoices,
        "ghost_vendor_cases": ghost_vendor_cases,
        "high_risk": high_risk,
        "medium_risk": medium_risk,
        "low_risk": low_risk,
        "most_suspicious_vendor": most_suspicious_vendor,
        "overall_risk": overall_risk
    }

def generate_report_summary(invoices: list) -> dict:
    """
    Orchestrates executive report summaries by merging pre-calculated Python statistics
    with LLM-generated narrative insights and recommendations.
    """
    if not isinstance(invoices, list):
        raise ValueError("Input to report summarizer must be a list of invoices.")
        
    stats = calculate_report_stats(invoices)
    
    # Format sample invoices for context
    sample_details = []
    for item in invoices[:10]:
        ocr = item.get("ocr_result") or item.get("ocr_data") or {}
        val = item.get("validation_result") or item.get("validation_data") or {}
        ml = item.get("prediction_result") or item.get("ml_prediction") or {}
        
        vendor = ocr.get("vendor_name", "Unknown")
        inv_no = ocr.get("invoice_number", "Unknown")
        amount = ocr.get("invoice_amount", 0.0)
        risk = ml.get("risk_level") or "LOW"
        flags = val.get("validation_flags", [])
        
        sample_details.append(
            f"- Vendor: {vendor}, Invoice No: {inv_no}, Amount: {amount}, Risk: {risk}, Flags: {', '.join(flags) if flags else 'None'}"
        )
        
    user_prompt = f"""
Generate an executive Report Summary in structured JSON format.

### Pre-Calculated Audit Statistics (You must include these exact values):
- Total Invoices Processed: {stats['total_invoices']}
- Fraud Detected Cases: {stats['fraud_detected']}
- Duplicate Invoices: {stats['duplicate_invoices']}
- Ghost Vendor Cases: {stats['ghost_vendor_cases']}
- High Risk Invoices: {stats['high_risk']}
- Medium Risk Invoices: {stats['medium_risk']}
- Low Risk Invoices: {stats['low_risk']}
- Most Suspicious Vendor: {stats['most_suspicious_vendor']}
- Overall Risk Level: {stats['overall_risk']}

### Sample Audited Invoices Details:
{chr(10).join(sample_details)}

### JSON Schema Output Specification:
You must output a JSON object containing EXACTLY the following structure (do not wrap the output in markdown code blocks, just output the raw JSON text):
{{
    "summary": {{
        "total_invoices": {stats['total_invoices']},
        "fraud_detected": {stats['fraud_detected']},
        "duplicate_invoices": {stats['duplicate_invoices']},
        "ghost_vendor_cases": {stats['ghost_vendor_cases']},
        "high_risk": {stats['high_risk']},
        "medium_risk": {stats['medium_risk']},
        "low_risk": {stats['low_risk']},
        "most_suspicious_vendor": "{stats['most_suspicious_vendor']}",
        "overall_risk": "{stats['overall_risk']}",
        "executive_summary": "Concise executive text summarizing the overall stats, risk distribution, trends, validate errors, ghost vendors, duplicates, and financial business impact.",
        "key_insights": [
            "Insight 1 explaining fraud trends or common validation failures.",
            "Insight 2 explaining suspicious vendor metrics.",
            "Insight 3 explaining risk distribution and system accuracy."
        ],
        "recommendations": [
            "Recommendation 1 addressing the root causes.",
            "Recommendation 2 outlining recommended audit action.",
            "Recommendation 3 regarding policy changes for duplicate or ghost vendor submissions."
        ]
    }}
}}

Constraints:
- You must populate the numeric and string statistics keys with the exact pre-calculated values supplied above. Do not alter them.
- Keep the executive_summary, key_insights, and recommendations concise, professional, and business-friendly for internal auditors and the CFO.
- Do not create imaginary details not in the input details.
"""

    response_text = call_gemini(
        prompt=user_prompt, 
        system_instruction=SYSTEM_PROMPT, 
        response_mime_type="application/json"
    )
    
    # Safe JSON parsing with fallback values
    try:
        report_json = json.loads(response_text)
    except Exception as e:
        print(f"Failed to parse Gemini report summary JSON: {e}. Raw response: {response_text}")
        report_json = {
            "summary": {
                **stats,
                "executive_summary": f"Audit summary report of {stats['total_invoices']} processed invoices. A total of {stats['fraud_detected']} fraud cases, {stats['duplicate_invoices']} duplicate invoices, and {stats['ghost_vendor_cases']} ghost vendor cases were identified. The most suspicious vendor was {stats['most_suspicious_vendor']}.",
                "key_insights": [
                    f"Processed a total of {stats['total_invoices']} invoices with low-risk prevalence of {stats['low_risk']} cases.",
                    f"Detected {stats['duplicate_invoices']} duplicates and {stats['ghost_vendor_cases']} ghost vendor cases requiring ledger corrections.",
                    f"Suspicious transaction activities are concentrated around {stats['most_suspicious_vendor']}."
                ],
                "recommendations": [
                    "Suspend payments on duplicate invoices and trigger manual checks.",
                    "Verify the vendor master register for active business licenses regarding flagged ghost vendors.",
                    "Strengthen front-end upload validations to reject invalid GST formats instantly."
                ]
            }
        }
        
    if "summary" not in report_json:
        report_json = {"summary": report_json}
        
    summary_data = report_json.get("summary", {})
    
    # Enforce pre-calculated math numbers strictly to overwrite any LLM inaccuracies
    for key, val in stats.items():
        summary_data[key] = val
        
    for arr_key in ["key_insights", "recommendations"]:
        arr = summary_data.get(arr_key, [])
        if not isinstance(arr, list):
            arr = [str(arr)]
        summary_data[arr_key] = arr
        
    summary_data["executive_summary"] = str(summary_data.get("executive_summary", ""))
    
    return {"summary": summary_data}
