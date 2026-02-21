"""
Model registry: load/save pipeline artifacts and active model versioning.
"""
import json
import joblib
import numpy as np
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import logging
from datetime import datetime

from app.config import get_settings

logger = logging.getLogger(__name__)


def _convert_key(k: Any) -> str:
    """Convert any key to JSON-safe str (JSON only allows str keys for objects)."""
    if isinstance(k, str):
        return k
    if hasattr(k, "item"):
        return str(k.item())
    if isinstance(k, (int, float, bool)) or k is None:
        return str(k)
    if type(k).__name__ in ("int32", "int64", "intp", "uint32", "uint64"):
        return str(int(k))
    return str(k)


def _to_json_safe(obj: Any) -> Any:
    """Convert numpy/scalar types to native Python for JSON serialization."""
    if obj is None:
        return None
    if hasattr(obj, "item"):
        return obj.item()
    if type(obj).__name__ in ("int32", "int64", "intp", "uint32", "uint64"):
        return int(obj)
    if type(obj).__name__ in ("float32", "float64"):
        return float(obj)
    if isinstance(obj, (np.integer, np.int32, np.int64)):
        return int(obj)
    if isinstance(obj, (np.floating, np.float32, np.float64)):
        return float(obj)
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, np.ndarray):
        return [_to_json_safe(x) for x in obj.tolist()]
    if isinstance(obj, dict):
        return {_convert_key(k): _to_json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_to_json_safe(x) for x in obj]
    return obj


class ModelRegistry:
    """Persist and load preprocessor, clusterer, metadata, and 2D embedding."""

    def __init__(self, model_dir: Optional[Path] = None):
        self.model_dir = Path(model_dir or get_settings().model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self._meta_path = self.model_dir / "metadata.json"
        self._current_version: Optional[str] = None

    def _next_version(self) -> str:
        """Generate next version string (timestamp-based)."""
        return datetime.utcnow().strftime("%Y%m%d_%H%M%S")

    def save(
        self,
        preprocessor: Any,
        model: Any,
        labels: np.ndarray,
        embedding_2d: Optional[np.ndarray] = None,
        metrics: Optional[Dict[str, float]] = None,
        algorithm: str = "kmeans",
        n_clusters: int = 0,
        feature_columns: Optional[List[str]] = None,
        segment_names: Optional[Dict[int, str]] = None,
        segment_profiles: Optional[List[Dict[str, Any]]] = None,
        global_insights: Optional[List[str]] = None,
        elbow_scores: Optional[Dict[str, List[float]]] = None,
        run_id: Optional[str] = None,
        dataset_path: Optional[str] = None,
    ) -> str:
        version = self._next_version()
        base = self.model_dir / version
        base.mkdir(parents=True, exist_ok=True)
        joblib.dump(preprocessor, base / "preprocessor.joblib")
        joblib.dump(model, base / "model.joblib")
        joblib.dump(labels, base / "labels.joblib")
        if embedding_2d is not None:
            joblib.dump(embedding_2d, base / "embedding_2d.joblib")
        # Ensure JSON-serializable: convert all numpy types to native Python
        seg_names_raw = segment_names or {}
        seg_names = {str(int(k) if hasattr(k, "item") else k): str(v) for k, v in seg_names_raw.items()}
        seg_profiles = _to_json_safe(segment_profiles or [])
        meta = {
            "version": version,
            "algorithm": algorithm,
            "n_clusters": int(n_clusters),
            "metrics": _to_json_safe(metrics or {}),
            "feature_columns": list(feature_columns or []),
            "segment_names": seg_names,
            "segment_profiles": seg_profiles,
            "global_insights": list(global_insights or []),
            "elbow_scores": _to_json_safe(elbow_scores or {}),
            "run_id": run_id,
            "dataset_path": dataset_path,
        }
        # Fully convert to native types before JSON (keys must be str, values must be JSON-serializable)
        meta_clean = _to_json_safe(meta)

        def _json_default(o: Any) -> Any:
            if hasattr(o, "item"):
                return o.item()
            if type(o).__name__ in ("int32", "int64", "intp", "uint32", "uint64"):
                return int(o)
            if type(o).__name__ in ("float32", "float64"):
                return float(o)
            raise TypeError(f"Object of type {type(o).__name__} is not JSON serializable")

        with open(base / "metadata.json", "w") as f:
            json.dump(meta_clean, f, indent=2, default=_json_default)
        # Update current pointer
        self._write_current(version)
        self._current_version = version
        logger.info("Saved model version %s", version)
        return version

    def _write_current(self, version: str) -> None:
        with open(self.model_dir / "current_version.txt", "w") as f:
            f.write(version)

    def get_current_version(self) -> Optional[str]:
        if self._current_version:
            return self._current_version
        p = self.model_dir / "current_version.txt"
        if not p.exists():
            return None
        self._current_version = p.read_text().strip()
        return self._current_version

    def load(self, version: Optional[str] = None) -> Tuple[Any, Any, np.ndarray, Dict, Optional[np.ndarray]]:
        ver = version or self.get_current_version()
        if not ver:
            raise FileNotFoundError("No model version found. Train a model first.")
        base = self.model_dir / ver
        if not base.exists():
            raise FileNotFoundError(f"Model version {ver} not found.")
        preprocessor = joblib.load(base / "preprocessor.joblib")
        model = joblib.load(base / "model.joblib")
        labels = joblib.load(base / "labels.joblib")
        with open(base / "metadata.json") as f:
            meta = json.load(f)
        embedding_2d = None
        if (base / "embedding_2d.joblib").exists():
            embedding_2d = joblib.load(base / "embedding_2d.joblib")
        return preprocessor, model, labels, meta, embedding_2d
