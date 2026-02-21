"""
GET /metrics: cached evaluation metrics for current (or specified) model version.
"""
from fastapi import APIRouter, HTTPException

from app.models.schemas import MetricsResponse
from app.ml.registry import ModelRegistry
from app.core.cache import cache_get, cache_set

router = APIRouter()
registry = ModelRegistry()


@router.get("", response_model=MetricsResponse)
async def get_metrics(version: str | None = None):
    cache_key = f"metrics_{version or 'current'}"
    cached = cache_get(cache_key)
    if cached is not None:
        return cached
    try:
        _, _, labels, meta, _ = registry.load(version)
        m = meta.get("metrics", {})
        n_clusters = meta.get("n_clusters", 0)
        n_clusters = int(n_clusters) if n_clusters is not None else 0
        result = MetricsResponse(
            silhouette_score=m.get("silhouette_score"),
            davies_bouldin_score=m.get("davies_bouldin_score"),
            calinski_harabasz_score=m.get("calinski_harabasz_score"),
            bic=m.get("bic"),
            aic=m.get("aic"),
            n_clusters=n_clusters,
            algorithm=meta.get("algorithm", "unknown"),
            model_version=meta.get("version"),
            elbow_scores=meta.get("elbow_scores"),
        )
        cache_set(cache_key, result)
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail="No trained model. Train first.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
