"""
Analytics API: cluster heatmap, correlation, feature distribution, cluster sizes, UMAP scatter, SHAP.
"""
from fastapi import APIRouter, HTTPException, Query

from app.services import analytics as analytics_service

router = APIRouter()


@router.get("/cluster-heatmap")
async def get_cluster_heatmap(version: str | None = None):
    """Z-score normalized cluster × feature heatmap data."""
    try:
        return analytics_service.compute_cluster_heatmap(version)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/correlation")
async def get_correlation(version: str | None = None):
    """Feature × feature Pearson correlation matrix."""
    try:
        return analytics_service.compute_correlation_matrix(version)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/feature-distribution")
async def get_feature_distribution(
    feature: str = Query(..., description="Feature name"),
    version: str | None = None,
):
    """Per-cluster distribution (min, q25, median, q75, max, mean) for one feature."""
    try:
        return analytics_service.compute_feature_distribution(feature, version)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cluster-sizes")
async def get_cluster_sizes(version: str | None = None):
    """Cluster ID vs count (and display labels)."""
    try:
        return analytics_service.compute_cluster_sizes(version)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/umap-scatter")
async def get_umap_scatter(version: str | None = None):
    """2D embedding points with cluster_id and optional trip_frequency, avg_booking_value."""
    try:
        return analytics_service.get_umap_scatter_data(version)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/shap")
async def get_shap(version: str | None = None):
    """Top-5 feature importance per cluster (discriminative power)."""
    try:
        out = analytics_service.compute_shap_if_available(version)
        if out is None:
            raise HTTPException(status_code=503, detail="Feature importance not available for this model.")
        return out
    except HTTPException:
        raise
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
