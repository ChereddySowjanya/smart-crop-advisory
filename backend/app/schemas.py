# backend/app/schemas.py
from pydantic import BaseModel
from typing import Optional

class FarmerCreate(BaseModel):
    name: Optional[str]
    phone: Optional[str]
    location: Optional[str]
    soil_type: Optional[str]
    land_size: Optional[float] = 0.0

class FarmerOut(BaseModel):
    id: int
    name: Optional[str]
    phone: Optional[str]
    location: Optional[str]
    soil_type: Optional[str]
    land_size: Optional[float]

    class Config:
        orm_mode = True

class CropRequest(BaseModel):
    soil_type: str
    season: str
    rainfall_mm_last_month: float
    avg_temp_c: float
    market_price_index: Optional[float] = 1.0
