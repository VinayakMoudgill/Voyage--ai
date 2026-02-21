"""
Pydantic request/response models for API contracts.
"""
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TrainRequest(BaseModel):
    """Request body for triggering model training."""

    dataset_path: Optional[str] = Field(None, description="Path to CSV under data_dir (from upload)")
    algorithm: str = Field("kmeans", description="kmeans|gmm|dbscan|hierarchical|spectral|dec")
    n_clusters: Optional[int] = Field(None, ge=2, le=20, description="Fixed k; if None, auto-selected")
    scaler: str = Field("robust", description="robust|standard")
    use_umap: bool = Field(True, description="Use UMAP for 2D embedding (else PCA)")
    run_name: Optional[str] = Field(None, description="MLflow run name")


class TrainResponse(BaseModel):
    """Response after training (or job submitted)."""

    job_id: Optional[str] = None
    status: str = Field(..., description="started|completed|failed")
    message: str = ""
    run_id: Optional[str] = None
    model_version: Optional[str] = None
    n_clusters: Optional[int] = None
    algorithm: Optional[str] = None


class PredictRequest(BaseModel):
    """Single traveller feature vector for real-time prediction."""

    trip_frequency: float = Field(..., ge=0)
    avg_booking_value: float = Field(..., ge=0)
    destination_diversity: float = Field(..., ge=0, le=1)
    avg_session_duration: float = Field(..., ge=0)
    search_count: float = Field(..., ge=0)
    booking_lead_time: float = Field(..., ge=0)
    cancellation_rate: float = Field(..., ge=0, le=1)
    device_usage_ratio: float = Field(..., ge=0, le=1)
    seasonal_travel_score: float = Field(..., ge=0, le=1)


class BatchPredictRequest(BaseModel):
    """Batch prediction: list of traveller records."""

    travellers: List[Dict[str, Any]] = Field(..., min_length=1)


class PredictResponse(BaseModel):
    """Prediction result."""

    segment_id: int
    segment_name: str
    confidence: Optional[float] = None
    shap_values: Optional[Dict[str, float]] = None


class BatchPredictResponse(BaseModel):
    """Batch prediction results."""

    predictions: List[PredictResponse]
    model_version: Optional[str] = None


class SegmentInfo(BaseModel):
    """One segment (cluster) summary for GET /segments."""

    segment_id: int
    name: str
    size: int
    percentage: float
    profile: Dict[str, Any] = Field(default_factory=dict)
    marketing_suggestions: List[str] = Field(default_factory=list)


class SegmentsResponse(BaseModel):
    """Response for GET /segments."""

    segments: List[SegmentInfo]
    algorithm: str
    model_version: Optional[str] = None
    embedding_2d: Optional[List[List[float]]] = None
    labels: Optional[List[int]] = None


class MetricsResponse(BaseModel):
    """Cluster evaluation metrics."""

    silhouette_score: Optional[float] = None
    davies_bouldin_score: Optional[float] = None
    calinski_harabasz_score: Optional[float] = None
    bic: Optional[float] = None
    aic: Optional[float] = None
    n_clusters: int
    algorithm: str
    model_version: Optional[str] = None
    elbow_scores: Optional[Dict[str, List[float]]] = None


class InsightsResponse(BaseModel):
    """Business insights and automated suggestions."""

    segments: List[Dict[str, Any]]
    global_insights: List[str] = Field(default_factory=list)
    model_version: Optional[str] = None


class UploadResponse(BaseModel):
    """Response after CSV upload."""

    filename: str
    path: str
    rows: int
    columns: List[str]
    message: str = "Upload successful"
