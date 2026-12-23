import sys, os
import numpy as np
import pytest
from fastapi.testclient import TestClient

# Add project root directory to sys.path
sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from ml_pipeline.features.kinematic_features import extract_kinematic_features
from mobile_app.main import app, apply_platt_sigmoid_calibration

client = TestClient(app)

def test_trajectory_feature_extraction_parity():
    """Verify kinematic features extracted from synthetic trajectory match expected ranges and bounds."""
    np.random.seed(42)
    n_pts = 150
    t_ms = np.linspace(0, 1500, n_pts)
    theta = np.linspace(0, 4*np.pi, n_pts)
    r = 10 + 5 * theta + np.random.normal(0, 0.5, n_pts)
    x = r * np.cos(theta) + 100
    y = r * np.sin(theta) + 100
    
    feats = extract_kinematic_features(x, y, t_ms)
    
    # 9 Frozen Dynamic Kinematic Features Check
    expected_cols = [
        'mean_velocity', 'std_velocity', 'max_velocity', 'mean_acceleration',
        'std_acceleration', 'normalized_jerk', 'hesitation_pause_ratio',
        'peak_tremor_freq_hz', 'tremor_band_power'
    ]
    
    for col in expected_cols:
        assert col in feats, f"Missing feature: {col}"
        assert not np.isnan(feats[col]), f"NaN found in feature: {col}"
        assert not np.isinf(feats[col]), f"Inf found in feature: {col}"
        
    assert feats['mean_velocity'] > 0.0, "Velocity should be positive"
    assert feats['max_velocity'] >= feats['mean_velocity'], "Max velocity must be >= mean velocity"
    assert 0.0 <= feats['hesitation_pause_ratio'] <= 1.0, "Pause ratio must be in [0, 1]"
    assert 3.0 <= feats['peak_tremor_freq_hz'] <= 10.0, "Tremor freq must be in [3, 10] Hz"

def test_platt_sigmoid_calibration_bounds():
    """Verify Platt Sigmoid calibration maps raw probabilities into finite continuous bounds."""
    raw_probs = [0.0, 0.001, 0.1, 0.5, 0.9, 0.999, 1.0]
    for rp in raw_probs:
        cp = apply_platt_sigmoid_calibration(rp)
        assert 0.0 < cp < 1.0, f"Calibrated probability out of bounds: {cp}"

def test_api_handwriting_screening_endpoint():
    """Verify /api/handwriting/screen endpoint consumes (x,y,t) trajectories and returns calibrated probabilities."""
    n_pts = 100
    t_ms = np.linspace(0, 1000, n_pts)
    theta = np.linspace(0, 2*np.pi, n_pts)
    x = 100 + 50 * np.cos(theta)
    y = 100 + 50 * np.sin(theta)
    
    trajectory_payload = [{"x": float(x[i]), "y": float(y[i]), "t": float(t_ms[i])} for i in range(n_pts)]
    
    response = client.post("/api/handwriting/screen", json={"trajectory": trajectory_payload})
    assert response.status_code == 200, f"Endpoint failed: {response.text}"
    
    data = response.json()
    assert data["status"] == "success"
    assert "calibrated_probability" in data
    assert 0.0 < data["calibrated_probability"] < 1.0
    assert len(data["features_extracted"]) == 9

def test_api_voice_screening_endpoint():
    """Verify /api/voice/screen endpoint consumes acoustic features and returns calibrated probabilities."""
    response = client.post("/api/voice/screen", json={"features": {}})
    assert response.status_code == 200, f"Endpoint failed: {response.text}"
    
    data = response.json()
    assert data["status"] == "success"
    assert "calibrated_probability" in data
    assert 0.0 < data["calibrated_probability"] < 1.0
    assert len(data["features_extracted"]) == 22

def test_api_multimodal_fusion_endpoint():
    """Verify /api/multimodal/screen endpoint returns Multimodal Research Screening Score and non-diagnostic risk category."""
    response = client.post("/api/multimodal/screen", json={"prob_voice": 0.2, "prob_handwriting": 0.3})
    assert response.status_code == 200, f"Endpoint failed: {response.text}"
    
    data = response.json()
    assert data["status"] == "success"
    assert data["screening_title"] == "Supervised Research Screening Result"
    assert data["screening_category"] == "LOWER SCREENING INDICATION"
    assert 0.0 <= data["risk_score_percentage"] <= 100.0
