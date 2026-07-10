import os
import re
import csv
import sqlite3
import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "invoices.db"
VENDOR_CSV_PATH = BASE_DIR / "data" / "vendor_master.csv"

# Configuration
OCR_CONFIDENCE_THRESHOLD = 0.75

def init_db():
    """Initializes the SQLite database and processed_invoices table if they do not exist."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS processed_invoices (
            invoice_number TEXT PRIMARY KEY,
            processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def is_duplicate(invoice_number: str) -> bool:
    """Checks if the invoice number has been processed previously in SQLite."""
    if not invoice_number:
        return False
    init_db()
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    cursor.execute(
        "SELECT 1 FROM processed_invoices WHERE invoice_number = ?", 
        (invoice_number.strip(),)
    )
    result = cursor.fetchone()
    conn.close()
    return result is not None

def store_invoice_number(invoice_number: str):
    """Inserts processed invoice number inside SQLite database."""
    if not invoice_number:
        return
    init_db()
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT OR IGNORE INTO processed_invoices (invoice_number) VALUES (?)",
            (invoice_number.strip(),)
        )
        conn.commit()
    except Exception as e:
        print(f"Error storing invoice number: {e}")
    finally:
        conn.close()

def normalize_name(name: str) -> str:
    """Normalizes vendor names to ensure robust cross-checking against vendor master database."""
    if not name:
        return ""
    name = name.lower()
    name = re.sub(r'[^a-z0-9]', '', name)
    # Strip common business entity suffixes
    for suffix in ["ltd", "inc", "plc", "llc", "corp", "corporation", "group", "sons", "andsons"]:
        if name.endswith(suffix):
            name = name[:-len(suffix)]
    return name.strip()

def load_vendor_names() -> set:
    """Loads and normalizes all vendor names from vendor_master.csv."""
    vendor_names = set()
    if VENDOR_CSV_PATH.exists():
        try:
            with open(VENDOR_CSV_PATH, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    name = row.get("vendor_name")
                    if name:
                        vendor_names.add(normalize_name(name))
        except Exception as e:
            print(f"Error loading vendor names: {e}")
    return vendor_names

def parse_date(date_str: str):
    """Attempts to parse raw date strings using multiple standard date formats."""
    if not date_str:
        return None
    
    DATE_FORMATS = [
        "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%Y/%m/%d",
        "%d %b %Y", "%d %B %Y", "%b %d, %Y", "%B %d, %Y",
        "%d-%b-%Y", "%d-%B-%Y", "%d/%b/%Y", "%d/%B/%Y"
    ]
    cleaned_date = date_str.strip()
    
    for fmt in DATE_FORMATS:
        try:
            return datetime.datetime.strptime(cleaned_date, fmt).date()
        except ValueError:
            pass
    return None

def validate_invoice_date(date_str: str) -> tuple:
    """Checks if date is valid, not in the future, and is within acceptable parameters (post-1990)."""
    parsed = parse_date(date_str)
    if not parsed:
        return False, None
    
    today = datetime.date.today()
    if parsed > today:
        return False, parsed
        
    if parsed.year < 1990:
        return False, parsed
        
    return True, parsed

def calculate_invoice_age_days(parsed_date) -> int:
    """Computes invoice age relative to today's date."""
    if not parsed_date:
        return -1
    today = datetime.date.today()
    return (today - parsed_date).days

def validate_invoice_data(ocr_data: dict) -> dict:
    """
    Validates OCR JSON content against a series of semantic, mathematical, and schema rules.
    Constructs an ML-ready feature vector.
    """
    flags = []
    
    # 1. Missing mandatory fields check
    mandatory_fields = {
        "vendor_name": "Vendor Name",
        "invoice_number": "Invoice Number",
        "invoice_date": "Invoice Date",
        "gst_number": "GST Number",
        "invoice_amount": "Invoice Amount"
    }
    missing_fields = []
    for field_key, field_name in mandatory_fields.items():
        val = ocr_data.get(field_key)
        if val is None or str(val).strip() == "":
            missing_fields.append(field_name)
            
    if missing_fields:
        flags.append("Missing mandatory fields")
        
    # 2. GST Number Validation (Indian GSTIN format)
    gst_num = ocr_data.get("gst_number")
    gst_valid = False
    if gst_num:
        gst_clean = re.sub(r'[^A-Z0-9]', '', str(gst_num).upper())
        gst_regex = re.compile(r'^\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z0-9]{1}Z[A-Z0-9]{1}$')
        if gst_regex.match(gst_clean):
            gst_valid = True
            
    if gst_num and not gst_valid:
        flags.append("GST Validation Failed")
        
    # 3. Duplicate detection
    inv_num = ocr_data.get("invoice_number")
    duplicate = False
    if inv_num:
        duplicate = is_duplicate(inv_num)
        
    if duplicate:
        flags.append("Duplicate Invoice")
        
    # 4. Vendor verification in database CSV
    vendor_name = ocr_data.get("vendor_name")
    vendor_exists = False
    if vendor_name:
        master_vendors = load_vendor_names()
        norm_name = normalize_name(vendor_name)
        if norm_name in master_vendors:
            vendor_exists = True
            
    if vendor_name and not vendor_exists:
        flags.append("Vendor not found in master database")
        
    # 5. Date validation
    inv_date_str = ocr_data.get("invoice_date")
    date_valid = False
    parsed_date = None
    if inv_date_str:
        date_valid, parsed_date = validate_invoice_date(inv_date_str)
        
    if inv_date_str and not date_valid:
        flags.append("Invalid or future invoice date")
        
    # 6. Amount validations
    amount = ocr_data.get("invoice_amount")
    amount_valid = False
    amount_consistent = False
    
    try:
        amount_val = float(amount) if amount is not None else 0.0
    except ValueError:
        amount_val = 0.0
        
    if amount_val > 0:
        amount_valid = True
        
    line_items = ocr_data.get("line_items", [])
    sum_line_items = 0.0
    for item in line_items:
        try:
            sum_line_items += float(item.get("amount", 0.0) or 0.0)
        except ValueError:
            pass
            
    if amount_valid:
        if not line_items:
            amount_consistent = True
        else:
            diff = abs(sum_line_items - amount_val)
            # Allow exact match, tax matching (5%, 12%, 18%, 28%), or 2% tolerance
            is_consistent = (
                diff < 2.0 or
                abs(sum_line_items * 1.18 - amount_val) < 2.0 or
                abs(sum_line_items * 1.05 - amount_val) < 2.0 or
                abs(sum_line_items * 1.12 - amount_val) < 2.0 or
                abs(sum_line_items * 1.28 - amount_val) < 2.0 or
                (amount_val > 0 and diff / amount_val < 0.02)
            )
            if is_consistent:
                amount_consistent = True
                
    if amount_val <= 0:
        flags.append("Invoice Amount is zero or negative")
    elif line_items and not amount_consistent:
        flags.append("Invoice Amount is inconsistent with line items")
        
    # 7. OCR confidence checks
    ocr_confidence = ocr_data.get("confidence_score", 1.0)
    try:
        conf_val = float(ocr_confidence)
    except ValueError:
        conf_val = 1.0
        
    if conf_val < OCR_CONFIDENCE_THRESHOLD:
        flags.append("Low OCR quality")
        
    # Status calculation
    status = "Passed" if not flags else "Failed"
    
    # Feature engineering calculation
    age_days = calculate_invoice_age_days(parsed_date) if date_valid else -1
    
    feature_vector = {
        "vendor_exists": 1 if vendor_exists else 0,
        "duplicate_invoice": 1 if duplicate else 0,
        "gst_valid": 1 if gst_valid else 0,
        "amount_consistent": 1 if amount_consistent else 0,
        "invoice_age_days": age_days,
        "invoice_amount": amount_val,
        "number_of_line_items": len(line_items),
        "ocr_confidence": conf_val,
        "missing_field_count": len(missing_fields)
    }
    
    return {
        "validation_status": status,
        "vendor_exists": vendor_exists,
        "duplicate_invoice": duplicate,
        "gst_valid": gst_valid,
        "invoice_date_valid": date_valid,
        "amount_consistent": amount_consistent,
        "missing_fields": missing_fields,
        "feature_vector": feature_vector,
        "validation_flags": flags
    }
