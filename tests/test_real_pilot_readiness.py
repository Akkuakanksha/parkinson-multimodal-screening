"""
Unit Tests for Real Pilot Readiness & Monte Carlo Fusion Engine
================================================================
Validates:
1. Monte Carlo uncertainty-aware fusion output bounds and seed reproducibility.
2. 5-method fusion comparison engine and version tags.
3. Participant-grouped statistical analysis with 95% CIs.
4. Smartphone device robustness analysis and Kruskal-Wallis testing.
5. UNABLE TO ASSESS safety responses for degraded inputs.
"""

import pytest
import numpy as np
import pandas as pd

from research.fusion.monte_carlo_fusion import run_monte_carlo_fusion, VERSION as MC_VERSION
from ml_pipeline.fusion.fusion_engine import MultimodalFusionEngine, FUSION_METHOD_VERSIONS
from research.analysis.pilot_real_data_analysis import evaluate_pilot_data_with_participant_grouping, calculate_single_evaluation_metrics
from research.analysis.pilot_device_analysis import analyze_device_robustness
from mobile_app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_monte_carlo_fusion_reproducibility():
    """Verify Monte Carlo fusion returns reproducible metrics with fixed seed."""
    res1 = run_monte_carlo_fusion(0.6, 0.7, seed=42)
    res2 = run_monte_carlo_fusion(0.6, 0.7, seed=42)

    assert res1["fusion_config"]["fusion_version"] == MC_VERSION
    assert res1["mean"] == res2["mean"]
    assert res1["median"] == res2["median"]
    assert res1["std"] == res2["std"]
    assert res1["percentile_2_5"] == res2["percentile_2_5"]
    assert res1["percentile_97_5"] == res2["percentile_97_5"]
    assert len(res1["samples"]) == 10000

def test_monte_carlo_fusion_percentile_bounds():
    """Verify 2.5 percentile < median < 97.5 percentile."""
    res = run_monte_carlo_fusion(0.55, 0.65, seed=42)
    assert res["percentile_2_5"] <= res["median"] <= res["percentile_97_5"]

def test_five_fusion_methods_evaluation():
    """Verify MultimodalFusionEngine computes all 5 versioned fusion strategies."""
    res_all = MultimodalFusionEngine.evaluate_all_fusion_methods(0.4, 0.8)
    
    assert "voice_only" in res_all
    assert "handwriting_only" in res_all
    assert "simple_average" in res_all
    assert "weighted_probability" in res_all
    assert "monte_carlo_uncertainty" in res_all

    assert res_all["voice_only"]["version"] == "VOICE_ONLY_V1"
    assert res_all["handwriting_only"]["version"] == "HANDWRITING_ONLY_V1"
    assert res_all["simple_average"]["version"] == "SIMPLE_AVG_V1"
    assert res_all["weighted_probability"]["version"] == "WEIGHTED_PROB_V1"
    assert res_all["monte_carlo_uncertainty"]["version"] == MC_VERSION

    assert res_all["simple_average"]["fused_probability"] == 0.6

def test_pilot_data_participant_grouped_bootstrap():
    """Verify participant-level cluster bootstrapping with repeated sessions."""
    data = {
        "study_participant_id": ["P001", "P001", "P002", "P002", "P003", "P003", "P004", "P004"],
        "ground_truth_label": [1, 1, 0, 0, 1, 1, 0, 0],
        "calibrated_probability": [0.85, 0.82, 0.15, 0.18, 0.78, 0.80, 0.22, 0.25]
    }
    df = pd.DataFrame(data)
    
    eval_res = evaluate_pilot_data_with_participant_grouping(df, n_bootstraps=50, seed=42)
    assert eval_res["status"] == "SUCCESS"
    assert eval_res["participant_count"] == 4
    assert eval_res["session_count"] == 8
    assert "roc_auc" in eval_res["metrics"]
    assert eval_res["metrics"]["roc_auc"]["point_estimate"] == 1.0

def test_device_robustness_analysis():
    """Verify smartphone device robustness analysis with Kruskal-Wallis test."""
    data = {
        "device_model": ["Pixel 8", "Pixel 8", "Galaxy S24", "Galaxy S24", "iPhone 15", "iPhone 15"],
        "calibrated_probability": [0.6, 0.62, 0.58, 0.61, 0.59, 0.63],
        "ground_truth_label": [1, 1, 0, 0, 1, 0]
    }
    df = pd.DataFrame(data)
    
    dev_res = analyze_device_robustness(df)
    assert dev_res["status"] == "SUCCESS"
    assert dev_res["device_count"] == 3
    assert dev_res["device_identity_used_as_feature"] is False
    assert "prediction_kruskal_wallis" in dev_res

def test_unable_to_assess_safety_endpoints():
    """Verify endpoints return UNABLE_TO_ASSESS when quality fails."""
    # Voice clipping > 1%
    v_res = client.post("/api/voice/screen", json={"clipping_ratio": 0.05})
    assert v_res.status_code == 200
    assert v_res.json()["safety_state"] == "UNABLE_TO_ASSESS"
    assert v_res.json()["calibrated_probability"] is None

    # Handwriting < 15 points
    h_res = client.post("/api/handwriting/screen", json={"trajectory": [{"x": 1.0, "y": 1.0, "t": 10.0}]})
    assert h_res.status_code == 200
    assert h_res.json()["safety_state"] == "UNABLE_TO_ASSESS"
    assert h_res.json()["calibrated_probability"] is None
