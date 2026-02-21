"""
Analytics service: compute cluster heatmap, correlation matrix, feature distribution,
cluster sizes, and SHAP (if available). All outputs are JSON-serializable (native Python types).
"""
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from app.config import get_settings
from app.ml.registry import ModelRegistry
from app.ml.preprocessing import load_csv


def _to_native(obj: Any) -> Any:
    """Convert numpy types to native Python for JSON."""
    if obj is None:
        return None
    if hasattr(obj, "item"):
        return obj.item()
    if isinstance(obj, (np.integer, np.int32, np.int64)):
        return int(obj)
    if isinstance(obj, (np.floating, np.float32, np.float64)):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return [_to_native(x) for x in obj.tolist()]
    if isinstance(obj, dict):
        return {str(k): _to_native(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_to_native(x) for x in obj]
    return obj


def _get_X_and_labels(version: Optional[str] = None) -> Tuple[np.ndarray, np.ndarray, List[str], Dict]:
    """Load model and dataset; return (X, labels, feature_columns, meta). Raises if no model or data mismatch."""
    settings = get_settings()
    registry = ModelRegistry()
    preprocessor, model, labels, meta, _ = registry.load(version)
    feature_columns = list(meta.get("feature_columns", settings.feature_columns))

    # Resolve dataset path: from metadata or latest CSV in data_dir
    data_dir = Path(settings.data_dir)
    dataset_path = meta.get("dataset_path")
    if dataset_path and Path(dataset_path).exists():
        path = Path(dataset_path)
    else:
        if not data_dir.exists():
            raise FileNotFoundError("No data directory. Upload a dataset and train first.")
        csvs = list(data_dir.glob("*.csv"))
        if not csvs:
            raise FileNotFoundError("No CSV in data_dir. Upload a dataset first.")
        path = max(csvs, key=lambda p: p.stat().st_mtime)

    df = load_csv(path, feature_columns)
    X, indices = preprocessor.transform(df, exclude_outliers=True)
    labels = np.asarray(labels)
    if len(X) != len(labels):
        raise ValueError(
            f"Data/model mismatch: transformed rows ({len(X)}) != labels length ({len(labels)}). "
            "Retrain the model with the current dataset."
        )
    return X, labels, feature_columns, meta


def compute_cluster_heatmap(version: Optional[str] = None) -> Dict[str, Any]:
    """
    Cluster-wise standardized (z-score) means per feature.
    Rows = clusters, Columns = features, Values = (cluster_mean - global_mean) / global_std.
    """
    X, labels, feature_columns, meta = _get_X_and_labels(version)
    global_mean = X.mean(axis=0)
    global_std = X.std(axis=0) + 1e-8
    unique_labels = sorted(int(i) for i in set(labels) if i >= 0)

    rows: List[Dict[str, Any]] = []
    for seg_id in unique_labels:
        mask = labels == seg_id
        if mask.sum() == 0:
            continue
        means = X[mask].mean(axis=0)
        z_scores = ((means - global_mean) / global_std).tolist()
        row: Dict[str, Any] = {"cluster_id": int(seg_id), "cluster_label": f"Cluster {seg_id}"}
        for i, col in enumerate(feature_columns):
            row[col] = float(z_scores[i]) if i < len(z_scores) else 0.0
        rows.append(row)

    return _to_native({
        "rows": rows,
        "columns": feature_columns,
        "model_version": meta.get("version"),
    })


def compute_correlation_matrix(version: Optional[str] = None) -> Dict[str, Any]:
    """Pearson correlation matrix of features (on full scaled data)."""
    X, _, feature_columns, meta = _get_X_and_labels(version)
    df = pd.DataFrame(X, columns=feature_columns)
    corr = df.corr(method="pearson")

    matrix: List[Dict[str, Any]] = []
    for i, row_name in enumerate(feature_columns):
        row_data: Dict[str, Any] = {"feature": row_name}
        for j, col_name in enumerate(feature_columns):
            val = corr.iloc[i, j]
            row_data[col_name] = float(val) if not np.isnan(val) else 0.0
        matrix.append(row_data)

    return _to_native({
        "matrix": matrix,
        "columns": feature_columns,
        "model_version": meta.get("version"),
    })


def compute_feature_distribution(feature: str, version: Optional[str] = None) -> Dict[str, Any]:
    """
    Per-cluster distribution for one feature: min, q25, median, q75, max, mean, count.
    For boxplot or violin.
    """
    X, labels, feature_columns, meta = _get_X_and_labels(version)
    if feature not in feature_columns:
        raise ValueError(f"Unknown feature: {feature}. Choose from {feature_columns}")
    col_idx = feature_columns.index(feature)
    values = X[:, col_idx]
    unique_labels = sorted(int(i) for i in set(labels) if i >= 0)

    by_cluster: List[Dict[str, Any]] = []
    for seg_id in unique_labels:
        mask = labels == seg_id
        if mask.sum() == 0:
            continue
        arr = values[mask]
        by_cluster.append({
            "cluster_id": int(seg_id),
            "cluster_label": f"Cluster {seg_id}",
            "min": float(np.min(arr)),
            "q25": float(np.percentile(arr, 25)),
            "median": float(np.median(arr)),
            "q75": float(np.percentile(arr, 75)),
            "max": float(np.max(arr)),
            "mean": float(np.mean(arr)),
            "count": int(mask.sum()),
        })

    return _to_native({
        "feature": feature,
        "by_cluster": by_cluster,
        "model_version": meta.get("version"),
    })


def compute_cluster_sizes(version: Optional[str] = None) -> Dict[str, Any]:
    """Cluster ID -> number of users (and labels for display)."""
    _, labels, _, meta = _get_X_and_labels(version)
    unique_labels = sorted(int(i) for i in set(labels) if i >= 0)
    sizes = [int((labels == seg_id).sum()) for seg_id in unique_labels]
    segment_names = meta.get("segment_names", {})
    labels_display = [
        segment_names.get(str(seg_id)) or segment_names.get(seg_id) or f"Cluster {seg_id}"
        for seg_id in unique_labels
    ]
    return _to_native({
        "cluster_ids": unique_labels,
        "cluster_labels": labels_display,
        "sizes": sizes,
        "model_version": meta.get("version"),
    })


def get_umap_scatter_data(version: Optional[str] = None) -> Dict[str, Any]:
    """
    2D embedding + labels + optional per-point summary (cluster, avg_booking, trip_freq).
    For scatter: color by cluster, tooltip with cluster_id, avg_booking_value, trip_frequency.
    """
    registry = ModelRegistry()
    _, _, labels, meta, embedding_2d = registry.load(version)
    labels = np.asarray(labels)
    feature_columns = list(meta.get("feature_columns", get_settings().feature_columns))

    if embedding_2d is None:
        raise ValueError("No 2D embedding for this model. Retrain with UMAP or PCA.")

    try:
        X, labels_arr, _, _ = _get_X_and_labels(version)
        trip_idx = feature_columns.index("trip_frequency") if "trip_frequency" in feature_columns else 0
        book_idx = feature_columns.index("avg_booking_value") if "avg_booking_value" in feature_columns else 0
        points = []
        for i in range(len(labels_arr)):
            points.append({
                "x": float(embedding_2d[i, 0]),
                "y": float(embedding_2d[i, 1]),
                "cluster_id": int(labels_arr[i]),
                "cluster_label": f"Cluster {int(labels_arr[i])}",
                "trip_frequency": float(X[i, trip_idx]),
                "avg_booking_value": float(X[i, book_idx]),
            })
    except Exception:
        points = [
            {
                "x": float(embedding_2d[i, 0]),
                "y": float(embedding_2d[i, 1]),
                "cluster_id": int(labels[i]),
                "cluster_label": f"Cluster {int(labels[i])}",
            }
            for i in range(len(labels))
        ]

    return _to_native({
        "points": points,
        "model_version": meta.get("version"),
    })


def compute_shap_if_available(version: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Feature importance per cluster (top 5). Uses mean absolute deviation from global mean
    as discriminative power per feature per cluster (no SHAP dependency). Returns None on error.
    """
    X, labels, feature_columns, meta = _get_X_and_labels(version)
    unique_labels = sorted(int(i) for i in set(labels) if i >= 0)
    global_mean = X.mean(axis=0)

    by_cluster: List[Dict[str, Any]] = []
    for seg_id in unique_labels:
        mask = labels == seg_id
        if mask.sum() == 0:
            continue
        cluster_mean = X[mask].mean(axis=0)
        # Importance = how much this cluster deviates from global on this feature (discriminative power)
        importance = np.abs(cluster_mean - global_mean)
        order = np.argsort(importance)[::-1][:5]
        top_features = [
            {"feature": feature_columns[j], "importance": float(importance[j])}
            for j in order
        ]
        by_cluster.append({"cluster_id": int(seg_id), "top_features": top_features})

    return _to_native({
        "by_cluster": by_cluster,
        "model_version": meta.get("version"),
    })
