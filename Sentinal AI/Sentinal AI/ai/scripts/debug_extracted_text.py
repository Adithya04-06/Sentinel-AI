from pathlib import Path
import fitz # PyMuPDF
import sys

downloads_dir = Path("C:/Users/Manish D/Downloads")
invoices = {
    "Low Risk": downloads_dir / "Synthetic_Low_Risk_Test_Invoice.pdf",
    "Medium Risk": downloads_dir / "Synthetic_Medium_Risk_Test_Invoice.pdf",
    "High Risk": downloads_dir / "Synthetic_High_Risk_Test_Invoice.pdf"
}

for name, path in invoices.items():
    print(f"\n=== {name} TEXT ===")
    if not path.exists():
        print(f"File {path.name} not found!")
        continue
    doc = fitz.open(str(path))
    for page_idx, page in enumerate(doc):
        text = page.get_text("text")
        print(text)
    doc.close()
