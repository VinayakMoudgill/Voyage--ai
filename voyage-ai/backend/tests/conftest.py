"""
Pytest fixtures: test client, temp dirs, sample data.
"""
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

# Set env before importing app
import os
os.environ.setdefault("DATA_DIR", tempfile.mkdtemp())
os.environ.setdefault("MODEL_DIR", tempfile.mkdtemp())

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def sample_df():
    """Minimal valid CSV for clustering."""
    np.random.seed(42)
    n = 100
    return pd.DataFrame({
        "trip_frequency": np.random.exponential(2, n),
        "avg_booking_value": np.random.lognormal(6, 1, n),
        "destination_diversity": np.random.beta(2, 2, n),
        "avg_session_duration": np.random.exponential(300, n),
        "search_count": np.random.poisson(15, n),
        "booking_lead_time": np.random.exponential(30, n),
        "cancellation_rate": np.random.beta(1, 9, n),
        "device_usage_ratio": np.random.beta(2, 2, n),
        "seasonal_travel_score": np.random.beta(2, 2, n),
    })


@pytest.fixture
def csv_path(sample_df, tmp_path):
    p = tmp_path / "travellers.csv"
    sample_df.to_csv(p, index=False)
    return p
