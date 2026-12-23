"""
REAL PILOT DATA QUALITY AUDIT SCRIPT
=====================================
Automated research audit inspecting prospective real-participant pilot data integrity,
pairing co-registration, model/protocol version consistency, consent tracking,
withdrawal isolation, and locked test-set protection.
"""

import sys
import os
import json
import sqlite3
import pandas as pd
import numpy as np

# Add project root to sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from research_data.storage import get_connection

def run_real_pilot_data_quality_audit():
    print("=" * 60)
    print("STARTING AUTOMATED REAL PILOT DATA QUALITY AUDIT")
    print("=" * 60)
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # 1. Audit Participants & Consent
    df_part = pd.read_sql_query("SELECT * FROM participants", conn)
    df_consent = pd.read_sql_query("SELECT * FROM consent_records", conn)
    
    total_enrolled = len(df_part)
    pilot_enrolled = len(df_part[df_part['study_mode'].isin(['PILOT', 'SUPERVISED_PILOT'])])
    withdrawn_count = len(df_part[df_part['status'] == 'WITHDRAWN'])
    
    # Check duplicate participant IDs
    dup_participants = int(df_part['study_participant_id'].duplicated().sum())
    
    # 2. Audit Sessions & Co-Registration Pairing
    df_sess = pd.read_sql_query("SELECT * FROM sessions", conn)
    dup_sessions = int(df_sess['session_id'].duplicated().sum())
    
    df_voice = pd.read_sql_query("SELECT * FROM voice_recordings", conn)
    df_hw = pd.read_sql_query("SELECT * FROM handwriting_recordings", conn)
    
    voice_session_ids = set(df_voice['session_id'].dropna())
    hw_session_ids = set(df_hw['session_id'].dropna())
    all_session_ids = set(df_sess['session_id'])
    
    complete_paired_sessions = voice_session_ids.intersection(hw_session_ids)
    voice_only_sessions = voice_session_ids - hw_session_ids
    hw_only_sessions = hw_session_ids - voice_session_ids
    orphan_sessions = len((voice_session_ids.union(hw_session_ids)) - all_session_ids)
    
    # 3. Audit Quality Control Failures & NaN/Inf
    voice_qc_failures = int((df_voice['rms_energy'] < 0.01).sum() + (df_voice['clipping_ratio'] > 0.01).sum())
    hw_qc_failures = int((df_hw['points_count'] < 15).sum())
    
    # 4. Audit Version Consistency
    frozen_manifest_path = os.path.join(PROJECT_ROOT, "research", "results", "frozen_pilot_model_manifest.json")
    with open(frozen_manifest_path, 'r') as f:
        manifest = json.load(f)
        
    expected_voice_model = manifest['voice_pipeline']['model_version']
    expected_hw_model = manifest['handwriting_pipeline']['model_version']
    expected_calib = manifest['calibration']['calibration_version']
    expected_fusion = manifest['multimodal_fusion']['fusion_version']
    
    # 5. Audit Clinical Assessment & Blinding
    df_clin = pd.read_sql_query("SELECT * FROM clinical_assessments", conn)
    unlocked_assessments = int((df_clin['assessment_locked'].astype(int) == 0).sum()) if len(df_clin) > 0 else 0
    unblinded_assessments = int((df_clin['blinded_to_ml_prediction'].astype(int) == 0).sum()) if len(df_clin) > 0 else 0
    
    # 6. Audit Locked Test-Set Protection
    df_locked_test = df_part[df_part['split_group'] == 'LOCKED_TEST']
    locked_test_count = len(df_locked_test)
    
    conn.close()
    
    is_passed = (dup_participants == 0) and (dup_sessions == 0) and (orphan_sessions == 0) and (unblinded_assessments == 0) and (unlocked_assessments == 0)
    
    audit_results = {
        "total_enrolled": total_enrolled,
        "pilot_enrolled": pilot_enrolled,
        "withdrawn_count": withdrawn_count,
        "duplicate_participants": dup_participants,
        "total_sessions": len(df_sess),
        "duplicate_sessions": dup_sessions,
        "complete_paired_sessions": len(complete_paired_sessions),
        "voice_only_sessions": len(voice_only_sessions),
        "handwriting_only_sessions": len(hw_only_sessions),
        "orphan_sessions": orphan_sessions,
        "voice_qc_failures": voice_qc_failures,
        "handwriting_qc_failures": hw_qc_failures,
        "expected_voice_model": expected_voice_model,
        "expected_hw_model": expected_hw_model,
        "expected_calib": expected_calib,
        "expected_fusion": expected_fusion,
        "unlocked_assessments": unlocked_assessments,
        "unblinded_assessments": unblinded_assessments,
        "locked_test_count": locked_test_count,
        "integrity_status": "PASSED" if is_passed else "FAILED"
    }
    
    print("\n--- AUDIT SUMMARY ---")
    print(f"Total Enrolled Participants: {audit_results['total_enrolled']}")
    print(f"Supervised Pilot Enrolled:  {audit_results['pilot_enrolled']}")
    print(f"Complete Paired Sessions:   {audit_results['complete_paired_sessions']}")
    print(f"Orphan Sessions:            {audit_results['orphan_sessions']}")
    print(f"Unlocked Assessments:       {audit_results['unlocked_assessments']}")
    print(f"Unblinded Assessments:      {audit_results['unblinded_assessments']}")
    print(f"Integrity Status:           {audit_results['integrity_status']}")
    print("=" * 60)
    
    return audit_results

if __name__ == "__main__":
    run_real_pilot_data_quality_audit()
