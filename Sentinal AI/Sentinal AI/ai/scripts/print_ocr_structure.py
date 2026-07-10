import sys
from pathlib import Path
import os

# Disable MKLDNN
os.environ['FLAGS_use_mkldnn'] = '0'
os.environ['PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT'] = '0'

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

import fitz  # PyMuPDF
from ai.api.ocr_parser import convert_pdf_to_images, get_ocr_engine

# Generate mock PDF first
pdf_path = BASE_DIR / "outputs" / "mock_invoice.pdf"
with open(pdf_path, "rb") as f:
    pdf_bytes = f.read()

images = convert_pdf_to_images(pdf_bytes)
ocr = get_ocr_engine()
ocr_result = ocr.ocr(images[0])

print("ocr_result type:", type(ocr_result))
print("ocr_result length:", len(ocr_result))
if len(ocr_result) > 0:
    first_item = ocr_result[0]
    print("first_item type:", type(first_item))
    print("first_item structure/attributes:", dir(first_item))
    # If first_item is a dict, print keys
    if isinstance(first_item, dict):
         print("keys:", first_item.keys())
    # Try printing string representation
    try:
         print("first_item repr:", repr(first_item)[:500])
    except Exception as e:
         print("Error printing repr:", e)
