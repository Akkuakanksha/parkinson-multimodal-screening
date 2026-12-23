import sys, os
import numpy as np
import pytest
from fastapi.testclient import TestClient

sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from mobile_app.main import (
    app, apply_platt_sigmoid_calibration, AssessmentSafetyLayer, ProvisionalEqualWeightFusion
)

client = TestClient(app)

def test_valid_input_safety_pass():
    """Verify valid voice and handwriting payloads return VALID_RESULT safety state."""
    voice_eval = AssessmentSafetyLayer.evaluate_voice_quality({}, rms=0.05, clipping_ratio=0.0)
    assert voice_eval["safety_state"] == "VALID_RESULT"
    
    pts = [{"x": float(i), "y": float(i), "t": float(i*10)} for i in range(20)]
    hw_eval = AssessmentSafetyLayer.evaluate_handwriting_quality(pts)
    assert hw_eval["safety_state"] == "VALID_RESULT"

def test_silent_audio_safety_failure():
    """Verify silent audio payload (RMS < 0.01) triggers UNABLE_TO_ASSESS safety status."""
    response = client.post("/api/voice/screen", json={"features": {}, "rms": 0.001, "clipping_ratio": 0.0})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "unable_to_assess"
    assert data["safety_state"] == "UNABLE_TO_ASSESS"

def test_clipped_audio_safety_failure():
    """Verify clipped audio payload (clipping > 1%) triggers UNABLE_TO_ASSESS safety status."""
    response = client.post("/api/voice/screen", json={"features": {}, "rms": 0.05, "clipping_ratio": 0.05})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "unable_to_assess"
    assert data["safety_state"] == "UNABLE_TO_ASSESS"

def test_short_trajectory_safety_failure():
    """Verify short handwriting trajectory (< 15 points) triggers UNABLE_TO_ASSESS safety status."""
    pts = [{"x": float(i), "y": float(i), "t": float(i*10)} for i in range(5)]
    response = client.post("/api/handwriting/screen", json={"trajectory": pts})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "unable_to_assess"
    assert data["safety_state"] == "UNABLE_TO_ASSESS"

def test_non_monotonic_timestamps_safety_failure():
    """Verify non-monotonic touch timestamps trigger UNABLE_TO_ASSESS safety status."""
    pts = [{"x": 10.0, "y": 20.0, "t": 100.0}, {"x": 12.0, "y": 22.0, "t": 90.0}] + [{"x": float(i), "y": float(i), "t": float(i*10 + 200)} for i in range(15)]
    response = client.post("/api/handwriting/screen", json={"trajectory": pts})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "unable_to_assess"
    assert data["safety_state"] == "UNABLE_TO_ASSESS"

def test_multimodal_safety_unable_to_assess():
    """Verify multimodal fusion returns UNABLE_TO_ASSESS when a modality fails safety validation."""
    payload = {
        "prob_voice": 0.5,
        "prob_handwriting": 0.5,
        "voice_safety_state": "LOW_INPUT_QUALITY",
        "handwriting_safety_state": "VALID_RESULT"
    }
    response = client.post("/api/multimodal/screen", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "unable_to_assess"
    assert data["safety_state"] == "UNABLE_TO_ASSESS"
    assert data["risk_score_percentage"] is None

def test_platt_calibration_bounds_extended():
    """Verify Platt Sigmoid calibration maps p≈0, p≈1, p=0.5 into continuous bounds."""
    cp_0 = apply_platt_sigmoid_calibration(0.0)
    cp_half = apply_platt_sigmoid_calibration(0.5)
    cp_1 = apply_platt_sigmoid_calibration(1.0)
    
    assert 0.0 < cp_0 < 1e-4
    assert 0.49 < cp_half < 0.51
    assert 0.9999 < cp_1 < 1.0

def test_modular_equal_weight_fusion():
    """Verify ProvisionalEqualWeightFusion correctly aggregates logit probabilities."""
    fused_p = ProvisionalEqualWeightFusion.fuse(0.2, 0.3)
    assert 0.2 < fused_p < 0.3
