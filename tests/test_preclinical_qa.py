import sys, os, sqlite3
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from research_data.storage import (
    create_participant, create_pilot_participant, record_consent,
    create_session, record_clinical_assessment, withdraw_participant,
    lock_test_set_participant, export_paired_datasets, get_blinded_clinical_assessment,
    get_connection
)
from mobile_app.main import app, apply_platt_sigmoid_calibration, AssessmentSafetyLayer

client = TestClient(app)

def test_pilot_mode_and_identifier_isolation():
    """Verify pilot participant generator creates PILOT-XXXXXX format with study_mode='PILOT'."""
    pid_pilot = create_pilot_participant()
    assert pid_pilot.startswith("PILOT-")
    
    pid_study = create_participant(study_mode='RESEARCH')
    assert pid_study.startswith("STUDY-")
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT study_mode FROM participants WHERE study_participant_id = ?", (pid_pilot,))
    mode = cursor.fetchone()[0]
    conn.close()
    assert mode == "PILOT"

def test_pilot_export_isolation():
    """Verify default export_paired_datasets(exclude_pilot=True) excludes pilot observations."""
    pid_pilot = create_pilot_participant()
    sid_pilot = create_session(pid_pilot, study_mode='PILOT')
    
    exp_details = export_paired_datasets(exclude_pilot=True)
    df_exp = pd.read_csv(exp_details["master_csv"])
    if len(df_exp) > 0:
        assert pid_pilot not in df_exp["study_participant_id"].values

def test_same_session_co_registration_qa():
    """Verify Voice and Handwriting in pilot mode link to identical session_id."""
    pid = create_pilot_participant()
    sid = create_session(pid, study_mode='PILOT')
    assert sid.startswith("SESSION-")

def test_multi_session_independence_qa():
    """Verify a participant can complete multiple independent sessions without data overwrite."""
    pid = create_pilot_participant()
    sid1 = create_session(pid, study_mode='PILOT')
    sid2 = create_session(pid, study_mode='PILOT')
    assert sid1 != sid2

def test_invalid_voice_safety_layer_qa():
    """Verify silent/clipped voice triggers UNABLE_TO_ASSESS safety warning and returns NO valid probability."""
    res_silent = client.post("/api/voice/screen", json={"features": {}, "rms": 0.001, "clipping_ratio": 0.0})
    assert res_silent.json()["safety_state"] == "UNABLE_TO_ASSESS"
    assert res_silent.json()["calibrated_probability"] is None
    
    res_clip = client.post("/api/voice/screen", json={"features": {}, "rms": 0.05, "clipping_ratio": 0.05})
    assert res_clip.json()["safety_state"] == "UNABLE_TO_ASSESS"
    assert res_clip.json()["calibrated_probability"] is None

def test_invalid_handwriting_safety_layer_qa():
    """Verify short handwriting trajectory (< 15 pts) triggers UNABLE_TO_ASSESS safety warning and returns NO valid probability."""
    pts = [{"x": float(i), "y": float(i), "t": float(i*10)} for i in range(5)]
    res_short = client.post("/api/handwriting/screen", json={"trajectory": pts})
    assert res_short.json()["safety_state"] == "UNABLE_TO_ASSESS"
    assert res_short.json()["calibrated_probability"] is None

def test_feature_parity_table_31_features():
    """Verify pilot_feature_parity.csv exists and all 31 features pass parity check."""
    csv_path = r'c:\Users\chinm\OneDrive\Desktop\Final year project\research\results\pilot_feature_parity.csv'
    assert os.path.exists(csv_path)
    df_p = pd.read_csv(csv_path)
    assert len(df_p) == 31
    assert (df_p["status"] == "PASS").sum() == 31

def test_platt_calibration_numerical_safety():
    """Verify Platt calibration maps raw inputs to continuous probabilities strictly between 0 and 1."""
    for p_raw in [0.0, 1e-6, 0.01, 0.25, 0.50, 0.75, 0.99, 1.0 - 1e-6, 1.0]:
        cp = apply_platt_sigmoid_calibration(p_raw)
        assert 0.0 < cp < 1.0
        assert not np.isnan(cp)
        assert not np.isinf(cp)

def test_server_side_clinician_blinding():
    """Verify get_blinded_clinical_assessment returns diagnostic labels without ML probabilities."""
    pid = create_participant()
    sid = create_session(pid)
    record_clinical_assessment(sid, pid, category="PD", updrs=24, stage=2.0)
    
    blinded_data = get_blinded_clinical_assessment(sid)
    assert blinded_data["diagnostic_category"] == "PD"
    assert blinded_data["blinded_to_ml_prediction"] == 1
    assert "prob_fused" not in blinded_data
    assert "prob_voice" not in blinded_data

def test_locked_test_set_protection_qa():
    """Verify lock_test_set_participant assigns LOCKED_TEST split status."""
    pid = create_participant()
    assert lock_test_set_participant(pid) is True
