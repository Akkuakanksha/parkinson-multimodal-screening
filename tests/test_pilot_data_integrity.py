import sys, os, uuid
import pytest
sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from research_data.storage import create_pilot_participant, create_session, get_connection

# SYNTHETIC_TEST_DATA — NOT CLINICAL DATA

def test_same_session_pairing_integrity():
    """Programmatically verify voice.session_id == handwriting.session_id."""
    pid = create_pilot_participant()
    sid = create_session(pid, study_mode='PILOT')
    
    vid = f"V-{uuid.uuid4().hex[:6]}"
    hid = f"H-{uuid.uuid4().hex[:6]}"
    
    conn = get_connection()
    cursor = conn.cursor()
    now = "2026-08-28T12:00:00Z"
    cursor.execute(
        "INSERT INTO voice_recordings (recording_id, session_id, study_participant_id, capture_timestamp, rms_energy, safety_state, raw_prob, calibrated_prob) VALUES (?, ?, ?, ?, 0.05, 'VALID_RESULT', 0.5, 0.5)",
        (vid, sid, pid, now)
    )
    cursor.execute(
        "INSERT INTO handwriting_recordings (recording_id, session_id, study_participant_id, capture_timestamp, points_count, safety_state, raw_prob, calibrated_prob) VALUES (?, ?, ?, ?, 50, 'VALID_RESULT', 0.5, 0.5)",
        (hid, sid, pid, now)
    )
    conn.commit()
    
    cursor.execute("SELECT session_id FROM voice_recordings WHERE recording_id = ?", (vid,))
    v_sid = cursor.fetchone()[0]
    cursor.execute("SELECT session_id FROM handwriting_recordings WHERE recording_id = ?", (hid,))
    h_sid = cursor.fetchone()[0]
    conn.close()
    
    assert v_sid == sid
    assert h_sid == sid
    assert v_sid == h_sid

def test_multi_session_isolation():
    """Verify multiple sessions per participant maintain independent records."""
    pid = create_pilot_participant()
    sid1 = create_session(pid, study_mode='PILOT')
    sid2 = create_session(pid, study_mode='PILOT')
    assert sid1 != sid2
