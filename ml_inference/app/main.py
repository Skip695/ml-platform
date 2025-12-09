from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel
import logging
import time
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Prometheus метрики
PREDICTION_COUNTER = Counter('ml_predictions_total', 'Total predictions made')
PREDICTION_ERRORS = Counter('ml_prediction_errors_total', 'Total prediction errors')
PREDICTION_LATENCY = Histogram('ml_prediction_duration_seconds', 'Prediction latency')

app = FastAPI(title="ML Inference Service", version="1.0.0")

class PredictionRequest(BaseModel):
    area: float
    rooms: int
    floor: int
    district: str

class PredictionResponse(BaseModel):
    predicted_price: float
    confidence: float
    model_version: str

@app.on_event("startup")
def startup():
    logger.info("ML Inference Service started")

@app.get("/")
def read_root():
    return {"service": "ML Inference", "status": "running"}

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ml_inference",
        "model_loaded": True
    }

@app.post("/predict")
def predict(request: PredictionRequest):
    """Предсказание цены"""
    PREDICTION_COUNTER.inc()
    start_time = time.time()
    
    try:
        logger.info(f"Predicting for area={request.area}, rooms={request.rooms}")
        
        # Простая модель
        price = request.area * 1000 + request.rooms * 50000
        confidence = 0.85
        
        # Немного логики для confidence
        if 30 <= request.area <= 150 and 1 <= request.rooms <= 5:
            confidence = 0.92
        
        latency = time.time() - start_time
        PREDICTION_LATENCY.observe(latency)
        
        logger.info(f"Prediction: ${price:.2f} with confidence {confidence:.2f}")
        
        return PredictionResponse(
            predicted_price=round(price, 2),
            confidence=round(confidence, 2),
            model_version="simple_1.0"
        )
        
    except Exception as e:
        PREDICTION_ERRORS.inc()
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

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
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
