"""
Cluster evaluation: Silhouette, Davies-Bouldin, Calinski-Harabasz, BIC/AIC, elbow.
"""
import numpy as np
from typing import Dict, List, Optional, Any
import logging

from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score

logger = logging.getLogger(__name__)


def evaluate_clusters(
    X: np.ndarray,
    labels: np.ndarray,
    model: Any = None,
    algorithm: str = "kmeans",
) -> Dict[str, float]:
    """Compute all applicable metrics. labels of -1 (noise) are excluded for sklearn metrics."""
    mask = labels >= 0
    if mask.sum() < 2 or len(np.unique(labels[mask])) < 2:
        return {
            "silhouette_score": None,
            "davies_bouldin_score": None,
            "calinski_harabasz_score": None,
            "bic": None,
            "aic": None,
        }
    X_valid = X[mask]
    labels_valid = labels[mask]
    n_clusters = len(np.unique(labels_valid))

    out = {}
    try:
        out["silhouette_score"] = float(silhouette_score(X_valid, labels_valid))
    except Exception:
        out["silhouette_score"] = None
    try:
        out["davies_bouldin_score"] = float(davies_bouldin_score(X_valid, labels_valid))
    except Exception:
        out["davies_bouldin_score"] = None
    try:
        out["calinski_harabasz_score"] = float(calinski_harabasz_score(X_valid, labels_valid))
    except Exception:
        out["calinski_harabasz_score"] = None

    out["bic"] = None
    out["aic"] = None
    if model is not None and algorithm == "gmm" and hasattr(model, "bic"):
        try:
            out["bic"] = float(model.bic(X_valid))
            out["aic"] = float(model.aic(X_valid))
        except Exception:
            pass

    return out


def elbow_scores(X: np.ndarray, k_range: List[int], algorithm: str = "kmeans") -> Dict[str, List[float]]:
    """Compute inertia (and optionally silhouette) for range of k for elbow plot."""
    from sklearn.cluster import KMeans
    inertias = []
    silhouettes = []
    for k in k_range:
        if algorithm == "kmeans":
            km = KMeans(n_clusters=k, random_state=42, n_init=10)
            labels = km.fit_predict(X)
            inertias.append(float(km.inertia_))
        else:
            inertias.append(0.0)
        if len(np.unique(labels)) > 1 and (labels >= 0).all():
            try:
                silhouettes.append(float(silhouette_score(X, labels)))
            except Exception:
                silhouettes.append(0.0)
        else:
            silhouettes.append(0.0)
    return {"inertia": inertias, "silhouette": silhouettes}


def suggest_k_elbow(inertias: List[float], k_range: List[int]) -> int:
    """Simple elbow: max curvature approximation (difference of differences)."""
    if len(inertias) < 3:
        return k_range[min(1, len(k_range) - 1)]
    diffs = np.diff(inertias)
    if len(diffs) < 2:
        return k_range[1]
    second_diffs = np.abs(np.diff(diffs))
    idx = np.argmax(second_diffs) + 1
    return k_range[min(idx, len(k_range) - 1)]


def suggest_k_silhouette(silhouettes: List[float], k_range: List[int]) -> int:
    """Optimal k = argmax silhouette."""
    if not silhouettes:
        return k_range[0]
    idx = np.argmax(silhouettes)
    return k_range[idx]
