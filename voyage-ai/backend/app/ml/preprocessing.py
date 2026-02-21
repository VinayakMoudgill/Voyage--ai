"""
Data preprocessing: imputation, outlier handling, scaling, log transform, PCA/UMAP.
"""
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.impute import SimpleImputer
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.decomposition import PCA
import logging
from typing import List, Optional, Tuple

logger = logging.getLogger(__name__)

# Try UMAP; fallback to PCA for 2D
try:
    import umap
    HAS_UMAP = True
except ImportError:
    HAS_UMAP = False


# Optional aliases: CSV header -> expected feature name (for user-friendly CSVs)
COLUMN_ALIASES = {
    "booking_value": "avg_booking_value",
    "avg_booking": "avg_booking_value",
    "cancellation": "cancellation_rate",
    "cancellatic_avg": "cancellation_rate",
    "session_duration": "avg_session_duration",
    "sessic_device": "device_usage_ratio",
    "avg_session": "avg_session_duration",
    "device_ratio": "device_usage_ratio",
    "destination": "destination_diversity",
    "use_destination": "destination_diversity",
    "search_count": "search_count",
    "search_co": "search_count",
    "seasonal": "seasonal_travel_score",
    "seasonal_avg": "seasonal_travel_score",
    "booking_lead": "booking_lead_time",
    "booking_id": "booking_lead_time",
    "trip_freq": "trip_frequency",
}


def load_csv(path: Path, columns: Optional[List[str]] = None) -> pd.DataFrame:
    """Load CSV and ensure required columns exist. Rename columns using aliases if needed."""
    df = pd.read_csv(path)
    if columns:
        # Try to map existing columns to expected names via aliases
        rename = {}
        for col in list(df.columns):
            col_stripped = col.strip()
            if col_stripped in columns:
                continue
            if col_stripped in COLUMN_ALIASES and COLUMN_ALIASES[col_stripped] in columns:
                rename[col] = COLUMN_ALIASES[col_stripped]
        if rename:
            df = df.rename(columns=rename)
        missing = set(columns) - set(df.columns)
        if missing:
            raise ValueError(f"Missing columns: {list(missing)}. Expected: {columns}")
        df = df[columns].copy()
    return df


def impute_missing(df: pd.DataFrame, strategy: str = "median") -> pd.DataFrame:
    """Fill missing values with column median (or mean)."""
    imp = SimpleImputer(strategy=strategy)
    df = pd.DataFrame(imp.fit_transform(df), columns=df.columns, index=df.index)
    return df


def detect_outliers(df: pd.DataFrame, contamination: float = 0.05) -> np.ndarray:
    """Return boolean mask: True = inlier. Uses Isolation Forest."""
    iso = IsolationForest(contamination=contamination, random_state=42)
    preds = iso.fit_predict(df)
    return preds == 1


def log_transform_columns(df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
    """Log1p transform specified columns to reduce skew."""
    out = df.copy()
    for col in columns:
        if col in out.columns and out[col].min() >= 0:
            out[col] = np.log1p(out[col])
    return out


def get_scaler(scaler_type: str):
    """Return scaler instance: 'standard' or 'robust'."""
    if scaler_type == "standard":
        return StandardScaler()
    return RobustScaler()


def fit_embedding_2d(X: np.ndarray, method: str = "umap", n_neighbors: int = 15, min_dist: float = 0.1) -> np.ndarray:
    """Reduce to 2D for visualization. method in ('umap', 'pca')."""
    if method == "umap" and HAS_UMAP:
        reducer = umap.UMAP(n_components=2, n_neighbors=n_neighbors, min_dist=min_dist, random_state=42)
        return reducer.fit_transform(X)
    # PCA fallback
    pca = PCA(n_components=2, random_state=42)
    return pca.fit_transform(X)
