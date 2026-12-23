import pytest
from fastapi.testclient import TestClient
from mobile_app.main import app

client = TestClient(app)

def test_web_interface_page_loads():
    """Verify that web_test interface static file and endpoint load successfully."""
    response = client.get("/web_test_interface")
    assert response.status_code == 200
    assert "PARKINSON SCREEN" in response.text
    assert "Multimodal Research Screening" in response.text
    assert "drawingCanvas" in response.text
    assert "btnRecordVoice" in response.text

def test_voice_screening_valid_and_invalid():
    """Test voice screening quality handling and UNABLE_TO_ASSESS condition."""
    v_valid = {
        "MDVP:Fo(Hz)": 120.0, "MDVP:Fhi(Hz)": 150.0, "MDVP:Flo(Hz)": 80.0,
        "MDVP:Jitter(%)": 0.005, "MDVP:Jitter(Abs)": 0.00004, "MDVP:RAP": 0.003,
        "MDVP:PPQ": 0.003, "Jitter:DDP": 0.009, "MDVP:Shimmer": 0.03,
        "MDVP:Shimmer(dB)": 0.3, "Shimmer:APQ3": 0.015, "Shimmer:APQ5": 0.018,
        "MDVP:APQ": 0.024, "Shimmer:DDA": 0.045, "NHR": 0.02, "HNR": 22.0,
        "RPDE": 0.45, "DFA": 0.72, "spread1": -5.0, "spread2": 0.25, "D2": 2.3, "PPE": 0.21
    }
    res_valid = client.post("/api/voice/screen", json={"features": v_valid, "rms": 0.05, "clipping_ratio": 0.001})
    assert res_valid.status_code == 200
    data_v = res_valid.json()
    assert data_v["safety_state"] == "VALID_RESULT"
    assert data_v["calibrated_probability"] is not None

    res_silent = client.post("/api/voice/screen", json={"features": v_valid, "rms": 0.001, "clipping_ratio": 0.001})
    assert res_silent.status_code == 200
    assert res_silent.json()["safety_state"] == "UNABLE_TO_ASSESS"
    assert res_silent.json()["calibrated_probability"] is None

    res_clipped = client.post("/api/voice/screen", json={"features": v_valid, "rms": 0.05, "clipping_ratio": 0.05})
    assert res_clipped.status_code == 200
    assert res_clipped.json()["safety_state"] == "UNABLE_TO_ASSESS"
    assert res_clipped.json()["calibrated_probability"] is None

def test_handwriting_trajectory_valid_and_invalid():
    """Test handwriting canvas trajectory collection, point count, and non-monotonic timestamps."""
    traj_valid = [{"x": float(i * 10), "y": float(i * 10), "t": float(i * 50)} for i in range(20)]
    res_valid = client.post("/api/handwriting/screen", json={"trajectory": traj_valid})
    assert res_valid.status_code == 200
    data_h = res_valid.json()
    assert data_h["safety_state"] == "VALID_RESULT"
    assert data_h["calibrated_probability"] is not None

    traj_short = [{"x": float(i), "y": float(i), "t": float(i * 50)} for i in range(10)]
    res_short = client.post("/api/handwriting/screen", json={"trajectory": traj_short})
    assert res_short.status_code == 200
    assert res_short.json()["safety_state"] == "UNABLE_TO_ASSESS"
    assert res_short.json()["calibrated_probability"] is None

    traj_nonmono = [{"x": float(i), "y": float(i), "t": float(1000 - i * 50)} for i in range(20)]
    res_nonmono = client.post("/api/handwriting/screen", json={"trajectory": traj_nonmono})
    assert res_nonmono.status_code == 200
    assert res_nonmono.json()["safety_state"] == "UNABLE_TO_ASSESS"

def test_multimodal_fusion_and_non_diagnostic_labels():
    """Test Monte Carlo multimodal fusion and non-diagnostic risk categories."""
    res_fusion = client.post("/api/multimodal/screen", json={
        "prob_voice": 0.60,
        "prob_handwriting": 0.70
    })
    assert res_fusion.status_code == 200
    data_f = res_fusion.json()
    assert data_f["status"] == "success"
    assert data_f["safety_state"] == "VALID_RESULT"
    assert "mean_probability" in data_f
    assert "median_probability" in data_f
    assert "std_probability" in data_f
    assert "percentile_2_5" in data_f
    assert "percentile_97_5" in data_f
    assert data_f["screening_category"] in [
        "LOWER SCREENING INDICATION",
        "INTERMEDIATE SCREENING INDICATION",
        "ELEVATED SCREENING INDICATION"
    ]
    assert "detected" not in data_f["screening_category"].lower()
    assert "confirmed" not in data_f["screening_category"].lower()
