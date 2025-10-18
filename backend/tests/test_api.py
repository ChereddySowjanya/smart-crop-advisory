# backend/tests/test_api.py
"""
Simple script to test the Smart Crop Advisory API endpoints.
Run backend first:
    uvicorn app.main:app --reload --port 8000
Then run:
    python backend/tests/test_api.py sample_leaf.jpg
"""
import requests
import sys
from pathlib import Path

BASE = "http://127.0.0.1:8000"

def test_health():
    r = requests.get(f"{BASE}/health")
    print("[/health]", r.status_code, r.json())

def test_recommend():
    payload = {
        "soil_type":"loamy",
        "season":"kharif",
        "rainfall_mm_last_month":150.0,
        "avg_temp_c":28.0,
        "market_price_index":1.0
    }
    r = requests.post(f"{BASE}/recommend/", json=payload)
    print("[/recommend]", r.status_code, r.json())

def test_detect(img_path):
    with open(img_path, "rb") as f:
        files = {"file": (Path(img_path).name, f, "image/jpeg")}
        r = requests.post(f"{BASE}/detect_disease/", files=files)
    print("[/detect_disease]", r.status_code, r.json())

if __name__ == "__main__":
    test_health()
    test_recommend()
    if len(sys.argv) > 1:
        test_detect(sys.argv[1])
    else:
        print("👉 To test disease detection, run: python backend/tests/test_api.py path/to/leaf.jpg")
