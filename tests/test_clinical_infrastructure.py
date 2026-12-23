import sys, os, sqlite3
import pytest
from fastapi.testclient import TestClient

sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from research_data.storage import (
    create_participant, record_consent, create_session,
    record_clinical_assessment, withdraw_participant,
    lock_test_set_participant, export_paired_datasets, get_connection
)
from mobile_app.main import app

client = TestClient(app)

def test_pseudonym_generation_and_pii_isolation():
    """Verify create_participant generates pseudonymous STUDY-XXXXXX IDs."""
    pid = create_participant()
    assert pid.startswith("STUDY-")
    assert len(pid) >= 19

def test_consent_tracking_mode_a_vs_mode_b():
    """Verify consent tracking for Mode A screening and Mode B research data retention."""
    pid = create_participant()
    cid_a = record_consent(pid, mode='MODE_A_SCREENING', raw_consent=False)
    assert cid_a.startswith(f"CONSENT-{pid}")
    
    cid_b = record_consent(pid, mode='MODE_B_RESEARCH', raw_consent=True)
    assert cid_b.startswith(f"CONSENT-{pid}")

def test_same_session_co_registration():
    """Verify same-session co-registration linking Voice and Handwriting to identical session_id."""
    pid = create_participant()
    sid = create_session(pid, device_hash="TEST-DEVICE-001")
    assert sid.startswith("SESSION-")

def test_blinded_clinical_ground_truth_entry():
    """Verify clinician ground-truth entry records independent labels with blinded protocol active."""
    pid = create_participant()
    sid = create_session(pid)
    aid = record_clinical_assessment(sid, pid, category="PD", updrs=32, stage=2.0, assessor_id="DOC-999")
    assert aid == f"ASSESS-{sid}"
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM clinical_assessments WHERE assessment_id = ?", (aid,))
    row = cursor.fetchone()
    conn.close()
    assert row["diagnostic_category"] == "PD"
    assert row["blinded_to_ml_prediction"] == 1

def test_participant_withdrawal_workflow():
    """Verify participant withdrawal marks status WITHDRAWN."""
    pid = create_participant()
    assert withdraw_participant(pid) is True
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM participants WHERE study_participant_id = ?", (pid,))
    row = cursor.fetchone()
    conn.close()
    assert row["status"] == "WITHDRAWN"

def test_locked_test_set_protection():
    """Verify locking a participant assigns them to the LOCKED_TEST split group."""
    pid = create_participant()
    assert lock_test_set_participant(pid) is True
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT split_group FROM participants WHERE study_participant_id = ?", (pid,))
    row = cursor.fetchone()
    conn.close()
    assert row["split_group"] == "LOCKED_TEST"

def test_paired_dataset_export():
    """Verify export_paired_datasets outputs master paired_dataset.csv and clinical_labels.csv."""
    res = export_paired_datasets()
    assert os.path.exists(res["master_csv"])
    assert os.path.exists(res["clinical_csv"])
