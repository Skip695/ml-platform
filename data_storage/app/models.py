from sqlalchemy import Column, Integer, Float, String, DateTime, Text
from sqlalchemy.sql import func
from .database import Base

class Prediction(Base):
    """Модель для хранения предсказаний"""
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    area = Column(Float, nullable=False)
    rooms = Column(Integer, nullable=False)
    floor = Column(Integer, nullable=False)
    district = Column(String(100), nullable=False)
    predicted_price = Column(Float, nullable=False)
    model_version = Column(String(50), default="1.0.0")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def to_dict(self):
        """Конвертация в словарь"""
        return {
            "id": self.id,
            "area": self.area,
            "rooms": self.rooms,
            "floor": self.floor,
            "district": self.district,
            "predicted_price": self.predicted_price,
            "model_version": self.model_version,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

class ModelTraining(Base):
    """Модель для хранения информации об обучении"""
    __tablename__ = "model_trainings"
    
    id = Column(Integer, primary_key=True, index=True)
    training_date = Column(DateTime(timezone=True), server_default=func.now())
    samples_count = Column(Integer)
    metrics = Column(Text)  # JSON строка с метриками
    model_version = Column(String(50))
    status = Column(String(20), default="completed")
