"""
POST /train: trigger training. Runs synchronously; for long runs consider job queue in production.
"""
from fastapi import APIRouter, HTTPException

from app.models.schemas import TrainRequest, TrainResponse
from app.services.training import TrainingService
from app.core.cache import cache_invalidate

router = APIRouter()
training_service = TrainingService()


@router.post("", response_model=TrainResponse)
async def train(request: TrainRequest):
    try:
        result = training_service.run_training(
            dataset_path=request.dataset_path,
            algorithm=request.algorithm,
            n_clusters=request.n_clusters,
            scaler=request.scaler,
            use_umap=request.use_umap,
            run_name=request.run_name,
        )
        if result.get("status") == "completed":
            cache_invalidate(None)
        n_clusters = result.get("n_clusters")
        if n_clusters is not None and hasattr(n_clusters, "item"):
            n_clusters = int(n_clusters)
        return TrainResponse(
            status=result.get("status", "completed"),
            message=result.get("message", ""),
            run_id=result.get("run_id"),
            model_version=result.get("model_version"),
            n_clusters=int(n_clusters) if n_clusters is not None else None,
            algorithm=result.get("algorithm"),
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
