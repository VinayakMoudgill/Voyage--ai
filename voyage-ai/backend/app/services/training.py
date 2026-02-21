"""
Orchestrates full training pipeline: load data -> preprocess -> cluster -> evaluate -> persist -> insights.
Supports background execution and MLflow logging.
"""
import uuid
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import logging

from app.config import get_settings
from app.ml.pipeline import Preprocessor, ClusterEvaluator, get_clusterer
from app.ml.preprocessing import load_csv, fit_embedding_2d
from app.ml.registry import ModelRegistry
from app.services.insights import InsightsEngine
from app.core.logging import get_logger

logger = get_logger(__name__)


class TrainingService:
    """Run training end-to-end and optionally log to MLflow."""

    def __init__(self):
        self.settings = get_settings()
        self.registry = ModelRegistry()
        self.insights_engine = InsightsEngine(self.settings.feature_columns)
        self._jobs: Dict[str, Dict[str, Any]] = {}

    def _get_data_path(self, dataset_path: Optional[str]) -> Path:
        """Resolve CSV path: under data_dir if relative."""
        if not dataset_path:
            # Use latest CSV in data_dir if any
            data_dir = Path(self.settings.data_dir)
            if not data_dir.exists():
                raise FileNotFoundError("No data directory and no dataset_path provided.")
            csvs = list(data_dir.glob("*.csv"))
            if not csvs:
                raise FileNotFoundError("No CSV found in data_dir. Upload a dataset first.")
            return max(csvs, key=lambda p: p.stat().st_mtime)
        p = Path(dataset_path)
        if not p.is_absolute():
            p = Path(self.settings.data_dir) / p
        if not p.exists():
            raise FileNotFoundError(f"Dataset not found: {p}")
        return p

    def run_training(
        self,
        dataset_path: Optional[str] = None,
        algorithm: str = "kmeans",
        n_clusters: Optional[int] = None,
        scaler: str = "robust",
        use_umap: bool = True,
        run_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Execute full pipeline synchronously. Returns result dict with status, metrics, version.
        """
        try:
            path = self._get_data_path(dataset_path)
            df = load_csv(path, self.settings.feature_columns)
        except Exception as e:
            logger.exception("Load data failed")
            return {"status": "failed", "message": str(e), "run_id": None, "model_version": None}

        try:
            # Preprocess
            preprocessor = Preprocessor(
                self.settings.feature_columns,
                self.settings.log_transform_columns,
                scaler,
            )
            X, indices = preprocessor.fit_transform(df)
            df_clean = df.iloc[indices].reset_index(drop=True)

            # Embedding for visualization
            embed_method = "umap" if use_umap else "pca"
            embedding_2d = fit_embedding_2d(
                X,
                method=embed_method,
                n_neighbors=self.settings.umap_n_neighbors,
                min_dist=self.settings.umap_min_dist,
            )

            # Optional PCA for high-D before clustering (same X used)
            k_range = list(range(self.settings.min_clusters, min(self.settings.max_clusters + 1, len(df_clean) // 5 + 2)))
            if not k_range:
                k_range = [2, 3, 4]
            if n_clusters is None:
                n_clusters = ClusterEvaluator.suggest_k(X, k_range, algorithm)

            fit_fn, supports_predict = get_clusterer(algorithm)
            if algorithm == "dbscan":
                model, labels = fit_fn(X)
            else:
                model, labels = fit_fn(X, n_clusters=n_clusters)

            metrics = ClusterEvaluator.evaluate(X, labels, model=model, algorithm=algorithm)
            elbow_data = ClusterEvaluator.elbow(X, k_range, "kmeans")  # elbow typically for kmeans

            # Insights and segment names
            insight_result = self.insights_engine.run(X, labels, self.settings.feature_columns)
            segment_names = {int(s["segment_id"]): s["name"] for s in insight_result["segments"]}
            segment_profiles = [
                {
                    "segment_id": int(s["segment_id"]),
                    "name": str(s["name"]),
                    "size": int(s.get("size", 0)),
                    "percentage": float(s.get("percentage", 0)),
                    "profile": s.get("profile", {}),
                    "marketing_suggestions": list(s.get("marketing_suggestions", [])),
                }
                for s in insight_result["segments"]
            ]

            # MLflow
            run_id = None
            if self.settings.mlflow_tracking_uri:
                try:
                    import mlflow
                    mlflow.set_tracking_uri(self.settings.mlflow_tracking_uri)
                    mlflow.set_experiment(self.settings.mlflow_experiment_name)
                    with mlflow.start_run(run_name=run_name or f"{algorithm}_{n_clusters}") as run:
                        run_id = run.info.run_id
                        mlflow.log_params({
                            "algorithm": algorithm,
                            "n_clusters": n_clusters,
                            "scaler": scaler,
                            "use_umap": use_umap,
                        })
                        for k, v in (metrics or {}).items():
                            if v is not None:
                                mlflow.log_metric(k, v)
                except Exception as e:
                    logger.warning("MLflow logging failed: %s", e)

            # Persist
            version = self.registry.save(
                preprocessor=preprocessor,
                model=model,
                labels=labels,
                embedding_2d=embedding_2d,
                metrics=metrics,
                algorithm=algorithm,
                n_clusters=int(n_clusters) if n_clusters is not None else len(np.unique(labels[labels >= 0])),
                feature_columns=self.settings.feature_columns,
                segment_names=segment_names,
                segment_profiles=segment_profiles,
                global_insights=insight_result.get("global_insights", []),
                elbow_scores=elbow_data,
                run_id=run_id,
                dataset_path=str(path) if path else None,
            )

            n_clusters_val = int(n_clusters) if n_clusters is not None else int(len(np.unique(labels[labels >= 0])))
            return {
                "status": "completed",
                "message": "Training completed successfully",
                "run_id": run_id,
                "model_version": version,
                "n_clusters": n_clusters_val,
                "algorithm": algorithm,
                "metrics": {k: (float(v) if v is not None else None) for k, v in (metrics or {}).items()},
                "elbow": elbow_data,
            }
        except Exception as e:
            logger.exception("Training pipeline failed")
            return {"status": "failed", "message": str(e), "run_id": None, "model_version": None}

    def run_training_async(
        self,
        dataset_path: Optional[str] = None,
        algorithm: str = "kmeans",
        n_clusters: Optional[int] = None,
        scaler: str = "robust",
        use_umap: bool = True,
        run_name: Optional[str] = None,
    ) -> str:
        """Submit training job; returns job_id. Caller runs actual training in background."""
        job_id = str(uuid.uuid4())
        self._jobs[job_id] = {"status": "pending", "result": None}
        return job_id

    def set_job_result(self, job_id: str, result: Dict[str, Any]) -> None:
        self._jobs[job_id] = {"status": "completed", "result": result}

    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        return self._jobs.get(job_id)
