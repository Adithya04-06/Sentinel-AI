import asyncio
import datetime
from pathlib import Path
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from .schemas import (
    InvoiceRequest,
    PredictionResponse,
    OCRResultResponse,
    OCRInput,
    ValidationResponse,
    ExecutiveSummaryRequest,
    ExecutiveSummaryResponse,
    InvestigationRequest,
    InvestigationResponse,
    ReportSummaryRequest,
    ReportSummaryResponse,
    CopilotRequest,
    CopilotResponse,
    ReportGenerateRequest,
    ReportGenerateResponse,
    AnalyzeResponse,
)

from .services import predict_invoice
from .ocr_parser import parse_invoice_data, load_vendor_master, find_vendor_by_gst
from .validation import validate_invoice_data, store_invoice_number, normalize_name
from .executive_summary import generate_executive_summary
from .investigation import generate_investigation_report
from .report_summarizer import generate_report_summary
from .copilot import answer_copilot_question
from .pdf_report import generate_pdf_report

router = APIRouter()


@router.get("/health")
def health():
    return {
        "status": "Running"
    }


@router.post(
    "/predict",
    response_model=PredictionResponse
)
def predict(request: InvoiceRequest):

    return predict_invoice(request)


@router.post(
    "/ocr/extract",
    response_model=OCRResultResponse
)
async def extract_ocr(file: UploadFile = File(...)):
    filename = file.filename or ""
    ext = filename.split('.')[-1].lower()
    if ext not in ["pdf", "png", "jpg", "jpeg"]:
        raise HTTPException(
            status_code=400, 
            detail="Only PDF, PNG, and JPG files are supported"
        )
        
    try:
        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="File is empty")
            
        result = parse_invoice_data(content, ext)
        return result
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"OCR Service error: {str(e)}"
        )


@router.post(
    "/validate",
    response_model=ValidationResponse
)
def validate(request: OCRInput):
    try:
        result = validate_invoice_data(request.dict())
        if request.invoice_number:
            store_invoice_number(request.invoice_number)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Validation Engine error: {str(e)}"
        )


@router.post(
    "/ai/executive-summary",
    response_model=ExecutiveSummaryResponse
)
def executive_summary_endpoint(request: ExecutiveSummaryRequest):
    try:
        summary_text = generate_executive_summary(
            ocr_data=request.ocr_result,
            validation_data=request.validation_result,
            ml_prediction=request.ml_prediction
        )
        return {"summary": summary_text}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Executive Summary Service error: {str(e)}"
        )


@router.post(
    "/ai/investigation",
    response_model=InvestigationResponse
)
def investigation_endpoint(request: InvestigationRequest):
    try:
        report = generate_investigation_report(
            ocr_data=request.ocr_result,
            validation_data=request.validation_result,
            prediction_data=request.prediction_result
        )
        return {"investigation_report": report}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Investigation Service error: {str(e)}"
        )


@router.post(
    "/ai/report-summary",
    response_model=ReportSummaryResponse
)
def report_summary_endpoint(request: ReportSummaryRequest):
    try:
        # Convert Pydantic request list of objects to list of raw dicts for our summarizer logic
        invoices_list = []
        for item in request.invoices:
            item_dict = item.dict()
            if not item_dict.get("prediction_result") and item_dict.get("ml_prediction"):
                item_dict["prediction_result"] = item_dict["ml_prediction"]
            elif not item_dict.get("ml_prediction") and item_dict.get("prediction_result"):
                item_dict["ml_prediction"] = item_dict["prediction_result"]
            invoices_list.append(item_dict)
            
        report = generate_report_summary(invoices_list)
        return report
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Report Summarizer error: {str(e)}"
        )


@router.post(
    "/ai/copilot",
    response_model=CopilotResponse
)
def copilot_endpoint(request: CopilotRequest):
    try:
        # Standardize prediction_result vs ml_prediction keys inside invoice_context
        context_dict = request.invoice_context.dict()
        if not context_dict.get("prediction_result") and context_dict.get("ml_prediction"):
            context_dict["prediction_result"] = context_dict["ml_prediction"]
        elif not context_dict.get("ml_prediction") and context_dict.get("prediction_result"):
            context_dict["ml_prediction"] = context_dict["prediction_result"]
            
        ans = answer_copilot_question(
            question=request.question,
            invoice_context=context_dict,
            session_id=request.session_id or "default"
        )
        return {"answer": ans}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Copilot Service error: {str(e)}"
        )


@router.post(
    "/ai/generate-report",
    response_model=ReportGenerateResponse
)
def generate_report_endpoint(request: ReportGenerateRequest):
    try:
        url = generate_pdf_report(
            ocr=request.ocr_result,
            validation=request.validation_result,
            prediction=request.prediction_result,
            exec_summary=request.executive_summary,
            investigation=request.investigation_report
        )
        return {"report_url": url}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Report Generator error: {str(e)}"
        )


@router.get("/reports/{filename}")
def get_report_file_endpoint(filename: str):
    base_dir = Path(__file__).resolve().parent.parent
    file_path = base_dir / "data" / "reports" / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Report file not found")
    return FileResponse(str(file_path), media_type="application/pdf")


@router.post(
    "/analyze",
    response_model=AnalyzeResponse
)
async def analyze(file: UploadFile = File(...)):
    loop = asyncio.get_event_loop()

    filename = file.filename or ""
    ext = filename.split('.')[-1].lower()
    if ext not in ["pdf", "png", "jpg", "jpeg"]:
        raise HTTPException(
            status_code=400, 
            detail="Only PDF, PNG, and JPG files are supported"
        )
        
    try:
        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="File is empty")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read file: {str(e)}")
        
    # ── 1. OCR ──────────────────────────────────────────────────────────────
    print("OCR started")
    print("Calling parse_invoice_data")
    try:
        ocr_result = await loop.run_in_executor(
            None, lambda: parse_invoice_data(content, ext)
        )
    except ValueError as ve:
        print(f"Finished parse_invoice_data (ValueError: {ve})")
        raise HTTPException(status_code=400, detail=f"OCR parsing failed: {str(ve)}")
    except Exception as e:
        print(f"Finished parse_invoice_data (Exception: {e})")
        raise HTTPException(status_code=500, detail=f"OCR Service error: {str(e)}")
    print("Finished parse_invoice_data")
    print("OCR finished")
        
    # ── 2. Validation ────────────────────────────────────────────────────────
    print("Validation started")
    print("Calling validate_invoice_data")
    try:
        validation_result = await loop.run_in_executor(
            None, lambda: validate_invoice_data(ocr_result)
        )
        print("Finished validate_invoice_data")
        inv_num = ocr_result.get("invoice_number")
        if inv_num:
            print("Calling store_invoice_number")
            await loop.run_in_executor(None, lambda: store_invoice_number(inv_num))
            print("Finished store_invoice_number")
    except Exception as e:
        print(f"Finished validate_invoice_data/store_invoice_number with error: {e}")
        raise HTTPException(status_code=500, detail=f"Validation Engine error: {str(e)}")
    print("Validation finished")
        
    # ── 3. Random Forest Prediction ──────────────────────────────────────────
    print("Prediction started")
    print("Calling load_vendor_master")
    try:
        vendors = await loop.run_in_executor(None, load_vendor_master)
        print("Finished load_vendor_master")
        vendor_record = None
        gst_number = ocr_result.get("gst_number")
        if gst_number:
            print("Calling find_vendor_by_gst")
            vendor_record = await loop.run_in_executor(
                None, lambda: find_vendor_by_gst(gst_number, vendors)
            )
            print("Finished find_vendor_by_gst")
        if not vendor_record and ocr_result.get("vendor_name"):
            norm_ocr_name = normalize_name(ocr_result["vendor_name"])
            for v in vendors:
                if normalize_name(v.get("vendor_name", "")) == norm_ocr_name:
                    vendor_record = v
                    break
                    
        if vendor_record:
            vendor_type = vendor_record.get("vendor_type", "Suspicious")
            industry = vendor_record.get("industry", "Office Supplies")
            vendor_rating = float(vendor_record.get("vendor_rating", 1.5))
            vendor_age_days = int(vendor_record.get("vendor_age_days", 0))
            avg_amount = float(vendor_record.get("avg_invoice_amount", 0.0) or 0.0)
            invoice_amount = float(ocr_result.get("invoice_amount") or 0.0)
            amount_deviation = round((abs(invoice_amount - avg_amount) / avg_amount) * 100, 2) if avg_amount > 0 else 40.0
        else:
            vendor_type = "Suspicious"
            industry = "Office Supplies"
            vendor_rating = 1.5
            vendor_age_days = 0
            invoice_amount = float(ocr_result.get("invoice_amount") or 0.0)
            amount_deviation = 40.0
            
        submission_hour = datetime.datetime.now().hour
        payment_terms = (ocr_result.get("payment_terms") or "").lower()
        payment_method = "Bank Transfer"
        if "neft" in payment_terms:
            payment_method = "NEFT"
        elif "rtgs" in payment_terms:
            payment_method = "RTGS"
        elif "upi" in payment_terms:
            payment_method = "UPI"
        elif "cheque" in payment_terms:
            payment_method = "Cheque"
            
        pred_request = InvoiceRequest(
            vendor_type=vendor_type,
            industry=industry,
            invoice_amount=invoice_amount,
            vendor_rating=vendor_rating,
            vendor_age_days=vendor_age_days,
            submission_hour=submission_hour,
            amount_deviation=amount_deviation,
            payment_method=payment_method
        )
        print("Calling predict_invoice")
        prediction_result = await loop.run_in_executor(
            None, lambda: predict_invoice(pred_request)
        )
        print("Finished predict_invoice")
    except Exception as e:
        print(f"Finished prediction steps with error: {e}")
        raise HTTPException(status_code=500, detail=f"Random Forest Prediction error: {str(e)}")
    print("Prediction finished")
        
    # ── 4. Executive Summary (Gemini) ────────────────────────────────────────
    print("Executive Summary started")
    print("Calling generate_executive_summary")
    try:
        summary_text = await loop.run_in_executor(
            None,
            lambda: generate_executive_summary(
                ocr_data=ocr_result,
                validation_data=validation_result,
                ml_prediction=prediction_result
            )
        )
        executive_summary = {"summary": summary_text}
        print("Finished generate_executive_summary")
    except (ValueError, RuntimeError, Exception) as e:
        print(f"[WARNING] Gemini Executive Summary error/fallback: {e}")
        executive_summary = {"summary": "Executive summary unavailable: AI service fallback mode active."}
        print("Finished generate_executive_summary (fallback)")
    print("Executive Summary finished")
        
    # ── 5. Investigation Report (Gemini) ─────────────────────────────────────
    print("Investigation started")
    print("Calling generate_investigation_report")
    try:
        investigation_result = await loop.run_in_executor(
            None,
            lambda: generate_investigation_report(
                ocr_data=ocr_result,
                validation_data=validation_result,
                prediction_data=prediction_result
            )
        )
        print("Finished generate_investigation_report")
    except (ValueError, RuntimeError, Exception) as e:
        print(f"[WARNING] Gemini Investigation error/fallback: {e}")
        risk_level = prediction_result.get("risk_level", "MEDIUM")
        sev = str(risk_level).upper()
        if sev not in ["LOW", "MEDIUM", "HIGH"]:
            sev = "MEDIUM"
        investigation_result = {
            "executive_summary": f"Investigation for invoice {ocr_result.get('invoice_number', 'N/A')} from {ocr_result.get('vendor_name', 'Unknown')}. ML prediction: {prediction_result.get('prediction', 'N/A')}.",
            "detected_anomalies": validation_result.get("validation_flags", []),
            "risk_analysis": f"Risk level: {risk_level}. Score: {prediction_result.get('risk_score', 0)}%.",
            "possible_causes": "AI investigation service fallback mode active.",
            "recommended_action": "Manual Review",
            "audit_notes": "Fallback report generated due to missing or inaccessible AI service.",
            "severity": sev
        }
        print("Finished generate_investigation_report (fallback)")
    print("Investigation finished")
        
    # ── 6. PDF Report ─────────────────────────────────────────────────────────
    print("PDF started")
    print("Calling generate_pdf_report")
    try:
        pdf_report_url = await loop.run_in_executor(
            None,
            lambda: generate_pdf_report(
                ocr=ocr_result,
                validation=validation_result,
                prediction=prediction_result,
                exec_summary=executive_summary,
                investigation=investigation_result
            )
        )
        print("Finished generate_pdf_report")
    except (ValueError, Exception) as e:
        print(f"[WARNING] PDF generation failed: {e}. Returning empty URL.")
        pdf_report_url = ""
        print("Finished generate_pdf_report (fallback)")
    print("PDF finished")
        
    # ── 7. Return combined response ───────────────────────────────────────────
    print("Analyze completed")
    return {
        "ocr_result": ocr_result,
        "validation_result": validation_result,
        "prediction_result": prediction_result,
        "executive_summary": executive_summary,
        "investigation": investigation_result,
        "pdf_report_url": pdf_report_url
    }

