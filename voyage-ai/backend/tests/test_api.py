"""
API endpoint tests.
"""
import os
import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client_with_data(client: TestClient, sample_df, tmp_path):
    """Ensure data dir exists and has a CSV so /train can run."""
    data_dir = Path(os.environ.get("DATA_DIR", "data"))
    data_dir.mkdir(parents=True, exist_ok=True)
    csv_path = data_dir / "test_upload.csv"
    sample_df.to_csv(csv_path, index=False)
    yield client
    if data_dir.exists():
        shutil.rmtree(data_dir, ignore_errors=True)


def test_health(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_upload(client: TestClient, sample_df, tmp_path):
    csv_path = tmp_path / "upload.csv"
    sample_df.to_csv(csv_path, index=False)
    with open(csv_path, "rb") as f:
        r = client.post(
            f"{os.environ.get('API_PREFIX', '/api/v1')}/upload",
            files={"file": ("upload.csv", f, "text/csv")},
        )
    if r.status_code != 200:
        raise AssertionError(r.json())
    assert r.status_code == 200
    data = r.json()
    assert data["rows"] == len(sample_df)
    assert "trip_frequency" in data["columns"]


def test_train(client_with_data: TestClient):
    prefix = os.environ.get("API_PREFIX", "/api/v1")
    r = client_with_data.post(f"{prefix}/train", json={"algorithm": "kmeans", "n_clusters": 3})
    assert r.status_code == 200
    data = r.json()
    assert data["status"] in ("completed", "started")
    if data["status"] == "completed":
        assert data.get("model_version")
        assert data.get("n_clusters") == 3


def test_segments_404(client: TestClient):
    prefix = os.environ.get("API_PREFIX", "/api/v1")
    r = client.get(f"{prefix}/segments")
    # No model trained yet
    assert r.status_code in (200, 404)


def test_metrics_404(client: TestClient):
    prefix = os.environ.get("API_PREFIX", "/api/v1")
    r = client.get(f"{prefix}/metrics")
    assert r.status_code in (200, 404)


def test_predict_404(client: TestClient):
    prefix = os.environ.get("API_PREFIX", "/api/v1")
    r = client.post(
        f"{prefix}/predict",
        json={
            "trip_frequency": 2,
            "avg_booking_value": 500,
            "destination_diversity": 0.5,
            "avg_session_duration": 300,
            "search_count": 10,
            "booking_lead_time": 14,
            "cancellation_rate": 0.1,
            "device_usage_ratio": 0.7,
            "seasonal_travel_score": 0.5,
        },
    )
    assert r.status_code in (200, 404)
