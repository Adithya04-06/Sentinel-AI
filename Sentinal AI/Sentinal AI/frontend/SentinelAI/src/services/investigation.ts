import api from "./api";

export async function generateInvestigationReport(ocrResult: any, validationResult: any, predictionResult: any) {
  const response = await api.post("/ai/investigation", {
    ocr_result: ocrResult,
    validation_result: validationResult,
    prediction_result: predictionResult,
  });
  return response.data;
}
