"""
Full ML pipeline: load -> preprocess -> cluster -> evaluate -> persist.
"""
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import logging

from app.config import get_settings
from sklearn.impute import SimpleImputer
from app.ml.preprocessing import (
    load_csv,
    impute_missing,
    detect_outliers,
    log_transform_columns,
    get_scaler,
    fit_embedding_2d,
)
from app.ml.clustering import get_clusterer as _get_clusterer
from app.ml.evaluation import evaluate_clusters, elbow_scores, suggest_k_silhouette

logger = logging.getLogger(__name__)


class Preprocessor:
    """Fit/transform pipeline: impute -> log -> outlier mask -> scale -> optional PCA."""

    def __init__(self, feature_columns: List[str], log_columns: List[str], scaler_type: str = "robust"):
        self.feature_columns = feature_columns
        self.log_columns = [c for c in log_columns if c in feature_columns]
        self.scaler_type = scaler_type
        self.scaler = get_scaler(scaler_type)
        self.imputer = None
        self.outlier_mask_ = None
        self.pca = None
        self._fitted = False

    def fit(self, df: pd.DataFrame) -> "Preprocessor":
        self.imputer = SimpleImputer(strategy="median")
        X = pd.DataFrame(
            self.imputer.fit_transform(df[self.feature_columns]),
            columns=self.feature_columns,
            index=df.index,
        )
        X = log_transform_columns(X, self.log_columns)
        self.outlier_mask_ = detect_outliers(X.values)
        X_clean = X[self.outlier_mask_]
        self.scaler.fit(X_clean)
        self._fitted = True
        return self

    def transform(self, df: pd.DataFrame, exclude_outliers: bool = False) -> Tuple[np.ndarray, np.ndarray]:
        X = pd.DataFrame(
            self.imputer.transform(df[self.feature_columns]),
            columns=self.feature_columns,
            index=df.index,
        )
        X = log_transform_columns(X, self.log_columns)
        if exclude_outliers and hasattr(self, "outlier_mask_") and self.outlier_mask_ is not None:
            X = X[self.outlier_mask_]
        return self.scaler.transform(X), np.arange(len(X)) if not exclude_outliers else np.where(self.outlier_mask_)[0]

    def fit_transform(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        self.fit(df)
        return self.transform(df, exclude_outliers=True)


class ClusterEvaluator:
    """Run evaluation metrics and optional elbow for auto k selection."""

    @staticmethod
    def evaluate(X: np.ndarray, labels: np.ndarray, model: Any = None, algorithm: str = "kmeans") -> Dict[str, float]:
        return evaluate_clusters(X, labels, model=model, algorithm=algorithm)

    @staticmethod
    def elbow(X: np.ndarray, k_range: List[int], algorithm: str = "kmeans") -> Dict[str, List[float]]:
        return elbow_scores(X, k_range, algorithm)

    @staticmethod
    def suggest_k(X: np.ndarray, k_range: List[int], algorithm: str = "kmeans") -> int:
        scores = elbow_scores(X, k_range, algorithm)
        return suggest_k_silhouette(scores["silhouette"], k_range)


def get_clusterer(algorithm: str):
    """Re-export from clustering."""
    return _get_clusterer(algorithm)
