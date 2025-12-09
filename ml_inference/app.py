from fastapi import FastAPI
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="ML Inference Service", version="1.0.0")

@app.on_event("startup")
def startup():
    logger.info("✅ ML Inference Service started successfully!")

@app.get("/")
def read_root():
    return {"service": "ML Inference", "status": "running", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"status": "healthy", "service": "ml_inference"}

@app.post("/predict")
def predict(area: float, rooms: int, floor: int, district: str):
    # Простая модель
    price = area * 1000 + rooms * 50000
    return {
        "predicted_price": price,
        "model_version": "simple_1.0",
        "confidence": 0.85
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting uvicorn server...")
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
