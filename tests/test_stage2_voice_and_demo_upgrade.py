import pytest, io, hashlib
from fastapi.testclient import TestClient
from mobile_app.main import app

client = TestClient(app)

def test_voice_screening_upload_file_valid():
    """Verify /api/voice/upload processes uploaded audio bytes correctly."""
    from research.demo.synthetic_voice import generate_synthetic_audio_wav
    wav_bytes = generate_synthetic_audio_wav(seed=42)

    files = {"file": ("test_recording.wav", io.BytesIO(wav_bytes), "audio/wav")}
    response = client.post("/api/voice/upload", files=files)
    assert response.status_code == 200
    data = response.json()

    assert data["safety_state"] == "VALID_RESULT"
    assert data["diagnostic_stage"] == "COMPLETE_SUCCESS"
    assert "calibrated_probability" in data
    assert len(data["features_extracted"]) == 22
    assert data["acquisition_metadata"]["audio_format"] == "WAV"

def test_voice_screening_upload_file_too_short():
    """Verify /api/voice/upload rejects short audio bytes without crashing."""
    short_bytes = b"RIFF" + b"\x00" * 50
    files = {"file": ("short.wav", io.BytesIO(short_bytes), "audio/wav")}
    response = client.post("/api/voice/upload", files=files)
    assert response.status_code == 200
    data = response.json()

    assert data["safety_state"] == "UNABLE_TO_ASSESS"
    assert data["diagnostic_stage"] == "AUDIO_QUALITY_CHECK_FAILED"

def test_voice_screening_json_payload_backward_compatibility():
    """Verify /api/voice/screen accepts JSON payload for backward compatibility."""
    payload = {
        "features": {
            "MDVP:Fo(Hz)": 145.2,
            "MDVP:Jitter(%)": 0.0062,
            "MDVP:Shimmer(dB)": 0.282
        },
        "rms": 0.05,
        "clipping_ratio": 0.0
    }
    response = client.post("/api/voice/screen", json=payload)
    assert response.status_code == 200
    data = response.json()

    assert data["safety_state"] == "VALID_RESULT"
    assert "calibrated_probability" in data

def test_demo_voice_audio_endpoints_valid_wav():
    """Verify /api/demo/voice/audio/healthy and /api/demo/voice/audio/pd_like return valid PCM WAV bytes."""
    resp1 = client.get("/api/demo/voice/audio/healthy")
    assert resp1.status_code == 200
    assert resp1.headers["content-type"] == "audio/wav"
    wav_bytes1 = resp1.content
    assert wav_bytes1[:4] == b"RIFF"
    assert wav_bytes1[8:12] == b"WAVE"
    assert len(wav_bytes1) > 1000

    resp2 = client.get("/api/demo/voice/audio/pd_like")
    assert resp2.status_code == 200
    assert resp2.headers["content-type"] == "audio/wav"
    wav_bytes2 = resp2.content
    assert wav_bytes2[:4] == b"RIFF"
    assert wav_bytes2[8:12] == b"WAVE"
    assert len(wav_bytes2) > 1000

def test_multimodal_handwriting_result_transfer_and_fusion():
    """Verify handwriting probability from /api/handwriting/screen is successfully passed into /api/multimodal/screen."""
    prob_v = 0.284
    hw_traj = [{"x": 100.0 + i, "y": 100.0 + i, "t": i * 10} for i in range(50)]
    resp_hw = client.post("/api/handwriting/screen", json={"trajectory": hw_traj})
    assert resp_hw.status_code == 200
    data_hw = resp_hw.json()
    assert data_hw["safety_state"] == "VALID_RESULT"
    prob_h = data_hw["calibrated_probability"]
    assert prob_h is not None

    resp_fusion = client.post("/api/multimodal/screen", json={
        "prob_voice": prob_v,
        "prob_handwriting": prob_h,
        "voice_safety_state": "VALID_RESULT",
        "handwriting_safety_state": "VALID_RESULT"
    })
    assert resp_fusion.status_code == 200
    data_fusion = resp_fusion.json()
    assert data_fusion["status"] == "success"
    assert data_fusion["safety_state"] == "VALID_RESULT"
    assert "mean_probability" in data_fusion
    assert "percentile_2_5" in data_fusion
    assert "percentile_97_5" in data_fusion
    assert data_fusion["modality_breakdown"]["voice_calibrated_probability"] == round(prob_v, 6)
    assert data_fusion["modality_breakdown"]["handwriting_calibrated_probability"] == round(prob_h, 6)

def test_real_multimodal_session_does_not_use_demo_defaults():
    """Verify real participant session passes actual dynamic model probabilities and does not use hardcoded 98.7% or 13.0% defaults."""
    prob_v = 0.421
    prob_h = 0.285

    resp_fusion = client.post("/api/multimodal/screen", json={
        "prob_voice": prob_v,
        "prob_handwriting": prob_h,
        "voice_safety_state": "VALID_RESULT",
        "handwriting_safety_state": "VALID_RESULT"
    })
    assert resp_fusion.status_code == 200
    data = resp_fusion.json()

    assert data["modality_breakdown"]["voice_calibrated_probability"] == 0.421
    assert data["modality_breakdown"]["handwriting_calibrated_probability"] == 0.285
    assert data["modality_breakdown"]["voice_calibrated_probability"] != 0.987
    assert data["modality_breakdown"]["handwriting_calibrated_probability"] != 0.130

def test_frozen_model_hashes_unchanged():
    """Verify cryptographic SHA-256 hashes of models and manifest remain 100% matched."""
    v_path = r'c:\Users\chinm\OneDrive\Desktop\Final year project\models\exp_v1_rf.joblib'
    h_path = r'c:\Users\chinm\OneDrive\Desktop\Final year project\models\exp_h1_rf.joblib'
    m_path = r'c:\Users\chinm\OneDrive\Desktop\Final year project\research\results\frozen_pilot_model_manifest.json'

    v_hash = hashlib.sha256(open(v_path, 'rb').read()).hexdigest()
    h_hash = hashlib.sha256(open(h_path, 'rb').read()).hexdigest()
    m_hash = hashlib.sha256(open(m_path, 'rb').read()).hexdigest()

    assert v_hash == "aee8c8f28a0231e1c1be02ed16a87d200b1f3eb4107250cb9702b13ea3f06ccb"
    assert h_hash == "d3568c34ad6020f793af85913f251a32119754d9e7c3b77cade9f91f1abd22ef"
    assert m_hash == "01e2272b4725947cc5bc3427479b688b2bdf599c65dfde4e91659c3b33bed620"
