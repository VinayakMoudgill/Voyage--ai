"""
GET /segments: cached segment list with profiles, 2D embedding, and labels.
"""
from fastapi import APIRouter, HTTPException

from app.models.schemas import SegmentsResponse, SegmentInfo
from app.ml.registry import ModelRegistry
from app.services.insights import InsightsEngine
from app.core.cache import cache_get, cache_set
from app.config import get_settings

router = APIRouter()
registry = ModelRegistry()
settings = get_settings()
insights_engine = InsightsEngine(settings.feature_columns)


@router.get("", response_model=SegmentsResponse)
async def get_segments(version: str | None = None):
    cache_key = f"segments_{version or 'current'}"
    cached = cache_get(cache_key)
    if cached is not None:
        return cached
    try:
        _, _, labels, meta, embedding_2d = registry.load(version)
        segment_profiles = meta.get("segment_profiles", [])
        if segment_profiles:
            segments = [
                SegmentInfo(
                    segment_id=int(p["segment_id"]) if p.get("segment_id") is not None else 0,
                    name=p["name"],
                    size=int(p.get("size", 0)),
                    percentage=float(p.get("percentage", 0)),
                    profile=p.get("profile", {}),
                    marketing_suggestions=p.get("marketing_suggestions", []),
                )
                for p in segment_profiles
            ]
        else:
            segment_names = meta.get("segment_names", {})
            unique_labels = sorted(int(i) for i in set(labels) if i >= 0)
            total = int(sum(1 for l in labels if l >= 0))
            segments = [
                SegmentInfo(
                    segment_id=int(seg_id),
                    name=segment_names.get(seg_id) or segment_names.get(str(seg_id), f"Segment {seg_id + 1}"),
                    size=int((labels == seg_id).sum()),
                    percentage=round(100.0 * int((labels == seg_id).sum()) / total, 1) if total else 0,
                    profile={},
                    marketing_suggestions=[],
                )
                for seg_id in unique_labels
            ]
        # Convert numpy types to native Python for JSON serialization
        labels_list = [int(x) for x in labels]
        embedding_list = [[float(x) for x in row] for row in embedding_2d] if embedding_2d is not None else None
        result = SegmentsResponse(
            segments=segments,
            algorithm=meta.get("algorithm", "unknown"),
            model_version=meta.get("version"),
            embedding_2d=embedding_list,
            labels=labels_list,
        )
        cache_set(cache_key, result)
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail="No trained model. Train first.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
