import api from "./api";

export async function askCopilot(question: string, context: any, sessionId = "default") {
  const response = await api.post("/ai/copilot", {
    question,
    invoice_context: {
      ocr_result: context?.ocr_result || {},
      validation_result: context?.validation_result || {},
      prediction_result: context?.prediction_result || context?.ml_prediction || null,
    },
    session_id: sessionId,
  });
  return response.data;
}
