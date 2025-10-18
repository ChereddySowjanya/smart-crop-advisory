# backend/app/main.py
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import os
import pathlib

from . import db, schemas, utils, crop_model, disease_model
from .db import SessionLocal, init_db, Farmer

# Initialize FastAPI
app = FastAPI(title="Smart Crop Advisory API")
init_db()

# Define base directory
BASE_DIR = pathlib.Path(__file__).parent

# Mount static files (so /static/index.html works)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

# Uploads folder
UPLOAD_DIR = BASE_DIR / "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# Dependency: get DB session
def get_db():
    dbsession = SessionLocal()
    try:
        yield dbsession
    finally:
        dbsession.close()


# ---------- API ROUTES ----------

@app.post("/farmer/", response_model=schemas.FarmerOut)
def create_farmer(farmer: schemas.FarmerCreate, db: Session = Depends(get_db)):
    new = Farmer(name=farmer.name, phone=farmer.phone, location=farmer.location,
                 soil_type=farmer.soil_type, land_size=farmer.land_size)
    db.add(new)
    db.commit()
    db.refresh(new)
    return new


@app.get("/farmer/{farmer_id}", response_model=schemas.FarmerOut)
def get_farmer(farmer_id: int, db: Session = Depends(get_db)):
    f = db.query(Farmer).filter(Farmer.id == farmer_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Farmer not found")
    return f


@app.post("/recommend/")
def recommend_crop(req: schemas.CropRequest):
    crop = crop_model.recommend_crop(req.soil_type, req.season, req.rainfall_mm_last_month,
                                     req.avg_temp_c, req.market_price_index)
    price = utils.mock_market_prices(crop)
    return {"recommended_crop": crop, "expected_market_price": price}


@app.post("/detect_disease/")
async def detect_disease(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1]
    save_path = UPLOAD_DIR / f"img_{os.urandom(6).hex()}{ext}"
    with open(save_path, "wb") as f:
        content = await file.read()
        f.write(content)
    result = disease_model.predict_from_image(save_path)
    return result


@app.get("/demo")
def demo_page():
    index_file = BASE_DIR / "static" / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="index.html not found in static/")
    with open(index_file, "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())


@app.get("/health")
def health():
    return {"status": "ok", "time": utils.get_today()}

