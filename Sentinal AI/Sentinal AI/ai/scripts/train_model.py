import pandas as pd
from pathlib import Path
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

# -------------------------------------------------
# PATHS
# -------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(exist_ok=True)

# -------------------------------------------------
# LOAD DATA
# -------------------------------------------------

df = pd.read_csv(DATA_DIR / "invoice_history.csv")

# -------------------------------------------------
# CREATE FRAUD LABEL
# -------------------------------------------------

df["fraud"] = (
    (df["duplicate_invoice"] == 1)
    | (df["ghost_vendor"] == 1)
    | (df["inflated_invoice"] == 1)
    | (df["gst_valid"] == 0)
).astype(int)

# -------------------------------------------------
# ENCODE CATEGORICAL COLUMNS
# -------------------------------------------------

encoders = {}

categorical = [
    "vendor_type",
    "industry",
    "payment_method",
]

for col in categorical:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col])
    encoders[col] = le

# -------------------------------------------------
# FEATURES
# -------------------------------------------------

features = [
    "vendor_type",
    "industry",
    "invoice_amount",
    "vendor_rating",
    "vendor_age_days",
    "submission_hour",
    "amount_deviation",
    "payment_method",
]

X = df[features]
y = df["fraud"]

# -------------------------------------------------
# TRAIN TEST SPLIT
# -------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y,
)

# -------------------------------------------------
# MODEL
# -------------------------------------------------

model = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
    class_weight="balanced",
)

model.fit(X_train, y_train)

# -------------------------------------------------
# EVALUATION
# -------------------------------------------------

pred = model.predict(X_test)

print("\n==============================")
print("MODEL ACCURACY")
print("==============================\n")

print(accuracy_score(y_test, pred))

print("\n==============================")
print("CLASSIFICATION REPORT")
print("==============================\n")

print(classification_report(y_test, pred))

# -------------------------------------------------
# FEATURE IMPORTANCE
# -------------------------------------------------

importance = pd.DataFrame({
    "Feature": features,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print("\n==============================")
print("FEATURE IMPORTANCE")
print("==============================\n")

print(importance)

# -------------------------------------------------
# SAVE MODEL
# -------------------------------------------------

joblib.dump(
    model,
    MODEL_DIR / "fraud_model.pkl"
)

joblib.dump(
    encoders,
    MODEL_DIR / "encoders.pkl"
)

# -------------------------------------------------
# PRINT ENCODERS
# -------------------------------------------------

print("\n==============================")
print("ENCODER VALUES")
print("==============================")

print("\nVendor Type:")
print(encoders["vendor_type"].classes_)

print("\nIndustry:")
print(encoders["industry"].classes_)

print("\nPayment Method:")
print(encoders["payment_method"].classes_)

print("\n==============================")
print("MODEL SAVED SUCCESSFULLY")
print("==============================")