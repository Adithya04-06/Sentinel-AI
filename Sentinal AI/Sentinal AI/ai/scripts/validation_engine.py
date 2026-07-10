from datetime import datetime


def validate_invoice(invoice):

    flags = []

    score = 0

    # -----------------------
    # Duplicate Invoice
    # -----------------------

    if invoice["duplicate_invoice"] == 1:
        flags.append("Duplicate Invoice")
        score += 30

    # -----------------------
    # Ghost Vendor
    # -----------------------

    if invoice["ghost_vendor"] == 1:
        flags.append("Ghost Vendor")
        score += 40

    # -----------------------
    # Inflated Invoice
    # -----------------------

    if invoice["inflated_invoice"] == 1:
        flags.append("Invoice Amount Abnormally High")
        score += 20

    # -----------------------
    # GST Check
    # -----------------------

    if invoice["gst_valid"] == 0:
        flags.append("GST Validation Failed")
        score += 25

    # -----------------------
    # Vendor Rating
    # -----------------------

    if invoice["vendor_rating"] < 2.5:
        flags.append("Poor Vendor Rating")
        score += 10

    # -----------------------
    # Night Submission
    # -----------------------

    if invoice["submission_hour"] < 6:
        flags.append("Submitted During Night Hours")
        score += 5

    score = min(score, 100)

    if score >= 70:
        level = "HIGH"

    elif score >= 40:
        level = "MEDIUM"

    else:
        level = "LOW"

    return {
        "rule_score": score,
        "rule_level": level,
        "flags": flags
    }