import pytest
from fastapi.testclient import TestClient
from mobile_app.main import app
from research_data.storage import get_connection

client = TestClient(app)

def get_db_counts():
    """Returns exact record count in participants, sessions, and clinical_assessments."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        c_part = cursor.execute("SELECT COUNT(*) FROM participants").fetchone()[0]
        c_sess = cursor.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
        c_assess = cursor.execute("SELECT COUNT(*) FROM clinical_assessments").fetchone()[0]
        return c_part, c_sess, c_assess
    finally:
        conn.close()

def test_synthetic_voice_healthy_endpoint():
    """Verify synthetic healthy voice endpoint returns valid output with 0 DB mutations."""
    counts_before = get_db_counts()

    resp = client.get("/api/demo/synthetic_voice/healthy")
    assert resp.status_code == 200
    data = resp.json()
    assert data["synthetic_demo"] is True
    assert data["data_status"] == "SYNTHETIC_TEST_DATA"
    assert data["screening_category"] in ["LOWER SCREENING INDICATION", "INTERMEDIATE SCREENING INDICATION", "ELEVATED SCREENING INDICATION"]

    counts_after = get_db_counts()
    assert counts_before == counts_after

def test_synthetic_voice_pd_like_endpoint():
    """Verify synthetic PD-like voice endpoint returns valid output with 0 DB mutations."""
    counts_before = get_db_counts()

    resp = client.get("/api/demo/synthetic_voice/pd_like")
    assert resp.status_code == 200
    data = resp.json()
    assert data["synthetic_demo"] is True
    assert data["data_status"] == "SYNTHETIC_TEST_DATA"
    assert data["screening_category"] in ["LOWER SCREENING INDICATION", "INTERMEDIATE SCREENING INDICATION", "ELEVATED SCREENING INDICATION"]

    counts_after = get_db_counts()
    assert counts_before == counts_after

def test_synthetic_multimodal_healthy_endpoint():
    """Verify synthetic healthy multimodal endpoint returns Monte Carlo fusion results with 0 DB mutations."""
    counts_before = get_db_counts()

    resp = client.get("/api/demo/multimodal/healthy")
    assert resp.status_code == 200
    data = resp.json()
    assert data["synthetic_demo"] is True
    assert data["data_status"] == "SYNTHETIC_TEST_DATA"
    assert data["screening_category"] == "LOWER SCREENING INDICATION"
    assert "mean_probability" in data
    assert "percentile_2_5" in data
    assert "percentile_97_5" in data

    counts_after = get_db_counts()
    assert counts_before == counts_after

def test_synthetic_multimodal_pd_like_endpoint():
    """Verify synthetic PD-like multimodal endpoint returns Monte Carlo fusion results with 0 DB mutations."""
    counts_before = get_db_counts()

    resp = client.get("/api/demo/multimodal/pd_like")
    assert resp.status_code == 200
    data = resp.json()
    assert data["synthetic_demo"] is True
    assert data["data_status"] == "SYNTHETIC_TEST_DATA"
    assert data["screening_category"] == "ELEVATED SCREENING INDICATION"
    assert "mean_probability" in data

    counts_after = get_db_counts()
    assert counts_before == counts_after
