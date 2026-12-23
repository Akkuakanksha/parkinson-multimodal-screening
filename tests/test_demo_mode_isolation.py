import pytest
from fastapi.testclient import TestClient
from mobile_app.main import app
from research_data.storage import get_connection

client = TestClient(app)

def get_database_record_counts():
    """Returns exact counts of participants, sessions, and clinical assessments."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        c_part = cursor.execute("SELECT COUNT(*) FROM participants").fetchone()[0]
        c_sess = cursor.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
        c_assess = cursor.execute("SELECT COUNT(*) FROM clinical_assessments").fetchone()[0]
        return c_part, c_sess, c_assess
    finally:
        conn.close()

def test_demo_mode_normal_isolation():
    """Verify that Normal Participant Demo mode returns precomputed results with ZERO database mutations."""
    counts_before = get_database_record_counts()

    response = client.get("/api/demo/normal")
    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "success"
    assert data["demo_mode"] is True
    assert data["demo_banner"] == "DEMONSTRATION MODE — NOT REAL PATIENT DATA"
    assert data["case_title"] == "NORMAL PARTICIPANT — DEMONSTRATION"
    assert data["multimodal_fusion"]["screening_category"] == "LOWER SCREENING INDICATION"
    assert "medical diagnosis" in data["disclaimer"].lower()

    counts_after = get_database_record_counts()
    assert counts_before == counts_after, f"Database counts modified! Before: {counts_before}, After: {counts_after}"

def test_demo_mode_affected_isolation():
    """Verify that Parkinson's-Affected Demo mode returns precomputed results with ZERO database mutations."""
    counts_before = get_database_record_counts()

    response = client.get("/api/demo/affected")
    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "success"
    assert data["demo_mode"] is True
    assert data["demo_banner"] == "DEMONSTRATION MODE — NOT REAL PATIENT DATA"
    assert data["case_title"] == "PARKINSON'S-AFFECTED PARTICIPANT — DEMONSTRATION"
    assert data["multimodal_fusion"]["screening_category"] == "ELEVATED SCREENING INDICATION"
    assert "medical diagnosis" in data["disclaimer"].lower()

    counts_after = get_database_record_counts()
    assert counts_before == counts_after, f"Database counts modified! Before: {counts_before}, After: {counts_after}"
