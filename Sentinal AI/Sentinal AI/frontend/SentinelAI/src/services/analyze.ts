import api from "./api";

export async function predictInvoice(vendorType: string, industry: string, invoiceAmount: number, vendorRating: number, vendorAgeDays: number, submissionHour: number, amountDeviation: number, paymentMethod: string) {
  const response = await api.post("/predict", {
    vendor_type: vendorType,
    industry: industry,
    invoice_amount: invoiceAmount,
    vendor_rating: vendorRating,
    vendor_age_days: vendorAgeDays,
    submission_hour: submissionHour,
    amount_deviation: amountDeviation,
    payment_method: paymentMethod,
  });
  return response.data;
}

export async function extractOCR(file: File) {
  const formData = new FormData();
  formData.append("file", file);
  const response = await api.post("/ocr/extract", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return response.data;
}

export async function validateInvoice(ocrData: any) {
  const response = await api.post("/validate", ocrData);
  return response.data;
}

export async function generateExecutiveSummary(ocrResult: any, validationResult: any, mlPrediction: any) {
  const response = await api.post("/ai/executive-summary", {
    ocr_result: ocrResult,
    validation_result: validationResult,
    ml_prediction: mlPrediction,
  });
  return response.data;
}
