import sys, os
import pytest
sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from research_data.storage import create_participant, create_session, record_clinical_assessment, get_blinded_clinical_assessment

# SYNTHETIC_TEST_DATA — NOT CLINICAL DATA

def test_server_side_clinician_blinding_enforcement():
    """Verify server-side exclusion of ML prediction probabilities from clinician assessment responses."""
    pid = create_participant()
    sid = create_session(pid)
    record_clinical_assessment(sid, pid, category="PD", updrs=28, stage=2.0, assessor_id="DOC-777")
    
    blinded = get_blinded_clinical_assessment(sid)
    assert blinded["diagnostic_category"] == "PD"
    assert blinded["blinded_to_ml_prediction"] == 1
    assert "prob_fused" not in blinded
    assert "prob_voice" not in blinded
    assert "prob_handwriting" not in blinded
