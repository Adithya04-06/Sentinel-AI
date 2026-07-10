import sys
import json
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

from fastapi.testclient import TestClient
from ai.api.main import app

def test_high_risk():
    client = TestClient(app)
    pdf_path = BASE_DIR / "outputs" / "high_risk_invoice.pdf"
    
    with open(pdf_path, "rb") as f:
        files = {"file": ("high_risk_invoice.pdf", f, "application/pdf")}
        response = client.post("/analyze", files=files)
        
    print("STATUS:", response.status_code)
    print(json.dumps(response.json(), indent=2))

if __name__ == "__main__":
    test_high_risk()
