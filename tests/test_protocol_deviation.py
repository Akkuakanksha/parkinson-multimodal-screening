"""
PROTOCOL DEVIATION SYSTEM UNIT TESTS
====================================
Verifies protocol deviation logging API endpoints and database recording.
Uses SYNTHETIC_TEST_DATA — NOT CLINICAL DATA.
"""

import pytest
from fastapi.testclient import TestClient
from mobile_app.main import app
from research_data.storage import create_pilot_participant, record_protocol_deviation, get_connection

client = TestClient(app)

def test_record_protocol_deviation():
    """Verify record_protocol_deviation logs deviation in protocol_deviations table."""
    pid = create_pilot_participant(study_mode='SUPERVISED_PILOT')
    dev_id = record_protocol_deviation(
        study_id=pid,
        deviation_type="WRONG_TASK_ATTEMPT",
        description="Participant attempted wrong audio vowel task initially",
        severity="MINOR",
        operator_id="OP-101"
    )
    assert dev_id.startswith("DEV-")
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM protocol_deviations WHERE deviation_id = ?", (dev_id,))
    row = cursor.fetchone()
    conn.close()
    
    assert row is not None
    assert row["study_participant_id"] == pid
    assert row["deviation_type"] == "WRONG_TASK_ATTEMPT"
    assert row["severity"] == "MINOR"

def test_protocol_deviation_endpoint():
    """Verify POST /api/supervised/deviation logs protocol deviation."""
    res_enroll = client.post("/api/supervised/enroll", json={"study_mode": "SUPERVISED_PILOT"})
    pid = res_enroll.json()["study_participant_id"]
    sid = res_enroll.json()["session_id"]
    
    res = client.post("/api/supervised/deviation", json={
        "study_participant_id": pid,
        "session_id": sid,
        "deviation_type": "INTERRUPTED_RECORDING",
        "description": "Background noise interruption during sustained vowel recording",
        "severity": "MODERATE",
        "operator_id": "OP-202"
    })
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["deviation_id"].startswith("DEV-")
    assert data["study_participant_id"] == pid
