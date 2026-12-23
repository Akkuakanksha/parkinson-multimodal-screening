import pytest
from fastapi.testclient import TestClient
from mobile_app.main import app
from research_data.storage import get_connection

client = TestClient(app)

def test_real_handwriting_screening_endpoint_valid():
    """Verify /api/handwriting/screen endpoint processes valid real participant trajectory."""
    # Generate 50 spiral trajectory points
    import numpy as np
    t_vals = np.linspace(0, 3, 50)
    theta = 4 * np.pi * t_vals / 3
    r = 20 + 80 * (t_vals / 3)
    x_vals = 300 + r * np.cos(theta)
    y_vals = 160 + r * np.sin(theta)

    trajectory = [{"x": float(x), "y": float(y), "t": float(t * 1000)} for x, y, t in zip(x_vals, y_vals, t_vals)]

    response = client.post("/api/handwriting/screen", json={"trajectory": trajectory})
    assert response.status_code == 200
    data = response.json()

    assert data["safety_state"] == "VALID_RESULT"
    assert "calibrated_probability" in data
    assert "features_extracted" in data
    assert len(data["features_extracted"]) == 9

def test_real_handwriting_screening_insufficient_points():
    """Verify endpoint rejects empty or short (<15 points) trajectory without crashing."""
    short_trajectory = [{"x": 100.0, "y": 100.0, "t": 10.0}]
    response = client.post("/api/handwriting/screen", json={"trajectory": short_trajectory})
    assert response.status_code == 200
    data = response.json()

    assert data["safety_state"] == "UNABLE_TO_ASSESS"
    assert "reason" in data

def test_master_system_metrics_endpoint():
    """Verify system metrics API returns unchanged frozen SHA-256 model hashes."""
    response = client.get("/api/system/metrics")
    assert response.status_code == 200
    data = response.json()

    assert data["protocol_version"] == "v2.0-frozen"
    assert data["frozen_hashes"]["voice_model_sha256"] == "aee8c8f28a0231e1c1be02ed16a87d200b1f3eb4107250cb9702b13ea3f06ccb"
    assert data["frozen_hashes"]["handwriting_model_sha256"] == "d3568c34ad6020f793af85913f251a32119754d9e7c3b77cade9f91f1abd22ef"
