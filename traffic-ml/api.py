from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from fallback import router as fallback_router
from predictor import load_model, predict_travel_time

app = FastAPI(title="Traffic AI Microservice")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

try:
    model = load_model()
    print("ML Model loaded successfully.")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None

app.include_router(fallback_router)


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None}


class TrafficQuery(BaseModel):
    src_lat: float
    src_lon: float
    dest_lat: float
    dest_lon: float
    hod: int


@app.post("/predict")
def predict(query: TrafficQuery):
    if model is None:
        raise HTTPException(status_code=500, detail="Model failed to load on server start.")
    try:
        return predict_travel_time(model, **query.model_dump())
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")
