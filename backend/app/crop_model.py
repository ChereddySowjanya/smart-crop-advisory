# backend/app/crop_model.py
import numpy as np
import pandas as pd
import os
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier
import joblib
# backend/app/crop_model.py
import random

# Demo crop list
CROPS = ["Rice", "Wheat", "Maize", "Soybean", "Groundnut", "Cotton"]

def recommend_crop(soil_type, season, rainfall, temp, price_index):
    """
    Simple demo logic:
    - If season contains "kharif" → Rice
    - If season contains "rabi" → Wheat
    - Else → random crop
    """
    if season and "kharif" in season.lower():
        return "Rice"
    elif season and "rabi" in season.lower():
        return "Wheat"
    else:
        return random.choice(CROPS)


MODEL_PATH = "backend/app/models/crop_xgb.joblib"
os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

def create_synthetic_dataset(n=2000, seed=42):
    np.random.seed(seed)
    soils = ["sandy", "loamy", "clay"]
    seasons = ["kharif", "rabi", "zaid"]
    crops = ["rice", "wheat", "maize", "cotton", "groundnut"]
    rows = []
    for _ in range(n):
        soil = np.random.choice(soils)
        season = np.random.choice(seasons)
        rainfall = np.random.normal(200, 100)
        temp = np.random.normal(25, 5)
        market = np.random.uniform(0.8, 1.2)
        if season == "kharif":
            crop = np.random.choice(["rice", "maize", "cotton"], p=[0.6, 0.3, 0.1])
        elif season == "rabi":
            crop = np.random.choice(["wheat", "groundnut", "maize"], p=[0.6, 0.2, 0.2])
        else:
            crop = np.random.choice(crops)
        rows.append([soil, season, rainfall, temp, market, crop])
    df = pd.DataFrame(rows, columns=["soil", "season", "rainfall", "temp", "market", "crop"])
    return df

def train_and_save():
    df = create_synthetic_dataset()
    X = df[["soil", "season", "rainfall", "temp", "market"]].copy()
    le_soil = LabelEncoder().fit(X["soil"])
    le_season = LabelEncoder().fit(X["season"])
    X["soil_enc"] = le_soil.transform(X["soil"])
    X["season_enc"] = le_season.transform(X["season"])
    X_num = X[["soil_enc","season_enc","rainfall","temp","market"]].values
    y = LabelEncoder().fit_transform(df["crop"])
    clf = XGBClassifier(n_estimators=50, use_label_encoder=False, eval_metric="mlogloss")
    clf.fit(X_num, y)
    joblib.dump({
        "model": clf,
        "le_soil": le_soil,
        "le_season": le_season
    }, MODEL_PATH)
    print("Saved crop model to", MODEL_PATH)

def load_model():
    if not os.path.exists(MODEL_PATH):
        train_and_save()
    data = joblib.load(MODEL_PATH)
    return data

def recommend_crop(soil, season, rainfall, temp, market=1.0):
    data = load_model()
    model = data["model"]
    le_soil = data["le_soil"]
    le_season = data["le_season"]
    soil_enc = le_soil.transform([soil])[0] if soil in list(le_soil.classes_) else 0
    season_enc = le_season.transform([season])[0] if season in list(le_season.classes_) else 0
    x = np.array([[soil_enc, season_enc, float(rainfall), float(temp), float(market)]])
    pred_idx = model.predict(x)[0]
    idx_map = ["rice", "wheat", "maize", "cotton", "groundnut"]
    crop = idx_map[int(pred_idx) % len(idx_map)]
    return crop
