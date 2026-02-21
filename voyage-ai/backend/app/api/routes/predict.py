"""
POST /predict: single and batch prediction with optional SHAP explainability.
"""
from fastapi import APIRouter, HTTPException

from app.models.schemas import PredictRequest, PredictResponse, BatchPredictRequest, BatchPredictResponse
from app.services.predict import PredictService

router = APIRouter()
predict_service = PredictService()


@router.post("", response_model=PredictResponse)
async def predict_one(request: PredictRequest, version: str | None = None, explain: bool = False):
    traveller = request.model_dump()
    try:
        out = predict_service.predict_one(traveller, version=version, explain=explain)
        return PredictResponse(
            segment_id=out["segment_id"],
            segment_name=out["segment_name"],
            confidence=out.get("confidence"),
            shap_values=out.get("shap_values"),
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail="No trained model found. Train first.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch", response_model=BatchPredictResponse)
async def predict_batch(request: BatchPredictRequest, version: str | None = None):
    try:
        predictions = predict_service.predict_batch(request.travellers, version=version)
        return BatchPredictResponse(
            predictions=[PredictResponse(**p) for p in predictions],
            model_version=predict_service.registry.get_current_version(),
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail="No trained model found. Train first.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
