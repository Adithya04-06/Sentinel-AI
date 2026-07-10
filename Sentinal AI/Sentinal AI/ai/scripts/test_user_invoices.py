import os
import sys
import json
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR.parent
sys.path.append(str(BASE_DIR.parent))

from fastapi.testclient import TestClient
from ai.api.main import app

def clear_db():
    db_path = BASE_DIR / "data" / "invoices.db"
    if db_path.exists():
        try:
            os.remove(db_path)
            print("Cleared SQLite DB for clean run.")
        except Exception as e:
            print(f"Failed to clear SQLite DB: {e}")

def run_analysis(pdf_path: Path):
    client = TestClient(app)
    with open(pdf_path, "rb") as f:
        files = {"file": (pdf_path.name, f, "application/pdf")}
        response = client.post("/analyze", files=files)
    return response.json()

def test_all():
    downloads_dir = Path("C:/Users/Manish D/Downloads")
    
    invoices = {
        "Low Risk": downloads_dir / "Synthetic_Low_Risk_Test_Invoice.pdf",
        "Medium Risk": downloads_dir / "Synthetic_Medium_Risk_Test_Invoice.pdf",
        "High Risk": downloads_dir / "Synthetic_High_Risk_Test_Invoice.pdf"
    }
    
    for name, path in invoices.items():
        print(f"\n======================================")
        print(f"TESTING FILE: {name} ({path.name})")
        print(f"======================================")
        if not path.exists():
            print(f"File {path} does not exist!")
            continue
            
        clear_db()
        try:
            result = run_analysis(path)
            print(json.dumps(result, indent=2))
        except Exception as e:
            print(f"Error analyzing {name}: {e}")

if __name__ == "__main__":
    test_all()
