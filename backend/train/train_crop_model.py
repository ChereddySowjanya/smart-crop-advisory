# backend/train/train_crop_model.py
"""
Train a Crop Recommender XGBoost model.
Expected input CSV columns: soil, season, rainfall, temp, market, crop
Usage:
    python train_crop_model.py --csv /path/to/crop_data.csv --output ../app/models
"""
import argparse
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier
import joblib
import os
from sklearn.metrics import accuracy_score, classification_report

def train(csv_path, out_dir, test_size=0.2, random_state=42):
    os.makedirs(out_dir, exist_ok=True)
    df = pd.read_csv(csv_path)

    # Ensure required columns
    required = {"soil","season","rainfall","temp","market","crop"}
    if not required.issubset(set(df.columns)):
        raise ValueError(f"CSV must contain columns: {required}")

    # Encode categorical
    le_soil = LabelEncoder().fit(df["soil"])
    le_season = LabelEncoder().fit(df["season"])
    le_crop = LabelEncoder().fit(df["crop"])

    df["soil_enc"] = le_soil.transform(df["soil"])
    df["season_enc"] = le_season.transform(df["season"])

    X = df[["soil_enc","season_enc","rainfall","temp","market"]].values
    y = le_crop.transform(df["crop"].values)

    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=test_size, random_state=random_state)

    clf = XGBClassifier(n_estimators=200, use_label_encoder=False, eval_metric="mlogloss")
    print("Training XGBoost model...")
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_val)
    print("Validation Accuracy:", accuracy_score(y_val, y_pred))
    print(classification_report(y_val, y_pred, target_names=le_crop.classes_))

    out_path = os.path.join(out_dir, "crop_xgb.joblib")
    joblib.dump({
        "model": clf,
        "le_soil": le_soil,
        "le_season": le_season,
        "le_crop": le_crop
    }, out_path)
