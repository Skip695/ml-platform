from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class PredictionCreate(BaseModel):
    area: float
    rooms: int
    floor: int
    district: str
    predicted_price: float
    model_version: Optional[str] = "1.0.0"

class PredictionResponse(BaseModel):
    id: int
    area: float
    rooms: int
    floor: int
    district: str
    predicted_price: float
    model_version: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class TrainingRecordCreate(BaseModel):
    samples_count: int
    metrics: dict
    model_version: str
    status: str = "completed"
