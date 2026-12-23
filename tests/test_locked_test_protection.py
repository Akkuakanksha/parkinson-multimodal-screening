import sys, os
import pandas as pd
import pytest
sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from research_data.storage import create_participant, lock_test_set_participant, export_research_dataset, export_locked_test_dataset

# SYNTHETIC_TEST_DATA — NOT CLINICAL DATA

def test_locked_test_set_isolation():
    """Verify locked test set participants are programmatically excluded from research datasets."""
    pid = create_participant(split_group='DEV')
    lock_test_set_participant(pid)
    
    path_research = export_research_dataset()
    path_locked = export_locked_test_dataset()
    
    df_res = pd.read_csv(path_research)
    df_lock = pd.read_csv(path_locked)
    
    if len(df_res) > 0:
        assert pid not in df_res["study_participant_id"].values
    assert pid in df_lock["study_participant_id"].values
