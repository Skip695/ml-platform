from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import httpx
import logging
from typing import Optional

router = APIRouter()
logger = logging.getLogger(__name__)

class PredictRequest(BaseModel):
    area: float = Field(..., gt=0, le=500, description="Площадь квартиры в м²")
    rooms: int = Field(..., gt=0, le=10, description="Количество комнат")
    floor: int = Field(..., gt=0, le=100, description="Этаж")
    district: str = Field(..., min_length=2, max_length=100, description="Район города")

class PredictResponse(BaseModel):
    predicted_price: float
    currency: str = "USD"
    model_version: str
    request_id: Optional[int] = None
    storage_mode: str = "unknown"

@router.post("/predict", response_model=PredictResponse)
async def predict_price(request: PredictRequest):
    """
    Предсказание цены квартиры
    """
    logger.info(f"Prediction request: area={request.area}, rooms={request.rooms}")
    
    try:
        # 1. Получаем предсказание от ML сервиса
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Отправляем запрос к ML Inference
            ml_response = await client.post(
                "http://ml_inference:8001/predict",
                json=request.dict()
            )
            
            if ml_response.status_code != 200:
                logger.error(f"ML service error: {ml_response.status_code}")
                # Fallback: простой расчет
                fallback_price = request.area * 1000 + request.rooms * 50000
                ml_data = {
                    "predicted_price": fallback_price,
                    "model_version": "fallback_1.0",
                    "confidence": 0.7
                }
            else:
                ml_data = ml_response.json()
                logger.info(f"ML response received: {ml_data}")
        
        # 2. Сохраняем в Data Storage (асинхронно, не ждем ответа)
        request_id = None
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                storage_response = await client.post(
                    "http://ml_data_storage:8002/predictions",
                    json={
                        **request.dict(),
                        "predicted_price": ml_data["predicted_price"],
                        "model_version": ml_data.get("model_version", "1.0.0")
                    }
                )
                
                if storage_response.status_code == 200:
                    saved_data = storage_response.json()
                    request_id = saved_data.get("id")
                    logger.info(f"Prediction saved with ID: {request_id}")
                else:
                    logger.warning(f"Failed to save prediction: {storage_response.status_code}")
        except Exception as e:
            logger.warning(f"Storage error (non-critical): {e}")
        
        # 3. Возвращаем результат
        return PredictResponse(
            predicted_price=ml_data["predicted_price"],
            currency="USD",
            model_version=ml_data.get("model_version", "1.0.0"),
            request_id=request_id,
            storage_mode="postgresql" if request_id else "unknown"
        )
        
    except httpx.RequestError as e:
        logger.error(f"Network error: {e}")
        # Fallback ответ
        fallback_price = request.area * 1000 + request.rooms * 50000
        return PredictResponse(
            predicted_price=fallback_price,
            currency="USD",
            model_version="fallback_network",
            storage_mode="error"
        )
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/predictions/history")
async def get_predictions_history(limit: int = 10):
    """Получение истории предсказаний"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(
                "http://ml_data_storage:8002/predictions",
                params={"limit": limit}
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": "Storage service error", "data": []}
                
    except Exception as e:
        return {"error": str(e), "data": []}
