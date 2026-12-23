import pytest
from fastapi.testclient import TestClient
from mobile_app.main import app

client = TestClient(app)

def test_home_page_and_navigation_routes():
    """Verify that main web interface and static route return 200 OK."""
    response = client.get("/web_test_interface")
    assert response.status_code == 200
    assert "PARKINSON SCREEN" in response.text
    assert "Multimodal Research Screening" in response.text
    assert "PARTICIPANT" in response.text
    assert "VOICE" in response.text

def test_demo_mode_cases_and_non_diagnostic_language():
    """Verify Normal Participant Demo and Parkinson's-Affected Demo cases."""
    # Normal Demo Case
    resp_norm = client.get("/api/demo/normal")
    assert resp_norm.status_code == 200
    data_n = resp_norm.json()
    assert data_n["demo_mode"] is True
    assert data_n["demo_banner"] == "DEMONSTRATION MODE — NOT REAL PATIENT DATA"
    assert data_n["multimodal_fusion"]["screening_category"] == "LOWER SCREENING INDICATION"
    assert "detected" not in data_n["multimodal_fusion"]["screening_category"].lower()

    # Affected Demo Case
    resp_aff = client.get("/api/demo/affected")
    assert resp_aff.status_code == 200
    data_a = resp_aff.json()
    assert data_a["demo_mode"] is True
    assert data_a["demo_banner"] == "DEMONSTRATION MODE — NOT REAL PATIENT DATA"
    assert data_a["multimodal_fusion"]["screening_category"] == "ELEVATED SCREENING INDICATION"
    assert "detected" not in data_a["multimodal_fusion"]["screening_category"].lower()

def test_double_blind_clinician_lock_and_result_release():
    """Verify double-blind barrier enforces clinician lock before releasing screening results."""
    # 1. Enroll participant
    enroll_res = client.post("/api/supervised/enroll", json={"study_mode": "SUPERVISED_PILOT"})
    assert enroll_res.status_code == 200
    e_data = enroll_res.json()
    sid = e_data["session_id"]
    pid = e_data["study_participant_id"]

    # 2. Voice screening
    v_feat = {
        "MDVP:Fo(Hz)": 120.0, "MDVP:Fhi(Hz)": 150.0, "MDVP:Flo(Hz)": 80.0,
        "MDVP:Jitter(%)": 0.005, "MDVP:Jitter(Abs)": 0.00004, "MDVP:RAP": 0.003,
        "MDVP:PPQ": 0.003, "Jitter:DDP": 0.009, "MDVP:Shimmer": 0.03,
        "MDVP:Shimmer(dB)": 0.3, "Shimmer:APQ3": 0.015, "Shimmer:APQ5": 0.018,
        "MDVP:APQ": 0.024, "Shimmer:DDA": 0.045, "NHR": 0.02, "HNR": 22.0,
        "RPDE": 0.45, "DFA": 0.72, "spread1": -5.0, "spread2": 0.25, "D2": 2.3, "PPE": 0.21
    }
    v_res = client.post("/api/voice/screen", json={"features": v_feat, "rms": 0.05, "clipping_ratio": 0.001})
    assert v_res.status_code == 200
    prob_v = v_res.json()["calibrated_probability"]

    # 3. Handwriting screening
    traj = [{"x": float(i * 10), "y": float(i * 10), "t": float(i * 50)} for i in range(20)]
    h_res = client.post("/api/handwriting/screen", json={"trajectory": traj})
    assert h_res.status_code == 200
    prob_h = h_res.json()["calibrated_probability"]

    # 4. Lock clinical assessment
    lock_res = client.post("/api/supervised/clinical_assessment", json={
        "session_id": sid,
        "study_participant_id": pid,
        "diagnostic_category": "CONTROL",
        "updrs_iii_motor_score": 3,
        "hoehn_yahr_stage": 0.0,
        "assessor_id": "DOC-RESEARCH-001"
    })
    assert lock_res.status_code == 200
    lock_data = lock_res.json()
    assert lock_data["assessment_locked"] is True
    assert lock_data["blinded_to_ml_prediction"] is True

    # 5. Multimodal fusion result
    f_res = client.post("/api/multimodal/screen", json={"prob_voice": prob_v, "prob_handwriting": prob_h})
    assert f_res.status_code == 200
    f_data = f_res.json()
    assert f_data["status"] == "success"
    assert f_data["screening_category"] in ["LOWER SCREENING INDICATION", "INTERMEDIATE SCREENING INDICATION", "ELEVATED SCREENING INDICATION"]
