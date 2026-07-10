from pathlib import Path
import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

# Load model only once when FastAPI starts
model = joblib.load(MODEL_DIR / "fraud_model.pkl")
encoders = joblib.load(MODEL_DIR / "encoders.pkl")


def predict_invoice(data):

    invoice = pd.DataFrame([{
        "vendor_type": data.vendor_type,
        "industry": data.industry,
        "invoice_amount": data.invoice_amount,
        "vendor_rating": data.vendor_rating,
        "vendor_age_days": data.vendor_age_days,
        "submission_hour": data.submission_hour,
        "amount_deviation": data.amount_deviation,
        "payment_method": data.payment_method,
    }])

    # Encode categorical columns
    for col in ["vendor_type", "industry", "payment_method"]:
        invoice[col] = encoders[col].transform(invoice[col])

    features = [
        "vendor_type",
        "industry",
        "invoice_amount",
        "vendor_rating",
        "vendor_age_days",
        "submission_hour",
        "amount_deviation",
        "payment_method"
    ]

    X = invoice[features]

    prediction = model.predict(X)[0]
    probability = model.predict_proba(X)[0]


    risk_score = round(probability[1] * 100, 2)
    confidence = round(max(probability) * 100, 2)

    if risk_score >= 75:
        risk_level = "HIGH"
    elif risk_score >= 40:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "prediction": "Fraud" if prediction else "Legitimate",
        "risk_score": round(risk_score),
        "risk_level": risk_level,
        "flags": [],
        "confidence": confidence
    }