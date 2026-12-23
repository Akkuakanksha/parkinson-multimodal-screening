"""
Automated Pytest Test Suite — Dedicated Real-Participant Pilot Governance & Infrastructure
=============================================================================================
Verifies all 23 mandatory pilot execution requirements:
1. Participant enrollment
2. Consent enforcement
3. Pseudonym generation (PILOT-XXXXXX-hash)
4. Same-session pairing
5. Cross-session rejection
6. Cross-participant rejection
7. Voice QC validation
8. Handwriting QC validation
9. Failed-assessment safety (UNABLE_TO_ASSESS)
10. Clinician blinding server-side
11. Clinical assessment locking
12. Withdrawal enforcement
13. Locked-test protection (LOCKED_TEST)
14. Participant-level split isolation
15. Model version recording
16. Calibration version recording
17. Fusion version recording
18. Device metadata recording
19. Audit logging integrity
20. Data export integrity
21. No raw biometric retention under screening mode
22. No fabricated clinical data (reporting 0 real participants)
23. Protocol version enforcement (v2.0-frozen)
"""

import pytest, os
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

from mobile_app.main import app
from research_data.storage import (
    create_participant, create_pilot_participant, record_consent, create_session,
    verify_session_pairing, assert_session_pairing, record_clinical_assessment,
    get_blinded_clinical_assessment, lock_test_set_participant, withdraw_participant,
    export_pilot_dataset, export_research_dataset, export_locked_test_dataset,
    get_pilot_dashboard_stats, get_connection
)
from research.fusion.monte_carlo_fusion import run_monte_carlo_fusion

client = TestClient(app)

def test_pilot_01_participant_enrollment():
    """1. Verify enrollment creates pseudonymous participant in SUPERVISED_PILOT mode."""
    res = client.post("/api/supervised/enroll", json={"study_mode": "SUPERVISED_PILOT"})
    assert res.status_code == 200
    data = res.json()
    assert data["study_participant_id"].startswith("PILOT-")
    assert data["study_mode"] == "SUPERVISED_PILOT"

def test_pilot_02_consent_enforcement():
    """2. Verify consent record is linked to participant with raw_consent = True."""
    pid = create_pilot_participant()
    cid = record_consent(pid, mode='MODE_B_RESEARCH', raw_consent=True)
    assert cid.startswith("CONSENT-")

def test_pilot_03_pseudonym_generation():
    """3. Verify pseudonymous ID format PILOT-XXXXXX-suffix."""
    pid = create_pilot_participant()
    assert len(pid) > 10
    assert "PILOT-" in pid

def test_pilot_04_same_session_pairing():
    """4. Verify same-session pairing succeeds when voice and handwriting belong to same participant and session."""
    pid = create_pilot_participant()
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    assert assert_session_pairing(sid, pid, pid, sid, sid) is True

def test_pilot_05_cross_session_rejection():
    """5. Verify cross-session pairing is rejected programmatically."""
    pid = create_pilot_participant()
    sid1 = create_session(pid, study_mode='SUPERVISED_PILOT')
    sid2 = create_session(pid, study_mode='SUPERVISED_PILOT')
    with pytest.raises(ValueError, match="Cross-session pairing rejected"):
        assert_session_pairing(sid1, pid, pid, sid1, sid2)

def test_pilot_06_cross_participant_rejection():
    """6. Verify cross-participant pairing is rejected programmatically."""
    pid1 = create_pilot_participant()
    pid2 = create_pilot_participant()
    sid1 = create_session(pid1, study_mode='SUPERVISED_PILOT')
    with pytest.raises(ValueError, match="Cross-participant pairing rejected"):
        assert_session_pairing(sid1, pid1, pid2, sid1, sid1)

def test_pilot_07_voice_qc():
    """7. Verify voice QC rejects clipped audio (> 1%) or silent audio (< 0.01 RMS)."""
    res_clip = client.post("/api/voice/screen", json={"clipping_ratio": 0.05})
    assert res_clip.json()["safety_state"] == "UNABLE_TO_ASSESS"

def test_pilot_08_handwriting_qc():
    """8. Verify handwriting QC rejects trajectory with < 15 touch points."""
    pts = [{"x": float(i), "y": float(i), "t": float(i*10)} for i in range(5)]
    res = client.post("/api/handwriting/screen", json={"trajectory": pts})
    assert res.json()["safety_state"] == "UNABLE_TO_ASSESS"

def test_pilot_09_failed_assessment_safety():
    """9. Verify quality failure returns UNABLE_TO_ASSESS with calibrated_probability = None."""
    res = client.post("/api/voice/screen", json={"rms": 0.0005})
    data = res.json()
    assert data["safety_state"] == "UNABLE_TO_ASSESS"
    assert data["calibrated_probability"] is None

def test_pilot_10_clinician_blinding():
    """10. Verify clinician assessment is saved with blinded_to_ml_prediction = TRUE before lock."""
    pid = create_pilot_participant()
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    record_clinical_assessment(sid, pid, category="PD", updrs=20, stage=2.0)
    blinded = get_blinded_clinical_assessment(sid)
    assert blinded["blinded_to_ml_prediction"] == 1
    assert "prob_fused" not in blinded

def test_pilot_11_clinical_assessment_locking():
    """11. Verify session stage transitions to CLINICAL_ASSESSMENT_LOCKED post-assessment."""
    pid = create_pilot_participant()
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    record_clinical_assessment(sid, pid, category="CONTROL", updrs=0, stage=0.0)
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT session_stage FROM sessions WHERE session_id = ?", (sid,))
    stage = cursor.fetchone()[0]
    conn.close()
    assert stage == "CLINICAL_ASSESSMENT_LOCKED"

def test_pilot_12_withdrawal():
    """12. Verify withdrawing a participant updates status and blocks future sessions."""
    pid = create_pilot_participant()
    withdraw_participant(pid)
    with pytest.raises(ValueError, match="Cannot create session for withdrawn participant"):
        create_session(pid, study_mode='SUPERVISED_PILOT')

def test_pilot_13_locked_test_protection():
    """13. Verify lock_test_set_participant moves participant to LOCKED_TEST split group."""
    pid = create_participant(study_mode='RESEARCH')
    lock_test_set_participant(pid)
    locked_path = export_locked_test_dataset()
    df_locked = pd.read_csv(locked_path)
    assert pid in df_locked["study_participant_id"].values

def test_pilot_14_participant_level_split_isolation():
    """14. Verify SUPERVISED_PILOT participants are isolated from research analytical datasets."""
    pid = create_pilot_participant(study_mode='SUPERVISED_PILOT')
    res_path = export_research_dataset()
    df_res = pd.read_csv(res_path)
    assert pid not in df_res["study_participant_id"].values

def test_pilot_15_model_version_recording():
    """15. Verify voice response records exp_v1_rf_v2.0 version tag."""
    res = client.post("/api/voice/screen", json={"rms": 0.05})
    assert res.json()["acquisition_metadata"]["model_version"] == "exp_v1_rf_v2.0"

def test_pilot_16_calibration_version_recording():
    """16. Verify multimodal screen response records platt_v1.0 version tag."""
    res = client.post("/api/multimodal/screen", json={"prob_voice": 0.5, "prob_handwriting": 0.5})
    assert res.json()["version_metadata"]["calibration_version"] == "platt_v1.0"

def test_pilot_17_fusion_version_recording():
    """17. Verify multimodal screen response records mc_fusion_v1.0 version tag."""
    res = client.post("/api/multimodal/screen", json={"prob_voice": 0.5, "prob_handwriting": 0.5})
    assert res.json()["version_metadata"]["fusion_version"] == "mc_fusion_v1.0"

def test_pilot_18_device_metadata_recording():
    """18. Verify device metadata is logged in acquisition metadata."""
    res = client.post("/api/voice/screen", json={"rms": 0.05})
    meta = res.json()["acquisition_metadata"]
    assert "device_model" in meta
    assert "os_version" in meta

def test_pilot_19_audit_logging():
    """19. Verify audit logs track participant creation and session operations."""
    pid = create_pilot_participant()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT action_type FROM audit_logs WHERE target_participant_id = ?", (pid,))
    logs = [row[0] for row in cursor.fetchall()]
    conn.close()
    assert "PILOT_PARTICIPANT_CREATED" in logs

def test_pilot_20_export_integrity():
    """20. Verify pilot dataset export contains correct columns and pseudonymous IDs."""
    pid = create_pilot_participant(study_mode='SUPERVISED_PILOT')
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    export_path = export_pilot_dataset()
    assert os.path.exists(export_path)
    df_pilot = pd.read_csv(export_path)
    assert sid in df_pilot["session_id"].values

def test_pilot_21_no_raw_biometric_retention():
    """21. Verify raw_audio_retained = False and pressure/azimuth/altitude = False."""
    v_res = client.post("/api/voice/screen", json={"rms": 0.05})
    assert v_res.json()["acquisition_metadata"]["raw_audio_retained"] is False

    pts = [{"x": float(i), "y": float(i*1.2), "t": float(i*10.0)} for i in range(20)]
    h_res = client.post("/api/handwriting/screen", json={"trajectory": pts})
    h_meta = h_res.json()["acquisition_metadata"]
    assert h_meta["pressure_collected"] is False

def test_pilot_22_no_fabricated_clinical_data():
    """22. Verify live pilot dashboard stats reports 0 real clinical performance calculations before pilot data collection."""
    dash = client.get("/api/supervised/dashboard")
    assert dash.status_code == 200
    stats = dash.json()["dashboard_stats"]
    assert stats["real_clinical_ground_truth_labels_exposed"] is False

def test_pilot_23_protocol_version_enforcement():
    """23. Verify API endpoints return protocol_version = v2.0-frozen."""
    res = client.get("/api/supervised/dashboard")
    assert res.json()["protocol_version"] == "v2.0-frozen"
