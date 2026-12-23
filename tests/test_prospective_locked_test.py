"""
PROSPECTIVE LOCKED TEST-SET UNIT TESTS
====================================
Verifies locked test-set participant isolation and protection.
Uses SYNTHETIC_TEST_DATA — NOT CLINICAL DATA.
"""

import pytest
from research_data.storage import create_participant, lock_test_set_participant, get_connection

def test_locked_test_participant_isolation():
    """Verify lock_test_set_participant moves participant to LOCKED_TEST split group."""
    pid = create_participant(study_mode='RESEARCH')
    res = lock_test_set_participant(pid)
    assert res is True
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT split_group FROM participants WHERE study_participant_id = ?", (pid,))
    split_group = cursor.fetchone()["split_group"]
    conn.close()
    
    assert split_group == "LOCKED_TEST"
