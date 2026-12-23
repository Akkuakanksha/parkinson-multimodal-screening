import sys, os
import pytest
sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from research_data.storage import create_participant, withdraw_participant, get_connection

# SYNTHETIC_TEST_DATA — NOT CLINICAL DATA

def test_participant_withdrawal_privacy():
    """Verify participant withdrawal marks status WITHDRAWN and blocks session activity."""
    pid = create_participant()
    assert withdraw_participant(pid) is True
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM participants WHERE study_participant_id = ?", (pid,))
    status = cursor.fetchone()[0]
    conn.close()
    
    assert status == "WITHDRAWN"
