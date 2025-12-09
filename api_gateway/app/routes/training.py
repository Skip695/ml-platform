from fastapi import APIRouter, HTTPException, BackgroundTasks
import httpx
import logging

router = APIRouter(prefix="/training", tags=["training"])
logger = logging.getLogger(__name__)

@router.post("/retrain")
async def trigger_retraining(background_tasks: BackgroundTasks):
    """
    Запуск переобучения модели в фоновом режиме
    """
    async def run_retraining():
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "http://ml_training:8003/tasks/retrain",
                    timeout=300.0  # 5 минут таймаут для обучения
                )
                return response.json()
        except Exception as e:
            logger.error(f"Retraining failed: {e}")
            return {"status": "error", "error": str(e)}
    
    # Запускаем в фоне
    background_tasks.add_task(run_retraining)
    
    return {
        "status": "started",
        "message": "Model retraining started in background",
        "estimated_time": "2-5 minutes"
    }

@router.get("/status")
async def get_training_status():
    """
    Получение статуса training service
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://ml_training:8003/health",
                timeout=5.0
            )
            return response.json()
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Training service unavailable")

@router.post("/generate-test-data")
async def generate_test_data(count: int = 100):
    """
    Генерация тестовых данных
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://ml_training:8003/tasks/generate",
                json={"n_samples": count},
                timeout=30.0
            )
            return response.json()
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"Training service error: {e}")
