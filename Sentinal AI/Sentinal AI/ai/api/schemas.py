from pydantic import BaseModel
from typing import List, Optional


class InvoiceRequest(BaseModel):

    vendor_type: str
    industry: str

    invoice_amount: float

    vendor_rating: float

    vendor_age_days: int

    submission_hour: int

    amount_deviation: float

    payment_method: str


class PredictionResponse(BaseModel):

    prediction: str

    risk_score: float

    risk_level: str

    flags: list[str]

    confidence: Optional[float] = None


class LineItem(BaseModel):
    description: Optional[str] = None
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    amount: Optional[float] = None


class OCRResultResponse(BaseModel):
    vendor_name: Optional[str] = None
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    gst_number: Optional[str] = None
    invoice_amount: Optional[float] = None
    line_items: List[LineItem] = []
    payment_terms: Optional[str] = None
    confidence_score: float
    ocr_quality_warning: bool
    missing_fields: List[str]


class OCRInputLineItem(BaseModel):
    description: Optional[str] = None
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    amount: Optional[float] = None


class OCRInput(BaseModel):
    vendor_name: Optional[str] = None
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    gst_number: Optional[str] = None
    invoice_amount: Optional[float] = None
    line_items: List[OCRInputLineItem] = []
    payment_terms: Optional[str] = None
    confidence_score: Optional[float] = 1.0
    ocr_quality_warning: Optional[bool] = False
    missing_fields: List[str] = []


class FeatureVector(BaseModel):
    vendor_exists: int
    duplicate_invoice: int
    gst_valid: int
    amount_consistent: int
    invoice_age_days: int
    invoice_amount: float
    number_of_line_items: int
    ocr_confidence: float
    missing_field_count: int


class ValidationResponse(BaseModel):
    validation_status: str
    vendor_exists: bool
    duplicate_invoice: bool
    gst_valid: bool
    invoice_date_valid: bool
    amount_consistent: bool
    missing_fields: List[str]
    feature_vector: FeatureVector
    validation_flags: List[str]


class ExecutiveSummaryRequest(BaseModel):
    ocr_result: dict
    validation_result: dict
    ml_prediction: dict


class ExecutiveSummaryResponse(BaseModel):
    summary: str


class InvestigationRequest(BaseModel):
    ocr_result: dict
    validation_result: dict
    prediction_result: dict


class InvestigationReportSchema(BaseModel):
    executive_summary: str
    detected_anomalies: List[str]
    risk_analysis: str
    possible_causes: str
    recommended_action: str
    audit_notes: str
    severity: str


class InvestigationResponse(BaseModel):
    investigation_report: InvestigationReportSchema


class ReportSummaryInvoiceInput(BaseModel):
    ocr_result: dict
    validation_result: dict
    prediction_result: Optional[dict] = None
    ml_prediction: Optional[dict] = None


class ReportSummaryRequest(BaseModel):
    invoices: List[ReportSummaryInvoiceInput]


class ReportSummaryData(BaseModel):
    total_invoices: int
    fraud_detected: int
    duplicate_invoices: int
    ghost_vendor_cases: int
    high_risk: int
    medium_risk: int
    low_risk: int
    most_suspicious_vendor: str
    overall_risk: str
    executive_summary: str
    key_insights: List[str]
    recommendations: List[str]


class ReportSummaryResponse(BaseModel):
    summary: ReportSummaryData


class CopilotInvoiceInput(BaseModel):
    ocr_result: dict
    validation_result: dict
    prediction_result: Optional[dict] = None
    ml_prediction: Optional[dict] = None


class CopilotRequest(BaseModel):
    question: str
    invoice_context: CopilotInvoiceInput
    session_id: Optional[str] = "default"


class CopilotResponse(BaseModel):
    answer: str


class ReportGenerateRequest(BaseModel):
    ocr_result: dict
    validation_result: dict
    prediction_result: dict
    executive_summary: dict
    investigation_report: dict


class ReportGenerateResponse(BaseModel):
    report_url: str


class AnalyzeResponse(BaseModel):
    ocr_result: OCRResultResponse
    validation_result: ValidationResponse
    prediction_result: PredictionResponse
    executive_summary: ExecutiveSummaryResponse
    investigation: InvestigationReportSchema
    pdf_report_url: str
