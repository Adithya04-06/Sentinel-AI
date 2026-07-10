import api from "./api";

export async function generateReportSummary(invoices: any[]) {
  const response = await api.post("/ai/report-summary", {
    invoices: invoices.map(inv => ({
      ocr_result: inv.ocr_result,
      validation_result: inv.validation_result,
      prediction_result: inv.prediction_result || inv.ml_prediction || null,
      ml_prediction: inv.ml_prediction || inv.prediction_result || null,
    })),
  });
  return response.data;
}

export async function generatePdfReport(ocrResult: any, validationResult: any, predictionResult: any, executiveSummary: any, investigationReport: any) {
  const response = await api.post("/ai/generate-report", {
    ocr_result: ocrResult,
    validation_result: validationResult,
    prediction_result: predictionResult,
    executive_summary: executiveSummary,
    investigation_report: investigationReport,
  });
  return response.data;
}
