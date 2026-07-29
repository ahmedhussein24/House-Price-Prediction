from fastapi import APIRouter
from app.schemas.prediction import PredictionRequest, PredictionResponse
from app.services.preprocessing import request_to_dataframe
from app.services import inference

router = APIRouter()

@router.get("/health")
def health():
    return {"status": "ok"}

@router.post("/predict", response_model=PredictionResponse)
def predict(req: PredictionRequest):
    df = request_to_dataframe(req)
    price = inference.predict(df)
    return PredictionResponse(predicted_price=price)