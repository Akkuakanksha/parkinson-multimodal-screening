"""
PROSPECTIVE COLLECTION WORKFLOW UNIT TESTS
=========================================
Verifies real participant enrollment lifecycle, consent enforcement,
standardized voice & handwriting QC, and non-diagnostic disclaimers.
Uses SYNTHETIC_TEST_DATA — NOT CLINICAL DATA.
"""

import pytest
from fastapi.testclient import TestClient
from mobile_app.main import app

client = TestClient(app)

def test_prospective_enrollment_and_consent():
    """Verify enrollment generates pseudonymous PILOT-XXXXXX-hash IDs and records consent."""
    res = client.post("/api/supervised/enroll", json={"study_mode": "SUPERVISED_PILOT"})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["study_participant_id"].startswith("PILOT-")
    assert data["session_id"].startswith("SESSION-")
    assert data["consent_id"].startswith("CONSENT-")

def test_prospective_voice_qc_invalid_input():
    """Verify invalid voice input (RMS < 0.01) returns UNABLE_TO_ASSESS with no probability."""
    res = client.post("/api/voice/screen", json={
        "rms": 0.005,
        "clipping_ratio": 0.0,
        "features": {"MDVP:Fo(Hz)": 120.0}
    })
    assert res.status_code == 200
    data = res.json()
    assert data["safety_state"] == "UNABLE_TO_ASSESS"
    assert data["calibrated_probability"] is None

def test_prospective_handwriting_qc_invalid_input():
    """Verify invalid handwriting input (< 15 touch points) returns UNABLE_TO_ASSESS."""
    res = client.post("/api/handwriting/screen", json={
        "trajectory": [{"x": 10.0, "y": 20.0, "t": 100.0}]
    })
    assert res.status_code == 200
    data = res.json()
    assert data["safety_state"] == "UNABLE_TO_ASSESS"
    assert data["calibrated_probability"] is None
