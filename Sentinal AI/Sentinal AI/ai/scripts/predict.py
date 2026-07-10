import pandas as pd
import joblib
from pathlib import Path

# --------------------------
# PATHS
# --------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"

# --------------------------
# LOAD MODEL
# --------------------------

model = joblib.load(MODEL_DIR / "fraud_model.pkl")
encoders = joblib.load(MODEL_DIR / "encoders.pkl")

# --------------------------
# LOAD SAMPLE LIVE INVOICE
# --------------------------

df = pd.read_csv(DATA_DIR / "live_invoices.csv")

invoice = df.iloc[[0]].copy()

# --------------------------
# ENCODE CATEGORICALS
# --------------------------

categorical = [
    "vendor_type",
    "industry",
    "payment_method"
]

for col in categorical:
    invoice[col] = encoders[col].transform(invoice[col])

# --------------------------
# FEATURES
# --------------------------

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

# --------------------------
# PREDICTION
# --------------------------

prediction = model.predict(X)[0]

probability = model.predict_proba(X)[0]

confidence = round(max(probability) * 100, 2)

risk_score = round(probability[1] * 100, 2)

if risk_score >= 75:
    risk_level = "HIGH"

elif risk_score >= 40:
    risk_level = "MEDIUM"

else:
    risk_level = "LOW"

print("\n===============================")
print(" FRAUD DETECTION RESULT")
print("===============================\n")

print("Invoice :", invoice["invoice_number"].values[0])
print("Vendor  :", invoice["vendor_name"].values[0])
print("Amount  :", invoice["invoice_amount"].values[0])

print()

print("Prediction :", "Fraud" if prediction else "Legitimate")

print("Risk Score :", risk_score)

print("Risk Level :", risk_level)

print("Confidence :", confidence, "%")