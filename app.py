from pathlib import Path
import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from prometheus_client import Counter, Histogram, make_asgi_app

MODEL_PATH = Path(__file__).resolve().parent / "models" / "fraud_model.joblib"
app = FastAPI(title="Real-Time Fraud Detection API", version="1.0.0",
              description="Educational demo that classifies transactions as Fraudulent or Legitimate.")
PREDICTIONS = Counter("fraud_predictions_total", "Total predictions", ["result"])
LATENCY = Histogram("fraud_prediction_seconds", "Prediction latency in seconds")
app.mount("/metrics", make_asgi_app())

class Transaction(BaseModel):
    amount: float = Field(gt=0, le=1000000)
    hour: int = Field(ge=0, le=23)
    distance_from_home: float = Field(ge=0)
    previous_failed_attempts: int = Field(ge=0, le=100)
    is_international: int = Field(ge=0, le=1)
    merchant_risk: float = Field(ge=0, le=1)

model = None
@app.on_event("startup")
def load_model():
    global model
    if MODEL_PATH.exists():
        model = joblib.load(MODEL_PATH)

@app.get("/")
def home():
    return {"message": "Real-Time Fraud Detection API is running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "healthy", "model_loaded": model is not None}

@app.post("/predict")
def predict(transaction: Transaction):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not found. Run python train.py first.")
    values = [[transaction.amount, transaction.hour, transaction.distance_from_home,
               transaction.previous_failed_attempts, transaction.is_international,
               transaction.merchant_risk]]
    with LATENCY.time():
        prediction = int(model.predict(values)[0])
        probability = float(model.predict_proba(values)[0][1])
    result = "Fraudulent" if prediction == 1 else "Legitimate"
    PREDICTIONS.labels(result=result).inc()
    return {"prediction": result, "fraud_probability": round(probability, 4)}
