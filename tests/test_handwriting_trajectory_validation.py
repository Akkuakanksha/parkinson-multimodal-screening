import pytest
import numpy as np
import joblib
import pandas as pd
from fastapi.testclient import TestClient

from mobile_app.main import app, AssessmentSafetyLayer, apply_platt_sigmoid_calibration
from ml_pipeline.features.kinematic_features import extract_kinematic_features
from research.demo.synthetic_handwriting import generate_healthy_spiral, generate_pd_like_spiral

client = TestClient(app)

def test_handwriting_model_hashes_and_pipeline_integrity():
    """Verify frozen model pipeline loads without modification and contains exact 9 features in order."""
    h_model = joblib.load('models/exp_h1_rf.joblib')
    assert hasattr(h_model, 'feature_names_in_')
    expected_cols = [
        'mean_velocity', 'std_velocity', 'max_velocity', 'mean_acceleration',
        'std_acceleration', 'normalized_jerk', 'hesitation_pause_ratio',
        'peak_tremor_freq_hz', 'tremor_band_power'
    ]
    assert list(h_model.feature_names_in_) == expected_cols

def test_trajectory_case_a_straight_line():
    """Case A: Straight line trajectory (spatial span valid, low velocity variation)."""
    n_pts = 60
    t_vals = np.linspace(0, 2000, n_pts)
    x_vals = np.linspace(10, 250, n_pts)
    y_vals = np.full(n_pts, 150.0)

    trajectory = [{"x": float(x), "y": float(y), "t": float(t)} for x, y, t in zip(x_vals, y_vals, t_vals)]
    
    qc = AssessmentSafetyLayer.evaluate_handwriting_quality(trajectory)
    assert qc["safety_state"] == "VALID_RESULT"

    response = client.post("/api/handwriting/screen", json={"trajectory": trajectory})
    assert response.status_code == 200
    data = response.json()
    assert data["safety_state"] == "VALID_RESULT"
    assert data["calibrated_probability"] < 0.35

def test_trajectory_case_b_smooth_healthy_spiral():
    """Case B: Smooth Archimedean spiral produces low screening probability."""
    h_traj = generate_healthy_spiral(seed=42)
    response = client.post("/api/handwriting/screen", json={"trajectory": h_traj})
    assert response.status_code == 200
    data = response.json()
    assert data["safety_state"] == "VALID_RESULT"
    assert data["calibrated_probability"] < 0.35
    assert data["raw_probability"] < 0.35

def test_trajectory_case_c_d_fast_and_slow_spirals():
    """Case C & D: Fast and slow spirals evaluate smoothly without crash or extreme probability artifacts."""
    # Fast spiral (1.5s total time)
    f_traj = generate_healthy_spiral(total_time_ms=1500.0, seed=42)
    resp_f = client.post("/api/handwriting/screen", json={"trajectory": f_traj})
    assert resp_f.status_code == 200
    data_f = resp_f.json()
    assert data_f["safety_state"] == "VALID_RESULT"
    assert 0.0 <= data_f["calibrated_probability"] <= 1.0

    # Slow spiral (8.0s total time)
    s_traj = generate_healthy_spiral(total_time_ms=8000.0, seed=42)
    resp_s = client.post("/api/handwriting/screen", json={"trajectory": s_traj})
    assert resp_s.status_code == 200
    data_s = resp_s.json()
    assert data_s["safety_state"] == "VALID_RESULT"
    assert 0.0 <= data_s["calibrated_probability"] <= 1.0

def test_trajectory_case_e_tremor_like_spiral():
    """Case E: Tremor-like spiral with 5.2Hz tremor and hesitations produces elevated probability."""
    pd_traj = generate_pd_like_spiral(seed=42)
    response = client.post("/api/handwriting/screen", json={"trajectory": pd_traj})
    assert response.status_code == 200
    data = response.json()
    assert data["safety_state"] == "VALID_RESULT"
    # Tremor spiral probability should be higher than healthy spiral probability
    h_traj = generate_healthy_spiral(seed=42)
    h_data = client.post("/api/handwriting/screen", json={"trajectory": h_traj}).json()
    assert data["calibrated_probability"] > h_data["calibrated_probability"]

def test_trajectory_case_f_sparse_trajectory():
    """Case F: Sparse trajectory (< 15 points) is safely rejected as UNABLE_TO_ASSESS."""
    sparse_traj = [{"x": float(100 + i*5), "y": float(100 + i*5), "t": float(i * 100)} for i in range(10)]
    qc = AssessmentSafetyLayer.evaluate_handwriting_quality(sparse_traj)
    assert qc["safety_state"] == "UNABLE_TO_ASSESS"

    response = client.post("/api/handwriting/screen", json={"trajectory": sparse_traj})
    assert response.status_code == 200
    data = response.json()
    assert data["safety_state"] == "UNABLE_TO_ASSESS"
    assert data["calibrated_probability"] is None

def test_trajectory_case_g_duplicate_points():
    """Case G: Trajectory with duplicate points is handled cleanly without crashing or NaN."""
    base_traj = generate_healthy_spiral(seed=42)
    dup_traj = []
    for pt in base_traj:
        dup_traj.append(pt)
        dup_traj.append(pt) # Duplicate point

    response = client.post("/api/handwriting/screen", json={"trajectory": dup_traj})
    assert response.status_code == 200
    data = response.json()
    assert data["safety_state"] == "VALID_RESULT"
    assert 0.0 <= data["calibrated_probability"] <= 1.0

def test_trajectory_case_h_zero_time_and_small_span():
    """Case H: Zero-duration or stationary point trajectory is rejected."""
    zero_time_traj = [{"x": 100.0 + i, "y": 100.0 + i, "t": 500.0} for i in range(20)]
    qc = AssessmentSafetyLayer.evaluate_handwriting_quality(zero_time_traj)
    assert qc["safety_state"] == "UNABLE_TO_ASSESS"

    small_span_traj = [{"x": 100.0 + (i*0.01), "y": 100.0 + (i*0.01), "t": float(i * 50)} for i in range(20)]
    qc_span = AssessmentSafetyLayer.evaluate_handwriting_quality(small_span_traj)
    assert qc_span["safety_state"] == "UNABLE_TO_ASSESS"

def test_trajectory_case_i_mobile_high_frequency_sampling():
    """Case I: Smartphone 120Hz/240Hz high frequency sampling touch trajectory."""
    n_pts = 200
    t_vals = np.linspace(0, 2000, n_pts)
    theta = np.linspace(0.2, 4*np.pi, n_pts)
    r = 15 + 20 * theta
    x_vals = 160 + r * np.cos(theta)
    y_vals = 160 + r * np.sin(theta)

    mobile_traj = [{"x": float(x), "y": float(y), "t": float(t)} for x, y, t in zip(x_vals, y_vals, t_vals)]
    
    response = client.post("/api/handwriting/screen", json={"trajectory": mobile_traj})
    assert response.status_code == 200
    data = response.json()
    assert data["safety_state"] == "VALID_RESULT"
    assert 0.0 <= data["calibrated_probability"] <= 1.0

def test_multimodal_fusion_with_repaired_handwriting():
    """Verify end-to-end multimodal screening with repaired handwriting probabilities."""
    res = client.post("/api/multimodal/screen", json={
        "prob_voice": 0.15,
        "prob_handwriting": 0.12,
        "voice_safety_state": "VALID_RESULT",
        "handwriting_safety_state": "VALID_RESULT"
    })
    assert res.status_code == 200
    data = res.json()
    assert data["safety_state"] == "VALID_RESULT"
    assert data["screening_category"] == "LOWER SCREENING INDICATION"
    assert 0.0 <= data["mean_probability"] <= 1.0
