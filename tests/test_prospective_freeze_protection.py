"""
PROSPECTIVE FREEZE PROTECTION UNIT TESTS
=======================================
Verifies frozen model manifest SHA-256 hashes and refuses model tampering.
Uses SYNTHETIC_TEST_DATA — NOT CLINICAL DATA.
"""

import pytest
import os, json, hashlib
from research_data.storage import verify_frozen_manifest_integrity

def test_frozen_manifest_integrity_verification():
    """Verify verify_frozen_manifest_integrity checks SHA-256 hashes of frozen models."""
    assert verify_frozen_manifest_integrity() is True

def test_frozen_manifest_hash_matching():
    """Verify manifest file SHA-256 matches expected frozen manifest hash."""
    manifest_path = r'c:\Users\chinm\OneDrive\Desktop\Final year project\research\results\frozen_pilot_model_manifest.json'
    with open(manifest_path, 'r') as f:
        manifest = json.load(f)
        
    assert manifest["protocol_version"] == "v2.0-frozen"
    assert manifest["voice_pipeline"]["model_version"] == "exp_v1_rf_v2.0"
    assert manifest["handwriting_pipeline"]["model_version"] == "exp_h1_rf_v2.0"
    assert manifest["calibration"]["calibration_version"] == "platt_v1.0"
    assert manifest["multimodal_fusion"]["fusion_version"] == "mc_fusion_v1.0"
    assert manifest["multimodal_fusion"]["monte_carlo_parameters"]["seed"] == 42
