"""
Config-driven application settings. Loaded from environment variables.
"""
from functools import lru_cache
from pathlib import Path
from typing import List, Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration. Override via .env or environment."""

    app_name: str = "Voyage AI"
    debug: bool = Field(default=False, description="Enable debug mode")
    log_level: str = Field(default="INFO", description="Logging level")

    # API
    api_prefix: str = "/api/v1"

    # Paths
    data_dir: Path = Field(default=Path("data"), description="Directory for uploaded CSVs")
    model_dir: Path = Field(default=Path("models"), description="Persisted model artifacts")
    mlflow_tracking_uri: Optional[str] = Field(default=None, description="MLflow tracking URI")
    mlflow_experiment_name: str = Field(default="voyage_segmentation", description="MLflow experiment")

    # Clustering defaults
    default_algorithm: str = Field(default="kmeans", description="Default clustering algorithm")
    max_clusters: int = Field(default=10, ge=2, le=20, description="Max clusters for auto-selection")
    min_clusters: int = Field(default=2, ge=2, le=10, description="Min clusters")
    umap_n_neighbors: int = Field(default=15, ge=2, le=100)
    umap_min_dist: float = Field(default=0.1, ge=0.0, le=1.0)
    pca_components: int = Field(default=8, ge=2, le=20)

    # Feature config
    feature_columns: List[str] = Field(
        default_factory=lambda: [
            "trip_frequency",
            "avg_booking_value",
            "destination_diversity",
            "avg_session_duration",
            "search_count",
            "booking_lead_time",
            "cancellation_rate",
            "device_usage_ratio",
            "seasonal_travel_score",
        ],
        description="Expected CSV columns for clustering",
    )
    log_transform_columns: List[str] = Field(
        default_factory=lambda: ["avg_booking_value", "search_count", "avg_session_duration"],
        description="Columns to log-transform for skew",
    )
    scaler_type: str = Field(default="robust", description="robust or standard")

    # Caching
    cache_ttl_seconds: int = Field(default=300, description="In-memory cache TTL for segments/metrics")
    redis_url: Optional[str] = Field(default=None, description="Redis URL for distributed cache")

    # Workers
    background_train_timeout: int = Field(default=600, description="Max seconds for background training")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Cached settings access."""
    return Settings()
