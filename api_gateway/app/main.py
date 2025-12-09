from fastapi import FastAPI, Request, HTTPException, Response
from pydantic import BaseModel
import httpx
import logging
import time
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# Настройка логгера
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Prometheus метрики
REQUEST_COUNTER = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_LATENCY = Histogram('http_request_duration_seconds', 'HTTP request latency', ['method', 'endpoint'])

app = FastAPI(title="API Gateway", version="1.0.0")

class PredictRequest(BaseModel):
    area: float
    rooms: int
    floor: int
    district: str

# Middleware для сбора метрик
@app.middleware("http")
async def collect_metrics(request: Request, call_next):
    start_time = time.time()
    
    try:
        response = await call_next(request)
        latency = time.time() - start_time
        
        REQUEST_COUNTER.labels(
            method=request.method,
            endpoint=request.url.path,
            status=response.status_code
        ).inc()
        
        REQUEST_LATENCY.labels(
            method=request.method,
            endpoint=request.url.path
        ).observe(latency)
        
        return response
        
    except Exception as e:
        latency = time.time() - start_time
        REQUEST_COUNTER.labels(
            method=request.method,
            endpoint=request.url.path,
            status=500
        ).inc()
        raise

@app.get("/")
def read_root():
    return {"message": "API Gateway for ML Platform", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "api_gateway"}

@app.post("/predict")
async def predict_price(request: PredictRequest):
    """Предсказание цены квартиры"""
    try:
        # Отправляем запрос к ML Inference
        async with httpx.AsyncClient() as client:
            ml_response = await client.post(
                "http://ml_inference:8001/predict",
                json=request.dict()
            )
            
            if ml_response.status_code == 200:
                ml_data = ml_response.json()
                
                # Пробуем сохранить
                try:
                    await client.post(
                        "http://ml_data_storage:8002/predictions",
                        json={
                            **request.dict(),
                            "predicted_price": ml_data["predicted_price"],
                            "model_version": ml_data.get("model_version", "1.0.0")
                        }
                    )
                except:
                    logger.warning("Failed to save prediction")
                
                return {
                    "predicted_price": ml_data["predicted_price"],
                    "currency": "USD",
                    "model_version": ml_data.get("model_version", "1.0.0")
                }
            else:
                # Fallback
                price = request.area * 1000 + request.rooms * 50000
                return {
                    "predicted_price": price,
                    "currency": "USD",
                    "model_version": "fallback"
                }
                
    except Exception as e:
        logger.error(f"Error: {e}")
        price = request.area * 1000 + request.rooms * 50000
        return {
            "predicted_price": price,
            "currency": "USD",
            "model_version": "error_fallback"
        }

@app.get("/predictions/history")
async def get_history():
    """Получение истории предсказаний"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://ml_data_storage:8002/predictions")
            return response.json()
    except:
        return {"error": "Cannot get history", "data": []}

# Эндпоинт для Prometheus метрик - ВАЖНО: правильный Content-Type!
@app.get("/metrics")
def metrics():
    """Prometheus metrics endpoint - returns plain text format"""
    return Response(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
