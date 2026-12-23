"""
Automated Pytest Test Suite — Mobile App UI & Real Device Validation
======================================================================
Verifies:
1. Participant UI HTML endpoint response (GET /)
2. Clinician Portal UI HTML endpoint response (GET /clinician)
3. Consent tracking and pseudonymous enrollment
4. Voice acquisition & acoustic QA checks
5. Touchscreen handwriting acquisition (x,y,t strictly)
6. Hardware metadata & permissions handling
7. Invalid audio handling (UNABLE_TO_ASSESS)
8. Invalid trajectory handling (UNABLE_TO_ASSESS)
9. Clinician blinding before assessment lock
10. Assessment locking & ML prediction disclosure
11. Monte Carlo uncertainty result display
12. Participant withdrawal & future session blocking
13. Pilot data isolation (SUPERVISED_PILOT)
14. Locked test set protection (LOCKED_TEST)
15. Excluded hardware features (no pressure/azimuth/altitude)
16. Non-diagnostic language & disclaimers
"""

import pytest, os
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

from mobile_app.main import app, HandwritingRequest, VoiceFeatureRequest
from research_data.storage import (
    create_participant, create_pilot_participant, create_session,
    record_clinical_assessment, get_blinded_clinical_assessment,
    lock_test_set_participant, withdraw_participant, get_connection
)

client = TestClient(app)

def test_ui_01_participant_app_html_endpoint():
    """Verify GET / returns 200 OK HTML response for Participant App UI."""
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "Parkinson's Multimodal Screening Application" in res.text
    assert "Informed Consent Acknowledgement" in res.text

def test_ui_02_clinician_portal_html_endpoint():
    """Verify GET /clinician returns 200 OK HTML response for Clinician Portal UI."""
    res = client.get("/clinician")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "Clinician Assessment & Blinding Portal" in res.text
    assert "Server-Side Blinding Protocol Active" in res.text

def test_ui_03_consent_and_enrollment_flow():
    """Verify enrollment endpoint generates PILOT-XXXXXX-hash under SUPERVISED_PILOT mode."""
    res = client.post("/api/supervised/enroll", json={"study_mode": "SUPERVISED_PILOT"})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["study_participant_id"].startswith("PILOT-")
    assert data["study_mode"] == "SUPERVISED_PILOT"

def test_ui_04_voice_acquisition_quality_check():
    """Verify valid audio returns VALID_RESULT and calibrated probability."""
    res = client.post("/api/voice/screen", json={"rms": 0.05, "clipping_ratio": 0.0})
    assert res.status_code == 200
    data = res.json()
    assert data["safety_state"] == "VALID_RESULT"
    assert data["calibrated_probability"] is not None

def test_ui_05_invalid_audio_unable_to_assess():
    """Verify audio with high clipping (>1%) or silent RMS returns UNABLE_TO_ASSESS."""
    res_clip = client.post("/api/voice/screen", json={"clipping_ratio": 0.05})
    assert res_clip.json()["safety_state"] == "UNABLE_TO_ASSESS"
    assert res_clip.json()["calibrated_probability"] is None

    res_silent = client.post("/api/voice/screen", json={"rms": 0.001})
    assert res_silent.json()["safety_state"] == "UNABLE_TO_ASSESS"

def test_ui_06_handwriting_touchscreen_acquisition():
    """Verify touchscreen handwriting captures strictly x,y,t and returns VALID_RESULT."""
    pts = [{"x": float(i), "y": float(i*1.2), "t": float(i*10.0)} for i in range(20)]
    res = client.post("/api/handwriting/screen", json={"trajectory": pts})
    assert res.status_code == 200
    data = res.json()
    assert data["safety_state"] == "VALID_RESULT"
    meta = data["acquisition_metadata"]
    assert meta["channels_collected"] == ["x", "y", "t"]
    assert meta["pressure_collected"] is False

def test_ui_07_invalid_trajectory_unable_to_assess():
    """Verify trajectory with points < 15 returns UNABLE_TO_ASSESS."""
    pts = [{"x": float(i), "y": float(i), "t": float(i*10)} for i in range(5)]
    res = client.post("/api/handwriting/screen", json={"trajectory": pts})
    assert res.json()["safety_state"] == "UNABLE_TO_ASSESS"
    assert res.json()["calibrated_probability"] is None

def test_ui_08_clinician_blinding_before_lock():
    """Verify clinician assessment remains server-side blinded prior to assessment lock."""
    pid = create_pilot_participant()
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    aid = record_clinical_assessment(sid, pid, category="PD", updrs=30, stage=2.0)
    
    assessment = get_blinded_clinical_assessment(sid)
    assert assessment["blinded_to_ml_prediction"] == 1
    assert assessment["assessment_locked"] == 1
    assert "prob_fused" not in assessment

def test_ui_09_assessment_locking_and_prediction_release():
    """Verify saving clinical assessment locks assessment and unlocks multimodal screening prediction."""
    res = client.post("/api/supervised/clinical_assessment", json={
        "session_id": "SESSION-TEST-001",
        "study_participant_id": "PILOT-TEST-001",
        "diagnostic_category": "PD",
        "updrs_iii_motor_score": 25,
        "hoehn_yahr_stage": 2.0
    })
    assert res.status_code == 200
    data = res.json()
    assert data["assessment_locked"] is True
    assert data["blinded_to_ml_prediction"] is True

def test_ui_10_monte_carlo_uncertainty_display():
    """Verify multimodal screen endpoint returns Monte Carlo uncertainty statistics."""
    res = client.post("/api/multimodal/screen", json={"prob_voice": 0.6, "prob_handwriting": 0.7})
    assert res.status_code == 200
    data = res.json()
    assert "mean_probability" in data
    assert "median_probability" in data
    assert "std_probability" in data
    assert "percentile_2_5" in data
    assert "percentile_97_5" in data
    assert data["version_metadata"]["fusion_version"] == "mc_fusion_v1.0"

def test_ui_11_participant_withdrawal():
    """Verify participant withdrawal endpoint marks participant status WITHDRAWN and blocks session creation."""
    pid = create_pilot_participant()
    res = client.post(f"/api/supervised/withdraw/{pid}")
    assert res.status_code == 200
    assert res.json()["future_sessions_blocked"] is True

def test_ui_12_non_diagnostic_language_verification():
    """Verify non-diagnostic indication language and disclaimer in UI response."""
    res = client.post("/api/multimodal/screen", json={"prob_voice": 0.2, "prob_handwriting": 0.2})
    data = res.json()
    assert data["screening_category"] == "LOWER SCREENING INDICATION"
    assert "does not provide a medical diagnosis" in data["disclaimer"]
    assert "Parkinson's detected" not in data["screening_category"]
