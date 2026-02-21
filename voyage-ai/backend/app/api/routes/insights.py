"""
GET /insights: cached business insights and global suggestions.
"""
from fastapi import APIRouter, HTTPException

from app.models.schemas import InsightsResponse
from app.ml.registry import ModelRegistry
from app.core.cache import cache_get, cache_set

router = APIRouter()
registry = ModelRegistry()


@router.get("", response_model=InsightsResponse)
async def get_insights(version: str | None = None):
    cache_key = f"insights_{version or 'current'}"
    cached = cache_get(cache_key)
    if cached is not None:
        return cached
    try:
        _, _, _, meta, _ = registry.load(version)
        segment_profiles = meta.get("segment_profiles", [])
        global_insights = list(meta.get("global_insights", []))
        if not global_insights and segment_profiles:
            total = sum(s["size"] for s in segment_profiles)
            largest = max(segment_profiles, key=lambda s: s["size"])
            global_insights = [
                f"Travellers are grouped into {len(segment_profiles)} distinct behavioral segments.",
                f"Largest segment is \"{largest['name']}\" ({round(100.0 * largest['size'] / total, 1)}% of travellers).",
            ]
        result = InsightsResponse(
            segments=segment_profiles,
            global_insights=global_insights,
            model_version=meta.get("version"),
        )
        cache_set(cache_key, result)
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail="No trained model. Train first.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
