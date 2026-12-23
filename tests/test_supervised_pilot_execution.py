import sys, os, sqlite3
import pytest
from fastapi.testclient import TestClient

sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from research_data.storage import (
    create_pilot_participant, create_session, update_session_stage,
    record_clinical_assessment, get_blinded_clinical_assessment,
    lock_test_set_participant, get_connection
)
from mobile_app.main import app

client = TestClient(app)

# SYNTHETIC_TEST_DATA — NOT CLINICAL DATA

def test_supervised_pilot_mode_isolation():
    """Verify SUPERVISED_PILOT study mode isolation and PILOT-XXXXXX prefix."""
    pid = create_pilot_participant()
    assert pid.startswith("PILOT-")
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT study_mode FROM sessions WHERE session_id = ?", (sid,))
    mode = cursor.fetchone()[0]
    conn.close()
    assert mode == "SUPERVISED_PILOT"

def test_state_machine_lifecycle_transitions():
    """Verify session stage lifecycle state machine transitions (COLLECTING -> QUALITY_CHECKED -> LOCKED_TEST)."""
    pid = create_pilot_participant()
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    
    assert update_session_stage(sid, "QUALITY_CHECKED") is True
    assert update_session_stage(sid, "CLINICAL_ASSESSMENT_PENDING") is True
    assert lock_test_set_participant(pid) is True
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT session_stage FROM sessions WHERE session_id = ?", (sid,))
    stage = cursor.fetchone()[0]
    conn.close()
    assert stage == "LOCKED_TEST"

def test_server_side_clinician_blinding_with_locked_assessment():
    """Verify clinician assessment records blinded_to_ml=TRUE and assessment_locked=TRUE."""
    pid = create_pilot_participant()
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    aid = record_clinical_assessment(sid, pid, category="PD", updrs=30, stage=2.0)
    
    blinded = get_blinded_clinical_assessment(sid)
    assert blinded["diagnostic_category"] == "PD"
    assert blinded["blinded_to_ml_prediction"] == 1
    assert blinded["assessment_locked"] == 1
    assert "prob_fused" not in blinded

def test_non_diagnostic_screening_indications():
    """Verify multimodal screening endpoint returns non-diagnostic indication categories."""
    res = client.post("/api/multimodal/screen", json={
        "prob_voice": 0.8, "prob_handwriting": 0.8,
        "voice_safety_state": "VALID_RESULT", "handwriting_safety_state": "VALID_RESULT"
    })
    assert res.status_code == 200
    data = res.json()
    assert data["screening_category"] == "ELEVATED SCREENING INDICATION"
    assert "not provide a medical diagnosis" in data["disclaimer"]

def test_zero_fabrication_audit():
    """Verify zero fabrication rule: real clinical performance report states NO REAL CLINICAL PERFORMANCE DATA AVAILABLE."""
    report_path = r'c:\Users\chinm\OneDrive\Desktop\Final year project\research\results\pilot_enrollment_report.md'
    assert os.path.exists(report_path)
    with open(report_path, 'r') as f:
        content = f.read()
    assert "NO REAL CLINICAL PERFORMANCE DATA AVAILABLE" in content
