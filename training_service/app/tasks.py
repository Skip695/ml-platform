from celery import Celery
import httpx
import pandas as pd
import pickle
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
import json
from datetime import datetime
import logging

# Настройка логгера
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Настройка Celery
app = Celery(
    'tasks',
    broker='redis://ml_redis:6379/0',
    backend='redis://ml_redis:6379/0'
)

app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='Europe/Moscow',
    enable_utc=True,
    worker_max_tasks_per_child=100,
    worker_prefetch_multiplier=1
)

@app.task(bind=True, max_retries=3)
def retrain_model(self):
    """Периодическое переобучение модели на новых данных"""
    logger.info("🚀 Starting model retraining task...")
    
    try:
        # 1. Получаем данные из Data Storage
        logger.info("Fetching training data from storage...")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "http://ml_data_storage:8002/predictions?limit=500",
                timeout=30.0
            )
            
            if response.status_code != 200:
                error_msg = f"Failed to get data: {response.status_code}"
                logger.error(error_msg)
                raise Exception(error_msg)
            
            predictions = response.json()
            logger.info(f"Retrieved {len(predictions)} predictions for training")
            
            if len(predictions) < 20:
                logger.warning(f"Not enough data for training: {len(predictions)} samples")
                return {
                    "status": "skipped",
                    "reason": "not enough data",
                    "samples_count": len(predictions)
                }
            
            # 2. Подготавливаем данные
            df = pd.DataFrame(predictions)
            logger.info(f"Data columns: {df.columns.tolist()}")
            
            # Простое преобразование района в числовой признак
            if 'district' in df.columns:
                df['district_encoded'] = pd.factorize(df['district'])[0]
            
            # Выбираем фичи
            feature_columns = ['area', 'rooms']
            if 'district_encoded' in df.columns:
                feature_columns.append('district_encoded')
            if 'floor' in df.columns:
                feature_columns.append('floor')
            
            X = df[feature_columns].values
            y = df['predicted_price'].values
            
            logger.info(f"Training data shape: X={X.shape}, y={y.shape}")
            
            # 3. Обучаем новую модель
            logger.info("Training new model...")
            model = LinearRegression()
            model.fit(X, y)
            
            # 4. Вычисляем метрики
            y_pred = model.predict(X)
            mae = mean_absolute_error(y, y_pred)
            r2 = r2_score(y, y_pred)
            
            metrics = {
                "mae": float(mae),
                "r2": float(r2),
                "samples_count": len(df),
                "feature_importance": {
                    "area": float(model.coef_[0]) if len(model.coef_) > 0 else 0,
                    "rooms": float(model.coef_[1]) if len(model.coef_) > 1 else 0
                },
                "training_date": datetime.now().isoformat()
            }
            
            logger.info(f"Training metrics: MAE={mae:.2f}, R2={r2:.3f}")
            
            # 5. Сохраняем модель
            model_version = f"model_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            model_data = {
                'model': model,
                'version': model_version,
                'metrics': metrics,
                'training_date': datetime.now().isoformat(),
                'features': feature_columns
            }
            
            # Сохраняем во временный файл
            model_filename = f"/tmp/{model_version}.pkl"
            with open(model_filename, 'wb') as f:
                pickle.dump(model_data, f)
            
            logger.info(f"Model saved to {model_filename}")
            
            # 6. Отправляем модель в ML Inference Service
            logger.info("Uploading model to ML Inference Service...")
            with open(model_filename, 'rb') as f:
                files = {'file': (f'{model_version}.pkl', f, 'application/octet-stream')}
                
                upload_response = await client.post(
                    "http://ml_inference:8001/model/upload",
                    files=files,
                    timeout=30.0
                )
            
            if upload_response.status_code == 200:
                logger.info(f"✅ Model uploaded successfully: {model_version}")
            else:
                logger.error(f"Failed to upload model: {upload_response.status_code}")
                raise Exception(f"Model upload failed: {upload_response.text}")
            
            # 7. Сохраняем запись об обучении
            training_record = {
                "samples_count": len(df),
                "metrics": metrics,
                "model_version": model_version,
                "status": "completed"
            }
            
            logger.info("Saving training record to storage...")
            record_response = await client.post(
                "http://ml_data_storage:8002/trainings",
                json=training_record,
                timeout=10.0
            )
            
            if record_response.status_code == 200:
                logger.info("✅ Training record saved")
            else:
                logger.warning(f"Failed to save training record: {record_response.status_code}")
            
            # 8. Возвращаем результат
            result = {
                "status": "success",
                "model_version": model_version,
                "metrics": metrics,
                "samples_count": len(df),
                "timestamp": datetime.now().isoformat()
            }
            
            logger.info(f"🎉 Model retraining completed: {model_version}")
            return result
            
    except Exception as e:
        logger.error(f"❌ Model retraining failed: {e}")
        
        # Сохраняем failed training record
        try:
            async with httpx.AsyncClient() as client:
                await client.post(
                    "http://ml_data_storage:8002/trainings",
                    json={
                        "samples_count": 0,
                        "metrics": {"error": str(e)},
                        "model_version": "failed",
                        "status": "failed"
                    }
                )
        except Exception as db_error:
            logger.error(f"Failed to save error record: {db_error}")
        
        # Повторяем задачу через 60 секунд
        raise self.retry(exc=e, countdown=60)

@app.task
def health_check():
    """Health check задача"""
    return {
        "status": "healthy",
        "service": "training_service",
        "timestamp": datetime.now().isoformat()
    }

@app.task
def generate_test_data(n_samples: int = 100):
    """Генерация тестовых данных"""
    try:
        import numpy as np
        from datetime import datetime, timedelta
        
        logger.info(f"Generating {n_samples} test predictions...")
        
        async with httpx.AsyncClient() as client:
            for i in range(n_samples):
                area = np.random.uniform(30, 150)
                rooms = np.random.randint(1, 5)
                price = area * 1000 + rooms * 50000 + np.random.normal(0, 10000)
                
                prediction = {
                    "area": float(area),
                    "rooms": int(rooms),
                    "floor": np.random.randint(1, 25),
                    "district": np.random.choice(["center", "north", "south", "west", "east"]),
                    "predicted_price": float(price),
                    "model_version": "test_data"
                }
                
                await client.post(
                    "http://ml_data_storage:8002/predictions",
                    json=prediction,
                    timeout=5.0
                )
                
                if (i + 1) % 10 == 0:
                    logger.info(f"Generated {i + 1}/{n_samples} test predictions")
        
        return {
            "status": "success",
            "generated": n_samples,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to generate test data: {e}")
        return {
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

# Настраиваем расписание
app.conf.beat_schedule = {
    'retrain-model-daily': {
        'task': 'app.tasks.retrain_model',
        'schedule': 86400.0,  # 24 часа
        'args': (),
    },
    'health-check-hourly': {
        'task': 'app.tasks.health_check',
        'schedule': 3600.0,  # 1 час
    },
}
