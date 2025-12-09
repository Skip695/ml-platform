from sqlalchemy.orm import Session
from sqlalchemy import func
from . import models, schemas
from typing import List, Optional

def create_prediction(db: Session, prediction: schemas.PredictionCreate):
    """Создание записи предсказания"""
    db_prediction = models.Prediction(**prediction.dict())
    db.add(db_prediction)
    db.commit()
    db.refresh(db_prediction)
    return db_prediction

def get_predictions(db: Session, skip: int = 0, limit: int = 100):
    """Получение списка предсказаний"""
    return db.query(models.Prediction)\
             .order_by(models.Prediction.created_at.desc())\
             .offset(skip)\
             .limit(limit)\
             .all()

def get_prediction_count(db: Session):
    """Получение количества предсказаний"""
    return db.query(func.count(models.Prediction.id)).scalar()

def get_prediction_by_id(db: Session, prediction_id: int):
    """Получение предсказания по ID"""
    return db.query(models.Prediction)\
             .filter(models.Prediction.id == prediction_id)\
             .first()
