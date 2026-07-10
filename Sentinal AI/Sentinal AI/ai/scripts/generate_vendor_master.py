import pandas as pd
import numpy as np
from faker import Faker
import random
from pathlib import Path

# -----------------------------
# INITIALIZE
# -----------------------------

fake = Faker("en_IN")
random.seed(42)
np.random.seed(42)

# -----------------------------
# CONFIGURATION
# -----------------------------

INDUSTRIES = {
    "Hardware": (450000, 50000),
    "Software": (650000, 70000),
    "Cloud": (900000, 90000),
    "Networking": (500000, 60000),
    "Consulting": (700000, 80000),
    "Office Supplies": (60000, 8000),
    "Maintenance": (120000, 15000),
    "Training": (80000, 10000),
    "Telecom": (250000, 25000),
    "Manufacturing": (550000, 70000)
}

PAYMENT_TERMS = ["Net15", "Net30", "Net45", "Net60"]

CITIES = [
    ("Chennai", "Tamil Nadu"),
    ("Bengaluru", "Karnataka"),
    ("Hyderabad", "Telangana"),
    ("Mumbai", "Maharashtra"),
    ("Pune", "Maharashtra"),
    ("Delhi", "Delhi"),
    ("Noida", "Uttar Pradesh"),
    ("Ahmedabad", "Gujarat"),
    ("Kochi", "Kerala"),
    ("Coimbatore", "Tamil Nadu")
]

# 120 Vendors
VENDOR_TYPES = (
    ["Trusted"] * 80 +
    ["New"] * 25 +
    ["Suspicious"] * 15
)

random.shuffle(VENDOR_TYPES)

# -----------------------------
# GST NUMBER GENERATOR
# -----------------------------

def generate_gst():
    state = str(random.randint(10, 36)).zfill(2)

    pan = (
        "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ", k=5))
        + "".join(random.choices("0123456789", k=4))
        + random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    )

    return state + pan + "1Z5"


# -----------------------------
# GENERATE VENDORS
# -----------------------------

vendors = []

for i in range(120):

    vendor_id = f"VEN{i+1:04d}"

    vendor_name = fake.company()

    industry = random.choice(list(INDUSTRIES.keys()))

    avg_invoice, std = INDUSTRIES[industry]

    city, state = random.choice(CITIES)

    vendor_type = VENDOR_TYPES[i]

    if vendor_type == "Trusted":
        rating = round(random.uniform(4.5, 5.0), 2)
        age = random.randint(2000, 5000)

    elif vendor_type == "New":
        rating = round(random.uniform(3.8, 4.6), 2)
        age = random.randint(300, 1500)

    else:
        rating = round(random.uniform(2.5, 3.8), 2)
        age = random.randint(50, 600)

    vendors.append({

        "vendor_id": vendor_id,
        "vendor_name": vendor_name,
        "vendor_type": vendor_type,
        "industry": industry,
        "city": city,
        "state": state,
        "vendor_age_days": age,
        "vendor_rating": rating,
        "avg_invoice_amount": avg_invoice,
        "invoice_std": std,
        "gst_number": generate_gst(),
        "payment_terms": random.choice(PAYMENT_TERMS),
        "active": True

    })

# -----------------------------
# DATAFRAME
# -----------------------------

df = pd.DataFrame(vendors)

# -----------------------------
# SAVE CSV
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(exist_ok=True)

output_file = DATA_DIR / "vendor_master.csv"

df.to_csv(output_file, index=False)

# -----------------------------
# OUTPUT
# -----------------------------

print("\n==============================")
print(" VENDOR MASTER GENERATED ")
print("==============================\n")

print(df.head())

print("\nVendor Type Distribution\n")
print(df["vendor_type"].value_counts())

print("\nIndustry Distribution\n")
print(df["industry"].value_counts())

print("\nSaved To:")
print(output_file)

print("\nTotal Vendors :", len(df))
print("Done!")