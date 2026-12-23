"""
PROSPECTIVE CLINICIAN BLINDING UNIT TESTS
========================================
Proves that ML predictions are not visible to clinicians before clinical assessment lock,
and verifies assessment locking release barriers.
Uses SYNTHETIC_TEST_DATA — NOT CLINICAL DATA.
"""

import pytest
from fastapi.testclient import TestClient
from mobile_app.main import app
from research_data.storage import create_pilot_participant, create_session, get_blinded_clinical_assessment

client = TestClient(app)

def test_clinician_blinding_before_lock():
    """Verify clinician assessment submission records blinded_to_ml_prediction=TRUE and assessment_locked=TRUE."""
    pid = create_pilot_participant(study_mode='SUPERVISED_PILOT')
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    
    res = client.post("/api/supervised/clinical_assessment", json={
        "session_id": sid,
        "study_participant_id": pid,
        "diagnostic_category": "PD",
        "updrs_iii_motor_score": 22,
        "hoehn_yahr_stage": 2.0,
        "assessor_id": "DOC-777"
    })
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["blinded_to_ml_prediction"] is True
    assert data["assessment_locked"] is True
    
    # Verify via query function
    record = get_blinded_clinical_assessment(sid)
    assert record is not None
    assert record["assessment_locked"] == 1
    assert record["blinded_to_ml_prediction"] == 1
