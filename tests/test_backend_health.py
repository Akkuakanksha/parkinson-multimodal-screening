"""
FastAPI Backend Health and Skeleton Endpoint Unit Tests.
"""
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test API root landing route."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["health"] == "/api/v1/health"


def test_health_check_endpoint():
    """Test health check endpoint status and fields."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "Smartphone Parkinson's Disease Screening API"
    assert "timestamp_utc" in data


def test_screen_skeleton_endpoint():
    """Test screening POST request skeleton behavior."""
    payload = {
        "voice_payload": {
            "sample_rate_hz": 44100,
            "duration_seconds": 3.5,
            "audio_base64": "SGVsbG8gV29ybGQ="
        },
        "drawing_tasks": [
            {
                "task_type": "archimedean_spiral",
                "points": [
                    {"x": float(i), "y": float(i * 2), "timestamp_ms": float(i * 10)}
                    for i in range(15)
                ]
            }
        ]
    }
    response = client.post("/api/v1/screen", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "screening_id" in data
    assert 0.0 <= data["fused_screening_risk_score"] <= 1.0
    assert "uncertainty_interval" in data
    assert "medical_disclaimer" in data
    assert "DOES NOT CONSTITUTE A MEDICAL DIAGNOSIS" in data["medical_disclaimer"]
