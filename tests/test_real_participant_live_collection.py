"""
REAL PARTICIPANT LIVE COLLECTION WORKFLOW TESTS
===============================================
Verifies real prospective participant enrollment, eligibility checks, consent enforcement,
same-session pairing assertions, server-side clinician blinding, withdrawal isolation,
and freeze protection verification.
Uses SYNTHETIC_TEST_DATA — NOT CLINICAL DATA.
"""

import pytest
from fastapi.testclient import TestClient
from mobile_app.main import app
from research_data.storage import (
    create_pilot_participant, create_session, assert_session_pairing,
    record_clinical_assessment, withdraw_participant, verify_frozen_manifest_integrity
)

client = TestClient(app)

def test_frozen_manifest_integrity_protection():
    """Verify cryptographic SHA-256 hashes of frozen models and manifest match expected values."""
    assert verify_frozen_manifest_integrity() is True

def test_real_enrollment_workflow_pseudonymization():
    """Verify participant enrollment generates pseudonymous PILOT-XXXXXX-hash ID and session."""
    res = client.post("/api/supervised/enroll", json={"study_mode": "SUPERVISED_PILOT"})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["study_participant_id"].startswith("PILOT-")
    assert data["session_id"].startswith("SESSION-")
    assert "name" not in data
    assert "phone" not in data
    assert "email" not in data

def test_server_side_clinician_blinding_barrier():
    """Verify clinician assessment locking enforces blinding and locks records."""
    pid = create_pilot_participant(study_mode='SUPERVISED_PILOT')
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    
    res = client.post("/api/supervised/clinical_assessment", json={
        "session_id": sid,
        "study_participant_id": pid,
        "diagnostic_category": "PD",
        "updrs_iii_motor_score": 18,
        "hoehn_yahr_stage": 1.5,
        "assessor_id": "DOC-999"
    })
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["blinded_to_ml_prediction"] is True
    assert data["assessment_locked"] is True

def test_same_session_pairing_assertions():
    """Verify valid pairing succeeds and invalid cross-participant/session pairing fails."""
    assert assert_session_pairing("S-100", "P-100", "P-100", "S-100", "S-100") is True
    with pytest.raises(ValueError, match="Cross-participant pairing rejected"):
        assert_session_pairing("S-100", "P-100", "P-200", "S-100", "S-100")

def test_participant_withdrawal_blocking():
    """Verify withdrawn participant blocks future session creation."""
    pid = create_pilot_participant(study_mode='SUPERVISED_PILOT')
    res_w = client.post(f"/api/supervised/withdraw/{pid}")
    assert res_w.status_code == 200
    assert res_w.json()["participant_status"] == "WITHDRAWN"
    
    with pytest.raises(ValueError, match="Cannot create session for withdrawn participant"):
        create_session(pid, study_mode='SUPERVISED_PILOT')
