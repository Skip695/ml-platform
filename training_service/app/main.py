from fastapi import FastAPI
import redis
import logging

# Настройка логгера
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Training Service API")

# Redis connection для health check
redis_client = redis.Redis(host='ml_redis', port=6379, db=0, socket_connect_timeout=1)

@app.get("/health")
def health_check():
    """Health check для training service"""
    try:
        # Проверяем Redis
        redis_client.ping()
        
        # Проверяем Celery
        from app.tasks import app as celery_app
        insp = celery_app.control.inspect()
        active_workers = insp.active() or {}
        
        return {
            "status": "healthy",
            "service": "training_service",
            "redis": "connected",
            "celery_workers": len(active_workers),
            "timestamp": "2024-01-15T12:00:00Z"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "service": "training_service",
            "error": str(e),
            "timestamp": "2024-01-15T12:00:00Z"
        }, 503

@app.get("/")
def read_root():
    return {
        "service": "Training Service",
        "version": "1.0.0",
        "endpoints": {
            "health": "GET /health",
            "tasks": {
                "retrain_model": "Запуск переобучения модели",
                "health_check": "Health check задача",
                "generate_test_data": "Генерация тестовых данных"
            }
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003, log_level="info")
