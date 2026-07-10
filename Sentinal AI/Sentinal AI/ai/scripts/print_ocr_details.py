import sys
from pathlib import Path
import os
import json

os.environ['FLAGS_use_mkldnn'] = '0'
os.environ['PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT'] = '0'

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

from ai.api.ocr_parser import convert_pdf_to_images, get_ocr_engine

pdf_path = BASE_DIR / "outputs" / "mock_invoice.pdf"
with open(pdf_path, "rb") as f:
    pdf_bytes = f.read()

images = convert_pdf_to_images(pdf_bytes)
ocr = get_ocr_engine()
ocr_result = ocr.ocr(images[0])

first_item = ocr_result[0]

# Print first 5 items of each
print("Texts (first 5):", first_item["rec_texts"][:5])
print("Scores (first 5):", first_item["rec_scores"][:5])
print("Boxes (first 5):", first_item["rec_boxes"][:5])
print("Polys (first 5):", first_item["rec_polys"][:5])
