"""
Clustering algorithms: K-Means, GMM, DBSCAN, Hierarchical, Spectral, optional DEC.
"""
import numpy as np
from typing import Optional, Tuple, Any
import logging

logger = logging.getLogger(__name__)

# Scikit-learn clusterers
from sklearn.cluster import KMeans, DBSCAN, AgglomerativeClustering, SpectralClustering
from sklearn.mixture import GaussianMixture


def kmeans_fit(X: np.ndarray, n_clusters: int, random_state: int = 42) -> Tuple[Any, np.ndarray]:
    model = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    labels = model.fit_predict(X)
    return model, labels


def gmm_fit(X: np.ndarray, n_clusters: int, random_state: int = 42) -> Tuple[Any, np.ndarray]:
    model = GaussianMixture(n_components=n_clusters, random_state=random_state, covariance_type="full")
    model.fit(X)
    labels = model.predict(X)
    return model, labels


def dbscan_fit(X: np.ndarray, eps: float = 0.5, min_samples: int = 5) -> Tuple[Any, np.ndarray]:
    model = DBSCAN(eps=eps, min_samples=min_samples)
    labels = model.fit_predict(X)
    return model, labels


def hierarchical_fit(X: np.ndarray, n_clusters: int, linkage: str = "ward") -> Tuple[Any, np.ndarray]:
    model = AgglomerativeClustering(n_clusters=n_clusters, linkage=linkage)
    labels = model.fit_predict(X)
    return model, labels


def spectral_fit(X: np.ndarray, n_clusters: int, random_state: int = 42) -> Tuple[Any, np.ndarray]:
    model = SpectralClustering(
        n_clusters=n_clusters,
        affinity="nearest_neighbors",
        n_neighbors=10,
        random_state=random_state,
    )
    labels = model.fit_predict(X)
    return model, labels


def dec_fit(X: np.ndarray, n_clusters: int, random_state: int = 42) -> Tuple[Any, np.ndarray]:
    """Deep Embedded Clustering: autoencoder latent + KMeans. Optional PyTorch."""
    try:
        from .dec import fit_dec
        return fit_dec(X, n_clusters, random_state)
    except ImportError:
        logger.warning("DEC not available; falling back to K-Means on raw features.")
        return kmeans_fit(X, n_clusters, random_state)


def get_clusterer(algorithm: str):
    """Return (fit_fn, supports_predict). fit_fn(X, n_clusters?) -> (model, labels)."""
    algo = algorithm.lower()
    if algo == "kmeans":
        return lambda X, n_clusters, **kw: kmeans_fit(X, n_clusters, **kw), True
    if algo == "gmm":
        return lambda X, n_clusters, **kw: gmm_fit(X, n_clusters, **kw), True
    if algo == "dbscan":
        return lambda X, n_clusters=None, **kw: dbscan_fit(X, **kw), False  # no predict for out-of-sample
    if algo == "hierarchical":
        return lambda X, n_clusters, **kw: hierarchical_fit(X, n_clusters, **kw), False
    if algo == "spectral":
        return lambda X, n_clusters, **kw: spectral_fit(X, n_clusters, **kw), False
    if algo == "dec":
        return lambda X, n_clusters, **kw: dec_fit(X, n_clusters, **kw), True
    raise ValueError(f"Unknown algorithm: {algorithm}")
