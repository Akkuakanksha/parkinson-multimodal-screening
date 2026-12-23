"""
PROSPECTIVE QUALITY AUDIT UNIT TESTS
===================================
Verifies automated data quality audit script execution and status reporting.
Uses SYNTHETIC_TEST_DATA — NOT CLINICAL DATA.
"""

import pytest
from research.analysis.prospective_collection_quality_audit import run_prospective_collection_quality_audit

def test_prospective_collection_quality_audit_execution():
    """Verify run_prospective_collection_quality_audit executes and returns valid audit dict."""
    res = run_prospective_collection_quality_audit()
    assert isinstance(res, dict)
    assert "total_enrolled" in res
    assert "pilot_enrolled" in res
    assert "complete_paired_sessions" in res
    assert "orphan_sessions" in res
    assert "integrity_status" in res
    assert res["integrity_status"] == "PASSED"
