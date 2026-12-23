import pytest
from fastapi.testclient import TestClient
from mobile_app.main import app, AssessmentSafetyLayer
from research.demo.synthetic_handwriting import generate_healthy_spiral, generate_pd_like_spiral
from research_data.storage import get_connection

client = TestClient(app)

def get_db_counts():
    """Returns exact record count in participants, sessions, and clinical_assessments."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        c_part = cursor.execute("SELECT COUNT(*) FROM participants").fetchone()[0]
        c_sess = cursor.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
        c_assess = cursor.execute("SELECT COUNT(*) FROM clinical_assessments").fetchone()[0]
        return c_part, c_sess, c_assess
    finally:
        conn.close()

def test_1_healthy_trajectory_generation():
    """1. Healthy trajectory is generated."""
    traj = generate_healthy_spiral()
    assert isinstance(traj, list)
    assert len(traj) >= 15

def test_2_pd_like_trajectory_generation():
    """2. PD-like trajectory is generated."""
    traj = generate_pd_like_spiral()
    assert isinstance(traj, list)
    assert len(traj) >= 15

def test_3_and_4_x_y_t_only_no_pressure_azimuth_altitude():
    """3 & 4. Trajectories contain ONLY x,y,t keys; no pressure, azimuth, or altitude fields."""
    for traj in [generate_healthy_spiral(), generate_pd_like_spiral()]:
        for pt in traj:
            assert set(pt.keys()) == {"x", "y", "t"}
            assert "pressure" not in pt
            assert "azimuth" not in pt
            assert "altitude" not in pt
            assert "pen_tilt" not in pt

def test_5_timestamps_are_monotonic():
    """5. Timestamps are strictly monotonic."""
    for traj in [generate_healthy_spiral(), generate_pd_like_spiral()]:
        t_vals = [p["t"] for p in traj]
        for i in range(len(t_vals) - 1):
            assert t_vals[i+1] > t_vals[i]

def test_6_and_7_passes_handwriting_qc():
    """6 & 7. Healthy and PD-like simulations pass handwriting QC."""
    h_qc = AssessmentSafetyLayer.evaluate_handwriting_quality(generate_healthy_spiral())
    pd_qc = AssessmentSafetyLayer.evaluate_handwriting_quality(generate_pd_like_spiral())
    assert h_qc["safety_state"] == "VALID_RESULT"
    assert pd_qc["safety_state"] == "VALID_RESULT"

def test_8_generates_at_least_15_points():
    """8. Both generate at least 15 points."""
    assert len(generate_healthy_spiral()) >= 15
    assert len(generate_pd_like_spiral()) >= 15

def test_9_fixed_seed_produces_reproducible_trajectories():
    """9. Fixed seed 42 produces reproducible trajectories."""
    h1 = generate_healthy_spiral(seed=42)
    h2 = generate_healthy_spiral(seed=42)
    assert h1 == h2

    p1 = generate_pd_like_spiral(seed=42)
    p2 = generate_pd_like_spiral(seed=42)
    assert p1 == p2

def test_10_11_12_demo_mode_isolation_and_zero_db_mutations():
    """10, 11, 12. Demo mode cannot enter SUPERVISED_PILOT storage or modify DB; results marked SYNTHETIC_TEST_DATA."""
    counts_before = get_db_counts()

    resp_h = client.get("/api/demo/synthetic_handwriting/healthy")
    assert resp_h.status_code == 200
    data_h = resp_h.json()
    assert data_h["synthetic_demo"] is True
    assert data_h["data_status"] == "SYNTHETIC_TEST_DATA"
    assert data_h["demo_banner"] == "SYNTHETIC DEMONSTRATION — NOT CLINICAL DATA"

    resp_p = client.get("/api/demo/synthetic_handwriting/pd_like")
    assert resp_p.status_code == 200
    data_p = resp_p.json()
    assert data_p["synthetic_demo"] is True
    assert data_p["data_status"] == "SYNTHETIC_TEST_DATA"

    counts_after = get_db_counts()
    assert counts_before == counts_after, f"Database mutated! Before: {counts_before}, After: {counts_after}"

def test_13_14_15_existing_feature_extractor_model_and_language_preserved():
    """13, 14, 15. Existing feature extractor, model, and non-diagnostic language are preserved."""
    resp = client.get("/api/demo/synthetic_handwriting/healthy")
    data = resp.json()
    feats = data["features"]
    assert set(feats.keys()) == {
        'mean_velocity', 'std_velocity', 'max_velocity', 'mean_acceleration',
        'std_acceleration', 'normalized_jerk', 'hesitation_pause_ratio',
        'peak_tremor_freq_hz', 'tremor_band_power'
    }
    category = data["screening_category"]
    assert category in ["LOWER SCREENING INDICATION", "INTERMEDIATE SCREENING INDICATION", "ELEVATED SCREENING INDICATION"]
    assert "detected" not in category.lower()
    assert "confirmed" not in category.lower()

def test_16_real_participant_workflow_remains_unchanged():
    """16. Existing real participant workflow remains fully operational and unchanged."""
    enroll_res = client.post("/api/supervised/enroll", json={"study_mode": "SUPERVISED_PILOT"})
    assert enroll_res.status_code == 200
    assert enroll_res.json()["session_stage"] == "COLLECTING"
