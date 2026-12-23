"""
PROSPECTIVE SAME-SESSION PAIRING UNIT TESTS
==========================================
Verifies hard server-side assertions for same-participant and same-session multimodal co-registration.
Uses SYNTHETIC_TEST_DATA — NOT CLINICAL DATA.
"""

import pytest
from research_data.storage import assert_session_pairing

def test_valid_same_session_pairing():
    """Verify matching session_id and participant_id pass pairing assertions."""
    assert assert_session_pairing("S-001", "P-001", "P-001", "S-001", "S-001") is True

def test_cross_participant_pairing_rejection():
    """Verify mismatched participant_ids raise ValueError."""
    with pytest.raises(ValueError, match="Cross-participant pairing rejected"):
        assert_session_pairing("S-001", "P-001", "P-002", "S-001", "S-001")

def test_cross_session_pairing_rejection():
    """Verify mismatched session_ids raise ValueError."""
    with pytest.raises(ValueError, match="Cross-session pairing rejected"):
        assert_session_pairing("S-001", "P-001", "P-001", "S-001", "S-002")
