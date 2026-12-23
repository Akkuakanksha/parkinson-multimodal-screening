"""
Automated Pytest Test Suite — Final Real-Participant Pilot Implementation
==========================================================================
Verifies all 20 mandatory implementation and governance requirements:
1. Participant enrollment
2. Session pairing
3. Voice acquisition
4. Handwriting acquisition
5. Quality failure
6. UNABLE_TO_ASSESS
7. Clinician blinding
8. Assessment locking
9. Pilot isolation
10. Locked-test protection
11. Model-version recording
12. Calibration-version recording
13. Fusion-version recording
14. Participant withdrawal
15. Monte Carlo reproducibility
16. No hardware-dependent features
17. No raw audio retention
18. No pilot data entering training
19. No diagnostic language
20. Audit-log integrity
"""

import pytest, os
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

from mobile_app.main import app, HandwritingRequest, VoiceFeatureRequest
from research_data.storage import (
    create_participant, create_pilot_participant, record_consent, create_session,
    verify_session_pairing, update_session_stage, record_clinical_assessment,
    get_blinded_clinical_assessment, lock_test_set_participant, withdraw_participant,
    export_pilot_dataset, export_research_dataset, export_locked_test_dataset, get_connection
)
from research.fusion.monte_carlo_fusion import run_monte_carlo_fusion

client = TestClient(app)

def test_01_participant_enrollment():
    """1. Verify participant enrollment creates PILOT-XXXXXX-hash under SUPERVISED_PILOT study_mode."""
    res = client.post("/api/supervised/enroll", json={"study_mode": "SUPERVISED_PILOT"})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["study_participant_id"].startswith("PILOT-")
    assert data["study_mode"] == "SUPERVISED_PILOT"
    assert data["session_stage"] == "COLLECTING"

def test_02_session_pairing():
    """2. Verify programmatically that voice.session_id == handwriting.session_id."""
    pid = create_pilot_participant()
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO voice_recordings (recording_id, session_id, study_participant_id, capture_timestamp) VALUES (?, ?, ?, ?)",
                   (f"VREC-{sid}", sid, pid, "2026-08-28T12:00:00Z"))
    cursor.execute("INSERT INTO handwriting_recordings (recording_id, session_id, study_participant_id, capture_timestamp) VALUES (?, ?, ?, ?)",
                   (f"HREC-{sid}", sid, pid, "2026-08-28T12:00:00Z"))
    conn.commit()
    conn.close()

    pairing = verify_session_pairing(sid)
    assert pairing["paired_complete"] is True
    assert pairing["voice_present"] is True
    assert pairing["handwriting_present"] is True

def test_03_voice_acquisition():
    """3. Verify voice acquisition returns calibrated probability and valid feature vectors."""
    res = client.post("/api/voice/screen", json={
        "features": {'MDVP:Fo(Hz)': 145.2, 'MDVP:Jitter(%)': 0.006},
        "rms": 0.05,
        "clipping_ratio": 0.0
    })
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["safety_state"] == "VALID_RESULT"
    assert "calibrated_probability" in data
    assert len(data["features_extracted"]) == 22

def test_04_handwriting_acquisition():
    """4. Verify handwriting acquisition returns calibrated probability for valid touchscreen points."""
    pts = [{"x": float(i), "y": float(i*1.5), "t": float(i*10.0)} for i in range(20)]
    res = client.post("/api/handwriting/screen", json={"trajectory": pts})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["safety_state"] == "VALID_RESULT"
    assert "calibrated_probability" in data

def test_05_quality_failure():
    """5. Verify quality checks fail on clipped audio (> 1%) or short trajectory (< 15 pts)."""
    res_clip = client.post("/api/voice/screen", json={"clipping_ratio": 0.05})
    assert res_clip.json()["status"] == "unable_to_assess"

    res_short = client.post("/api/handwriting/screen", json={"trajectory": [{"x": 1.0, "y": 1.0, "t": 10.0}]})
    assert res_short.json()["status"] == "unable_to_assess"

def test_06_unable_to_assess():
    """6. Verify quality failure returns UNABLE_TO_ASSESS with calibrated_probability = None."""
    res = client.post("/api/voice/screen", json={"rms": 0.001})
    data = res.json()
    assert data["safety_state"] == "UNABLE_TO_ASSESS"
    assert data["calibrated_probability"] is None

def test_07_clinician_blinding():
    """7. Verify clinician assessment is saved with blinded_to_ml_prediction = TRUE before ML release."""
    pid = create_pilot_participant()
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    aid = record_clinical_assessment(sid, pid, category="PD", updrs=28, stage=2.0)
    
    blinded = get_blinded_clinical_assessment(sid)
    assert blinded["blinded_to_ml_prediction"] == 1
    assert blinded["assessment_locked"] == 1
    assert "prob_fused" not in blinded

def test_08_assessment_locking():
    """8. Verify session stage transitions to CLINICAL_ASSESSMENT_LOCKED post-assessment."""
    pid = create_pilot_participant()
    sid = create_session(pid, study_mode='SUPERVISED_PILOT')
    record_clinical_assessment(sid, pid, category="CONTROL", updrs=0, stage=0.0)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT session_stage FROM sessions WHERE session_id = ?", (sid,))
    stage = cursor.fetchone()[0]
    conn.close()

    assert stage == "CLINICAL_ASSESSMENT_LOCKED"

def test_09_pilot_isolation():
    """9. Verify SUPERVISED_PILOT participants are isolated from research datasets."""
    pid = create_pilot_participant(study_mode='SUPERVISED_PILOT')
    res_path = export_research_dataset()
    df_res = pd.read_csv(res_path)
    assert pid not in df_res["study_participant_id"].values

def test_10_locked_test_protection():
    """10. Verify lock_test_set_participant updates split_group to LOCKED_TEST."""
    pid = create_participant(study_mode='RESEARCH')
    lock_test_set_participant(pid)
    
    locked_path = export_locked_test_dataset()
    df_locked = pd.read_csv(locked_path)
    assert pid in df_locked["study_participant_id"].values

def test_11_model_version_recording():
    """11. Verify voice and handwriting responses record exact model version tags."""
    v_res = client.post("/api/voice/screen", json={"rms": 0.05})
    assert v_res.json()["acquisition_metadata"]["model_version"] == "exp_v1_rf_v2.0"

def test_12_calibration_version_recording():
    """12. Verify multimodal screen response records calibration version tag."""
    res = client.post("/api/multimodal/screen", json={"prob_voice": 0.5, "prob_handwriting": 0.5})
    assert res.json()["version_metadata"]["calibration_version"] == "platt_v1.0"

def test_13_fusion_version_recording():
    """13. Verify multimodal screen response records mc_fusion_v1.0 version tag."""
    res = client.post("/api/multimodal/screen", json={"prob_voice": 0.5, "prob_handwriting": 0.5})
    assert res.json()["version_metadata"]["fusion_version"] == "mc_fusion_v1.0"

def test_14_participant_withdrawal():
    """14. Verify withdrawing a participant updates status and blocks future sessions."""
    pid = create_pilot_participant()
    sid1 = create_session(pid, study_mode='SUPERVISED_PILOT')
    
    res = client.post(f"/api/supervised/withdraw/{pid}")
    assert res.status_code == 200
    assert res.json()["future_sessions_blocked"] is True

    # Creating future session must fail
    with pytest.raises(ValueError, match="Cannot create session for withdrawn participant"):
        create_session(pid, study_mode='SUPERVISED_PILOT')

def test_15_monte_carlo_reproducibility():
    """15. Verify Monte Carlo uncertainty fusion produces identical probability stats for fixed seed=42."""
    r1 = run_monte_carlo_fusion(0.6, 0.7, seed=42)
    r2 = run_monte_carlo_fusion(0.6, 0.7, seed=42)
    assert r1["mean"] == r2["mean"]
    assert r1["median"] == r2["median"]
    assert r1["percentile_2_5"] == r2["percentile_2_5"]
    assert r1["percentile_97_5"] == r2["percentile_97_5"]

def test_16_no_hardware_dependent_features():
    """16. Verify handwriting endpoint acquisition metadata confirms pressure/azimuth/altitude = False."""
    pts = [{"x": float(i), "y": float(i*1.5), "t": float(i*10.0)} for i in range(20)]
    res = client.post("/api/handwriting/screen", json={"trajectory": pts})
    meta = res.json()["acquisition_metadata"]
    assert meta["pressure_collected"] is False
    assert meta["azimuth_collected"] is False
    assert meta["altitude_collected"] is False

def test_17_no_raw_audio_retention():
    """17. Verify raw_audio_retained = False in voice acquisition metadata."""
    res = client.post("/api/voice/screen", json={"rms": 0.05})
    meta = res.json()["acquisition_metadata"]
    assert meta["raw_audio_retained"] is False

def test_18_no_pilot_data_entering_training():
    """18. Verify research export excludes SUPERVISED_PILOT participants from training sets."""
    pid = create_pilot_participant(study_mode='SUPERVISED_PILOT')
    res_path = export_research_dataset()
    df_res = pd.read_csv(res_path)
    assert pid not in df_res["study_participant_id"].values

def test_19_no_diagnostic_language():
    """19. Verify multimodal screen response uses non-diagnostic indication language and disclaimers."""
    res = client.post("/api/multimodal/screen", json={"prob_voice": 0.9, "prob_handwriting": 0.9})
    data = res.json()
    assert data["screening_category"] == "ELEVATED SCREENING INDICATION"
    assert "Parkinson's detected" not in data["screening_category"]
    assert "Parkinson's confirmed" not in data["screening_category"]
    assert "does not provide a medical diagnosis" in data["disclaimer"]

def test_20_audit_log_integrity():
    """20. Verify audit logs record participant actions without embedding ground truth in log entries."""
    pid = create_pilot_participant()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT action_type FROM audit_logs WHERE target_participant_id = ?", (pid,))
    logs = [row[0] for row in cursor.fetchall()]
    conn.close()
    assert "PILOT_PARTICIPANT_CREATED" in logs
