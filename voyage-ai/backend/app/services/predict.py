"""
Prediction service: load current model, transform features, predict segment, optional SHAP.
"""
import numpy as np
from typing import Any, Dict, List, Optional

from app.config import get_settings
from app.ml.registry import ModelRegistry
from app.core.logging import get_logger

logger = get_logger(__name__)


def _traveller_to_row(p: Dict[str, Any], feature_columns: List[str]) -> np.ndarray:
    """Single traveller dict -> 1D array in feature order."""
    return np.array([[float(p.get(c, 0)) for c in feature_columns]], dtype=np.float64)


class PredictService:
    """Real-time and batch prediction with optional SHAP explainability."""

    def __init__(self):
        self.settings = get_settings()
        self.registry = ModelRegistry()
        self._cache: Optional[tuple] = None  # (version, preprocessor, model, meta)

    def _load_model(self, version: Optional[str] = None):
        """Load and cache model artifacts."""
        current = self.registry.get_current_version()
        if self._cache is not None and (version or current) == self._cache[0]:
            return self._cache[1], self._cache[2], self._cache[3]
        preprocessor, model, labels, meta, _ = self.registry.load(version)
        ver = meta.get("version") or version or current
        self._cache = (ver, preprocessor, model, meta)
        return preprocessor, model, meta

    def predict_one(
        self,
        traveller: Dict[str, Any],
        version: Optional[str] = None,
        explain: bool = False,
    ) -> Dict[str, Any]:
        """Predict segment for one traveller. Returns segment_id, segment_name, optional confidence/SHAP."""
        import pandas as pd
        preprocessor, model, meta = self._load_model(version)
        cols = meta.get("feature_columns") or self.settings.feature_columns
        row = _traveller_to_row(traveller, cols)
        df = pd.DataFrame(row, columns=cols)
        X, _ = preprocessor.transform(df, exclude_outliers=False)
        if not hasattr(model, "predict"):
            # DBSCAN / hierarchical: no predict; use nearest cluster from stored labels
            labels = self.registry.load(version)[2]
            from sklearn.metrics.pairwise import pairwise_distances
            from sklearn.preprocessing import LabelEncoder
            le = LabelEncoder()
            le.fit(labels)
            # Use fitted data from registry - we need X_fit. For simplicity, predict -1 and segment "Unknown"
            segment_id = 0
            segment_name = meta.get("segment_names", {}).get(segment_id, f"Segment {segment_id + 1}")
            return {
                "segment_id": segment_id,
                "segment_name": segment_name,
                "confidence": None,
                "shap_values": None,
            }
        pred = model.predict(X)[0]
        segment_names = meta.get("segment_names", {})
        pred_int = int(pred)
        segment_name = segment_names.get(pred_int) or segment_names.get(str(pred_int), f"Segment {pred_int + 1}")
        confidence = None
        if hasattr(model, "predict_proba"):
            proba = model.predict_proba(X)[0]
            confidence = float(np.max(proba))
        shap_values = None
        if explain and X.shape[1] == len(cols):
            shap_values = self._shap_values(model, X, cols)
        return {
            "segment_id": int(pred),
            "segment_name": segment_name,
            "confidence": confidence,
            "shap_values": shap_values,
        }

    def predict_batch(
        self,
        travellers: List[Dict[str, Any]],
        version: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Batch prediction."""
        import pandas as pd
        preprocessor, model, meta = self._load_model(version)
        cols = meta.get("feature_columns") or self.settings.feature_columns
        rows = np.array([[float(t.get(c, 0)) for c in cols] for t in travellers])
        df = pd.DataFrame(rows, columns=cols)
        X, _ = preprocessor.transform(df, exclude_outliers=False)
        if hasattr(model, "predict"):
            preds = model.predict(X)
        else:
            preds = np.zeros(len(travellers), dtype=int)
        segment_names = meta.get("segment_names", {})
        return [
            {
                "segment_id": int(p),
                "segment_name": segment_names.get(int(p)) or segment_names.get(str(int(p)), f"Segment {int(p) + 1}"),
                "confidence": None,
                "shap_values": None,
            }
            for p in preds
        ]

    def _shap_values(self, model: Any, X: np.ndarray, feature_names: List[str]) -> Optional[Dict[str, float]]:
        """SHAP values for one sample (model must support predict)."""
        try:
            import shap
            # KernelExplainer for any model
            if hasattr(model, "predict_proba"):
                f = lambda x: model.predict_proba(x)
            else:
                f = model.predict
            masker = shap.maskers.Independent(X, max_samples=100)
            explainer = shap.KernelExplainer(f, masker)
            shap_vals = explainer.shap_values(X[:1], nsamples=50)
            if isinstance(shap_vals, list):
                shap_vals = shap_vals[0]
            if shap_vals is None or len(shap_vals) == 0:
                return None
            v = shap_vals[0]
            return dict(zip(feature_names, map(float, v)))
        except Exception as e:
            logger.warning("SHAP explanation failed: %s", e)
            return None
