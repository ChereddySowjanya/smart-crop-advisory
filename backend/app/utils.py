# backend/app/utils.py
import random
import datetime

def mock_market_prices(crop_name="wheat"):
    # In real usage, call Agmarknet or relevant API
    base = {
        "wheat": 2000,
        "rice": 2500,
        "maize": 1600,
        "sugarcane": 3200,
        "cotton": 4500
    }
    price = base.get(crop_name.lower(), 1500)
    noise = random.uniform(-0.05, 0.1)
    return round(price * (1 + noise), 2)

def get_today():
    return datetime.datetime.utcnow().isoformat()
