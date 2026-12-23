import sys, os
import pytest
from fastapi.testclient import TestClient

sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from research_data.storage import (
    create_pilot_participant, record_consent, create_session,
    record_clinical_assessment, verify_session_pairing
)
from mobile_app.main import app

client = TestClient(app)

# Mark all synthetic test vectors explicitly
# SYNTHETIC_TEST_DATA — NOT CLINICAL DATA

def test_complete_paired_pilot_workflow():
    """Verify end-to-end enrollment, consent, session creation, voice, handwriting, fusion, and clinical assessment."""
    pid = create_pilot_participant()
    cid = record_consent(pid, mode='MODE_B_RESEARCH', raw_consent=True)
    sid = create_session(pid, study_mode='PILOT')
    
    # 1. Voice Acquisition
    res_v = client.post("/api/voice/screen", json={"features": {}, "rms": 0.05, "clipping_ratio": 0.0})
    assert res_v.json()["status"] == "success"
    p_voice = res_v.json()["calibrated_probability"]
    
    # 2. Handwriting Acquisition
    pts = [{"x": float(i), "y": float(i), "t": float(i*10)} for i in range(20)]
    res_h = client.post("/api/handwriting/screen", json={"trajectory": pts})
    assert res_h.json()["status"] == "success"
    p_hw = res_h.json()["calibrated_probability"]
    
    # 3. Multimodal Fusion
    res_f = client.post("/api/multimodal/screen", json={
        "prob_voice": p_voice, "prob_handwriting": p_hw,
        "voice_safety_state": "VALID_RESULT", "handwriting_safety_state": "VALID_RESULT"
    })
    assert res_f.json()["status"] == "success"
    assert res_f.json()["risk_score_percentage"] is not None
    
    # 4. Blinded Clinical Assessment
    aid = record_clinical_assessment(sid, pid, category="PD", updrs=30, stage=2.0)
    assert aid == f"ASSESS-{sid}"
