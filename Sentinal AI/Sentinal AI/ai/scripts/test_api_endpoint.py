import requests
from pathlib import Path
import json
import os

BASE_DIR = Path(__file__).resolve().parent.parent
API_URL = "http://127.0.0.1:8001/ocr/extract"
VALIDATE_URL = "http://127.0.0.1:8001/validate"

def test_endpoint():
    pdf_path = BASE_DIR / "outputs" / "mock_invoice.pdf"
    png_path = BASE_DIR / "outputs" / "mock_invoice.png"
    
    # Clean database invoices.db for testing duplicates cleanly
    db_file = BASE_DIR / "data" / "invoices.db"
    if db_file.exists():
        try:
            os.remove(db_file)
        except PermissionError:
            pass
            
    print("\n--- Testing API Endpoint with PDF ---")
    with open(pdf_path, "rb") as f:
        files = {"file": ("mock_invoice.pdf", f, "application/pdf")}
        response = requests.post(API_URL, files=files)
        
    print(f"Status Code: {response.status_code}")
    print("Response JSON:")
    pdf_result = response.json()
    print(json.dumps(pdf_result, indent=2))
    
    print("\n--- Testing API Endpoint with PNG ---")
    with open(png_path, "rb") as f:
        files = {"file": ("mock_invoice.png", f, "image/png")}
        response = requests.post(API_URL, files=files)
        
    print(f"Status Code: {response.status_code}")
    print("Response JSON:")
    png_result = response.json()
    print(json.dumps(png_result, indent=2))
    
    # Assertions on OCR
    assert response.status_code == 200, "Failed: OCR Endpoint returned error status"
    assert png_result["vendor_name"] == "Pingle-Dugar", "Failed: Vendor name mismatch"
    assert png_result["invoice_number"] == "INV-100234", "Failed: Invoice number mismatch"
    assert png_result["invoice_amount"] == 44250.0, "Failed: Invoice amount mismatch"
    
    # Test validation endpoint
    print("\n--- Testing Validate Endpoint (First Call) ---")
    # We pass the OCR JSON result as request payload
    val_response = requests.post(VALIDATE_URL, json=png_result)
    print(f"Status Code: {val_response.status_code}")
    val_result = val_response.json()
    print("Validation Response JSON:")
    print(json.dumps(val_result, indent=2))
    
    # Assertions on validation
    assert val_response.status_code == 200, "Failed: Validate Endpoint returned error status"
    assert val_result["validation_status"] == "Passed", "Failed: Expected validation status to pass"
    assert val_result["vendor_exists"] is True, "Failed: Expected vendor to exist"
    assert val_result["duplicate_invoice"] is False, "Failed: Expected duplicate_invoice to be False"
    assert val_result["gst_valid"] is True, "Failed: Expected gst_valid to be True"
    assert val_result["invoice_date_valid"] is True, "Failed: Expected invoice_date_valid to be True"
    assert val_result["amount_consistent"] is True, "Failed: Expected amount_consistent to be True"
    
    # Check feature vector structure
    fv = val_result["feature_vector"]
    assert fv["vendor_exists"] == 1
    assert fv["duplicate_invoice"] == 0
    assert fv["gst_valid"] == 1
    assert fv["amount_consistent"] == 1
    assert fv["invoice_amount"] == 44250.0
    
    print("\n--- Testing Validate Endpoint (Second Call - Duplicate Check) ---")
    # Call again with same data, it should flag as duplicate!
    val_response2 = requests.post(VALIDATE_URL, json=png_result)
    print(f"Status Code: {val_response2.status_code}")
    val_result2 = val_response2.json()
    print("Validation Response JSON:")
    print(json.dumps(val_result2, indent=2))
    
    assert val_response2.status_code == 200
    assert val_result2["validation_status"] == "Failed", "Failed: Expected duplicate status to be Failed"
    assert val_result2["duplicate_invoice"] is True, "Failed: Expected duplicate_invoice to be True on 2nd run"
    assert val_result2["feature_vector"]["duplicate_invoice"] == 1
    assert "Duplicate Invoice" in val_result2["validation_flags"]
    
    # Test Executive Summary endpoint
    print("\n--- Testing Executive Summary Endpoint ---")
    summary_payload = {
        "ocr_result": png_result,
        "validation_result": val_result,
        "ml_prediction": {
            "prediction": "Legitimate",
            "risk_score": 12.0,
            "risk_level": "LOW",
            "flags": []
        }
    }
    
    summary_url = "http://127.0.0.1:8001/ai/executive-summary"
    sum_response = requests.post(summary_url, json=summary_payload)
    print(f"Status Code: {sum_response.status_code}")
    sum_result = sum_response.json()
    
    if sum_response.status_code == 200:
        print("Generated Executive Summary:")
        print(sum_result.get("summary"))
    else:
        detail = sum_result.get("detail", "")
        if "GEMINI_API_KEY" in detail:
            print("Skipped live Gemini API call: GEMINI_API_KEY is not configured in environment.")
        else:
            raise AssertionError(f"Failed: Executive Summary endpoint returned error: {sum_result}")
            
    # Test Investigation endpoint
    print("\n--- Testing Investigation Endpoint ---")
    investigation_payload = {
        "ocr_result": png_result,
        "validation_result": val_result,
        "prediction_result": {
            "prediction": "Legitimate",
            "risk_score": 12.0,
            "risk_level": "LOW",
            "flags": []
        }
    }
    
    investigation_url = "http://127.0.0.1:8001/ai/investigation"
    inv_response = requests.post(investigation_url, json=investigation_payload)
    print(f"Status Code: {inv_response.status_code}")
    inv_result = inv_response.json()
    
    if inv_response.status_code == 200:
        print("Generated Investigation Report:")
        print(json.dumps(inv_result.get("investigation_report"), indent=2))
    else:
        detail = inv_result.get("detail", "")
        if "GEMINI_API_KEY" in detail:
            print("Skipped live Gemini API call: GEMINI_API_KEY is not configured in environment.")
        else:
            raise AssertionError(f"Failed: Investigation endpoint returned error: {inv_result}")
            
    # Test Report Summarizer endpoint
    print("\n--- Testing Report Summarizer Endpoint ---")
    summarizer_payload = {
        "invoices": [
            {
                "ocr_result": png_result,
                "validation_result": val_result,
                "prediction_result": {
                    "prediction": "Legitimate",
                    "risk_score": 12.0,
                    "risk_level": "LOW",
                    "flags": []
                }
            },
            {
                "ocr_result": {
                    "vendor_name": "ABC Tech",
                    "invoice_number": "INV-MOCK-001",
                    "invoice_amount": 5500.0,
                    "line_items": []
                },
                "validation_result": {
                    "duplicate_invoice": True,
                    "vendor_exists": False,
                    "validation_flags": ["Duplicate Invoice", "Vendor not found"]
                },
                "prediction_result": {
                    "prediction": "Fraudulent",
                    "risk_score": 90.0,
                    "risk_level": "HIGH",
                    "flags": []
                }
            }
        ]
    }
    
    summarizer_url = "http://127.0.0.1:8001/ai/report-summary"
    sum_response = requests.post(summarizer_url, json=summarizer_payload)
    print(f"Status Code: {sum_response.status_code}")
    sum_result = sum_response.json()
    
    if sum_response.status_code == 200:
        print("Generated Report Summary:")
        print(json.dumps(sum_result.get("summary"), indent=2))
    else:
        detail = sum_result.get("detail", "")
        if "GEMINI_API_KEY" in detail:
            print("Skipped live Gemini API call: GEMINI_API_KEY is not configured in environment.")
        else:
            raise AssertionError(f"Failed: Report Summarizer endpoint returned error: {sum_result}")
            
    # Test Copilot endpoint
    print("\n--- Testing Copilot Endpoint (First Question) ---")
    copilot_payload = {
        "question": "Why was invoice INV-100234 flagged?",
        "invoice_context": {
            "ocr_result": png_result,
            "validation_result": val_result,
            "prediction_result": {
                "prediction": "Legitimate",
                "risk_score": 12.0,
                "risk_level": "LOW",
                "flags": []
            }
        },
        "session_id": "test_copilot_session"
    }
    
    copilot_url = "http://127.0.0.1:8001/ai/copilot"
    cop_response = requests.post(copilot_url, json=copilot_payload)
    print(f"Status Code: {cop_response.status_code}")
    cop_result = cop_response.json()
    
    if cop_response.status_code == 200:
        print("Assistant Answer:")
        print(cop_result.get("answer"))
        
        # Test follow-up question
        print("\n--- Testing Copilot Endpoint (Follow-up Question) ---")
        followup_payload = {
            "question": "Can you explain more about this vendor?",
            "invoice_context": copilot_payload["invoice_context"],
            "session_id": "test_copilot_session"
        }
        cop_response2 = requests.post(copilot_url, json=followup_payload)
        print(f"Status Code: {cop_response2.status_code}")
        print("Assistant Follow-up Answer:")
        print(cop_response2.json().get("answer"))
    else:
        detail = cop_result.get("detail", "")
        if "GEMINI_API_KEY" in detail:
            print("Skipped live Gemini API call: GEMINI_API_KEY is not configured in environment.")
        else:
            raise AssertionError(f"Failed: Copilot endpoint returned error: {cop_result}")
            
    # Test Report Generator endpoint
    print("\n--- Testing Report Generator Endpoint ---")
    report_payload = {
        "ocr_result": png_result,
        "validation_result": val_result,
        "prediction_result": {
            "prediction": "Legitimate",
            "risk_score": 12.0,
            "risk_level": "LOW",
            "flags": []
        },
        "executive_summary": {
            "summary": "This is a mock narrative executive summary audit overview for test execution."
        },
        "investigation_report": {
            "severity": "LOW",
            "detected_anomalies": ["None"],
            "risk_analysis": "Safe standard parameters verified.",
            "possible_causes": "N/A",
            "recommended_action": "Approve Payment",
            "audit_notes": "All checks match master ledger records."
        }
    }
    
    report_generator_url = "http://127.0.0.1:8001/ai/generate-report"
    rep_response = requests.post(report_generator_url, json=report_payload)
    print(f"Status Code: {rep_response.status_code}")
    rep_result = rep_response.json()
    
    assert rep_response.status_code == 200, f"Failed: Report Generator returned error: {rep_result}"
    report_url = rep_result.get("report_url")
    print(f"Generated PDF Report URL: {report_url}")
    
    # Test downloading the PDF file itself from the server!
    print("\n--- Testing Report Download Endpoint ---")
    download_response = requests.get(report_url)
    print(f"Status Code: {download_response.status_code}")
    assert download_response.status_code == 200, "Failed: Download endpoint returned error status"
    self_content = download_response.content
    print(f"Downloaded PDF File Size: {len(self_content)} bytes")
    assert len(self_content) > 0, "Downloaded PDF is empty"
    
    print("\nAPI, Validation, Executive Summary, Investigation, Report Summarizer, Copilot, and PDF Report Generator Endpoint tests passed successfully!")

if __name__ == "__main__":
    test_endpoint()
