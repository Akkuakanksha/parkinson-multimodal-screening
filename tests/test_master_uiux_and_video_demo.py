import pytest, hashlib, os
from fastapi.testclient import TestClient
from mobile_app.main import app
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

def test_api_system_metrics_endpoint():
    """Verify /api/system/metrics returns accurate dataset info and frozen model hashes."""
    response = client.get("/api/system/metrics")
    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "success"
    assert data["protocol_version"] == "v2.0-frozen"
    assert data["voice_feature_count"] == 22
    assert data["handwriting_feature_count"] == 9
    assert data["frozen_hashes"]["voice_model_sha256"] == "aee8c8f28a0231e1c1be02ed16a87d200b1f3eb4107250cb9702b13ea3f06ccb"
    assert data["frozen_hashes"]["handwriting_model_sha256"] == "d3568c34ad6020f793af85913f251a32119754d9e7c3b77cade9f91f1abd22ef"
    assert data["frozen_hashes"]["manifest_sha256"] == "01e2272b4725947cc5bc3427479b688b2bdf599c65dfde4e91659c3b33bed620"

def test_demo_isolation_zero_db_mutations_all_endpoints():
    """Verify calling all synthetic demo endpoints results in ZERO database mutations."""
    counts_before = get_db_counts()

    endpoints = [
        "/api/demo/normal",
        "/api/demo/affected",
        "/api/demo/synthetic_voice/healthy",
        "/api/demo/synthetic_voice/pd_like",
        "/api/demo/synthetic_handwriting/healthy",
        "/api/demo/synthetic_handwriting/pd_like",
        "/api/demo/multimodal/healthy",
        "/api/demo/multimodal/pd_like"
    ]

    for ep in endpoints:
        res = client.get(ep)
        assert res.status_code == 200
        d = res.json()
        assert d.get("synthetic_demo") is True or d.get("demo_mode") is True

    counts_after = get_db_counts()
    assert counts_before == counts_after, f"Database mutated during demo calls! Before: {counts_before}, After: {counts_after}"

def test_non_diagnostic_language_enforced():
    """Verify screening categories across all endpoints strictly use non-diagnostic risk terms."""
    endpoints = [
        "/api/demo/synthetic_voice/healthy",
        "/api/demo/synthetic_voice/pd_like",
        "/api/demo/synthetic_handwriting/healthy",
        "/api/demo/synthetic_handwriting/pd_like",
        "/api/demo/multimodal/healthy",
        "/api/demo/multimodal/pd_like"
    ]

    prohibited_words = ["detected", "confirmed", "you have parkinson", "patient has parkinson", "diagnosis confirmed"]

    for ep in endpoints:
        res = client.get(ep)
        data = res.json()
        cat = data.get("screening_category", "").lower()
        disc = data.get("disclaimer", "").lower()

        assert any(allowed in data.get("screening_category", "") for allowed in ["LOWER SCREENING INDICATION", "INTERMEDIATE SCREENING INDICATION", "ELEVATED SCREENING INDICATION"])

        for pw in prohibited_words:
            assert pw not in cat, f"Prohibited word '{pw}' found in screening category: {cat}"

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
