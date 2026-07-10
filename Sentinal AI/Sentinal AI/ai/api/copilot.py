from .gemini_service import call_gemini
import json

# System prompt defining the role, constraints, and audit-friendly tone for the Copilot
SYSTEM_PROMPT = (
    "You are Sentinel AI Copilot.\n"
    "You are a Senior Financial Audit Assistant.\n"
    "You answer only using supplied structured invoice information.\n"
    "Never fabricate invoices.\n"
    "Never modify ML predictions.\n"
    "Never invent vendors.\n"
    "Never answer questions unrelated to invoice fraud detection.\n"
    "Be concise, professional and audit-friendly."
)

# Stateful in-memory dictionary mapping session_id -> list of (role, message_text) tuples
SESSION_MEMORY = {}
MAX_HISTORY_TURNS = 10  # Cap the conversational memory turns to avoid unbounded growth

def answer_copilot_question(question: str, invoice_context: dict, session_id: str = "default") -> str:
    """
    Retrieves previous dialogue history for the session, formats the prompt using current invoice context,
    queries Gemini, and stores the interaction turn inside the session memory.
    """
    if not question or not str(question).strip():
        raise ValueError("A valid question string must be provided.")
    if not invoice_context or not isinstance(invoice_context, dict):
        raise ValueError("A valid invoice context dictionary must be provided.")
        
    ocr = invoice_context.get("ocr_result") or invoice_context.get("ocr_data") or {}
    val = invoice_context.get("validation_result") or invoice_context.get("validation_data") or {}
    ml = invoice_context.get("prediction_result") or invoice_context.get("ml_prediction") or {}
    
    # Initialize history list for the session if it doesn't exist
    if session_id not in SESSION_MEMORY:
        SESSION_MEMORY[session_id] = []
        
    history = SESSION_MEMORY[session_id]
    
    # Compile audited invoice context parameters
    invoice_facts = f"""
### Audited Invoice Context:
- Vendor Name: {ocr.get('vendor_name', 'Unknown')}
- Invoice Number: {ocr.get('invoice_number', 'Unknown')}
- Invoice Date: {ocr.get('invoice_date', 'Unknown')}
- Invoice Amount: {ocr.get('invoice_amount', 0.0)}
- GST Number: {ocr.get('gst_number', 'Unknown')}
- Line Items Count: {len(ocr.get('line_items', []))}
- Validation Status: {val.get('validation_status', 'Unknown')}
- Validation Flags: {val.get('validation_flags', [])}
- ML Prediction Status: {ml.get('prediction', 'Unknown')}
- ML Risk Level: {ml.get('risk_level', 'Unknown')}
- ML Risk Score: {ml.get('risk_score', 0.0)}
"""

    # Compile previous dialogue turns
    history_section = ""
    if history:
        history_section = "\n### Previous Conversation History:\n"
        for role, text in history:
            history_section += f"{role}: {text}\n"
            
    # Compile current user question prompt
    prompt = f"""
{invoice_facts}
{history_section}
### Current Question:
User: {question}

### Instructions:
Answer the current question based ONLY on the supplied invoice facts.
If the question is unrelated to the invoice facts or corporate fraud auditing, politely refuse to answer.
"""

    try:
        answer = call_gemini(prompt=prompt, system_instruction=SYSTEM_PROMPT)
    except Exception as e:
        print(f"Gemini API failure inside Copilot: {e}")
        answer = "I'm sorry, I am currently unable to process your request as the Gemini AI service is unavailable. Please try again shortly."
        
    # Append the QA turn to the session history
    history.append(("User", question))
    history.append(("Assistant", answer))
    
    # Prune history if it exceeds our cap to manage memory usage
    if len(history) > MAX_HISTORY_TURNS * 2:
        SESSION_MEMORY[session_id] = history[-(MAX_HISTORY_TURNS * 2):]
        
    return answer
