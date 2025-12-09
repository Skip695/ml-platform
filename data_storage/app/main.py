from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
from typing import List
import logging
import time
from datetime import datetime
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Prometheus метрики
DB_OPERATIONS = Counter('db_operations_total', 'Total database operations', ['operation'])
DB_LATENCY = Histogram('db_operation_duration_seconds', 'Database operation latency')

app = FastAPI(title="Data Storage Service", version="1.0.0")

# In-memory хранилище
predictions = []

class PredictionCreate(BaseModel):
    area: float
    rooms: int
    floor: int
    district: str
    predicted_price: float
    model_version: str = "1.0.0"

class PredictionResponse(BaseModel):
    id: int
    area: float
    rooms: int
    floor: int
    district: str
    predicted_price: float
    model_version: str
    created_at: str

@app.on_event("startup")
def startup():
    logger.info("Data Storage Service started")

@app.get("/")
def read_root():
    return {"service": "Data Storage", "count": len(predictions)}

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "data_storage",
        "predictions_count": len(predictions)
    }

@app.post("/predictions")
def create_prediction(prediction: PredictionCreate):
    """Создание предсказания"""
    DB_OPERATIONS.labels(operation='create').inc()
    start_time = time.time()
    
    try:
        pred_id = len(predictions) + 1
        pred_data = {
            "id": pred_id,
            **prediction.dict(),
            "created_at": datetime.now().isoformat()
        }
        predictions.append(pred_data)
        
        latency = time.time() - start_time
        DB_LATENCY.observe(latency)
        
        logger.info(f"Prediction saved: ID={pred_id}")
        return pred_data
    except Exception as e:
        logger.error(f"Failed to save: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/predictions")
def get_predictions():
    """Получение всех предсказаний"""
    DB_OPERATIONS.labels(operation='read').inc()
    start_time = time.time()
    
    result = predictions
    latency = time.time() - start_time
    DB_LATENCY.observe(latency)
    
    return result

@app.get("/predictions/count")
def count_predictions():
    """Количество предсказаний"""
    DB_OPERATIONS.labels(operation='count').inc()
    return {"count": len(predictions)}

# Эндпоинт для Prometheus метрик
@app.get("/metrics")
def metrics():
    """Prometheus metrics endpoint - returns plain text format"""
    return Response(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002, log_level="info")
