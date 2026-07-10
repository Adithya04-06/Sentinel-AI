import pandas as pd
import numpy as np
import random
from pathlib import Path
from faker import Faker
from datetime import timedelta

fake = Faker("en_IN")

random.seed(42)
np.random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

vendors = pd.read_csv(DATA_DIR / "vendor_master.csv")

PAYMENT_METHODS = [
    "Bank Transfer",
    "NEFT",
    "RTGS",
    "UPI",
    "Cheque"
]

CATEGORIES = {
    "Hardware": (400000, 600000),
    "Software": (500000, 900000),
    "Cloud": (700000, 1200000),
    "Networking": (300000, 700000),
    "Consulting": (500000, 900000),
    "Office Supplies": (20000, 120000),
    "Maintenance": (50000, 250000),
    "Training": (30000, 120000),
    "Telecom": (100000, 350000),
    "Manufacturing": (300000, 800000)
}

history = []

invoice_numbers = []

for i in range(20000):

    vendor = vendors.sample(1).iloc[0]

    category = vendor["industry"]

    low, high = CATEGORIES.get(category,(50000,100000))

    amount = random.randint(low,high)

    duplicate = 0
    ghost = 0
    inflated = 0
    gst_valid = 1

    risk = "Legitimate"

    invoice_no = f"INV-{100000+i}"

    if random.random()<0.05:

        duplicate=1

        if invoice_numbers:

            invoice_no=random.choice(invoice_numbers)

        risk="High Risk"

    invoice_numbers.append(invoice_no)

    if random.random()<0.05:

        ghost=1

        risk="High Risk"

    if random.random()<0.05:

        inflated=1

        amount*=random.randint(2,5)

        risk="Medium Risk"

    if random.random()<0.03:

        gst_valid=0

        risk="Medium Risk"

    invoice_date=fake.date_between("-365d","today")

    due_date=invoice_date+timedelta(days=30)

    gst=round(amount*0.18,2)

    total=amount+gst

    history.append({

        "invoice_number":invoice_no,

        "vendor_id":vendor["vendor_id"],

        "vendor_name":vendor["vendor_name"],

        "vendor_type":vendor["vendor_type"],

        "industry":category,

        "invoice_date":invoice_date,

        "due_date":due_date,

        "invoice_amount":amount,

        "gst_amount":gst,

        "total_amount":total,

        "payment_method":random.choice(PAYMENT_METHODS),

        "vendor_rating":vendor["vendor_rating"],

        "vendor_age_days":vendor["vendor_age_days"],

        "duplicate_invoice":duplicate,

        "ghost_vendor":ghost,

        "inflated_invoice":inflated,

        "gst_valid":gst_valid,

        "submission_hour":random.randint(0,23),

        "amount_deviation":round(random.uniform(0,50),2),

        "risk_label":risk

    })

history=pd.DataFrame(history)

history.to_csv(DATA_DIR/"invoice_history.csv",index=False)

live=history.sample(100).reset_index(drop=True)

live.to_csv(DATA_DIR/"live_invoices.csv",index=False)

print(history.head())

print()

print(history["risk_label"].value_counts())

print()

print("History Dataset :",len(history))

print("Live Dataset :",len(live))

print("Done.")