"""
PROSPECTIVE PARTICIPANT WITHDRAWAL UNIT TESTS
============================================
Verifies participant withdrawal marks status WITHDRAWN and blocks future session creation.
Uses SYNTHETIC_TEST_DATA — NOT CLINICAL DATA.
"""

import pytest
from fastapi.testclient import TestClient
from mobile_app.main import app
from research_data.storage import create_pilot_participant, withdraw_participant, create_session

client = TestClient(app)

def test_participant_withdrawal_workflow():
    """Verify participant withdrawal marks status WITHDRAWN and blocks session creation."""
    pid = create_pilot_participant(study_mode='SUPERVISED_PILOT')
    res = withdraw_participant(pid)
    assert res is True
    
    # Attempt to create session for withdrawn participant must raise ValueError
    with pytest.raises(ValueError, match="Cannot create session for withdrawn participant"):
        create_session(pid, study_mode='SUPERVISED_PILOT')

def test_participant_withdrawal_endpoint():
    """Verify POST /api/supervised/withdraw/{study_id} endpoint revokes participant status."""
    res_enroll = client.post("/api/supervised/enroll", json={"study_mode": "SUPERVISED_PILOT"})
    pid = res_enroll.json()["study_participant_id"]
    
    res_w = client.post(f"/api/supervised/withdraw/{pid}")
    assert res_w.status_code == 200
    data = res_w.json()
    assert data["status"] == "success"
    assert data["participant_status"] == "WITHDRAWN"
    assert data["future_sessions_blocked"] is True
