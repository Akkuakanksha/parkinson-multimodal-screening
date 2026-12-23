import os, sys
import pandas as pd
sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from research_data.storage import get_connection

def validate_pilot_dataset_integrity():
    print("Executing pilot_dataset_validation.py...", flush=True)
    conn = get_connection()
    df_part = pd.read_sql_query("SELECT * FROM participants", conn)
    df_sess = pd.read_sql_query("SELECT * FROM sessions", conn)
    conn.close()
    
    # Verify participant-level split isolation
    dev_ids = set(df_part[df_part['split_group'] == 'DEV']['study_participant_id'])
    test_ids = set(df_part[df_part['split_group'] == 'LOCKED_TEST']['study_participant_id'])
    
    overlap = dev_ids.intersection(test_ids)
    assert len(overlap) == 0, f"CRITICAL LEAKAGE: Participants overlap across splits! {overlap}"
    
    print(f"Dataset Integrity Verified: {len(df_part)} Participants, {len(df_sess)} Sessions. Zero Split Leakage.", flush=True)
    return True

if __name__ == "__main__":
    validate_pilot_dataset_integrity()
