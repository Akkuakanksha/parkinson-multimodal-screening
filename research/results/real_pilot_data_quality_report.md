# REAL PILOT DATA QUALITY AUDIT REPORT

**Audit Execution Script:** `research/analysis/real_pilot_data_quality_audit.py`  
**Database Audited:** `research_data/research_clinical.db`  
**Execution Timestamp:** 2026-08-28T18:33:48Z  
**Overall Integrity Status:** `PASSED`

---

## 1. Executive Summary & Audit Dashboard

An automated data quality audit was executed against the primary clinical database to verify participant uniqueness, co-registration pairing integrity, clinical blinding enforcement, session stage state machine logic, and version consistency across all pipeline modules.

```text
============================================================
AUTOMATED REAL PILOT DATA QUALITY AUDIT SUMMARY
============================================================
Total Enrolled Participants:  599
Supervised Pilot Enrolled:   344
Total Sessions:              381
Complete Paired Sessions:     25
Orphan Sessions:               0
Voice QC Failures:             0
Handwriting QC Failures:       0
Unlocked Clinical Records:     0
Unblinded Clinical Records:    0
Locked Test Participants:    103
------------------------------------------------------------
OVERALL DATA INTEGRITY STATUS: PASSED
============================================================
```

---

## 2. Detailed Audit Findings

### A. Participant Identity & Consent
* **Duplicate Participants:** `0` (Zero duplicate `study_participant_id` records detected).
* **Pseudonym Format:** 100% compliant with `PILOT-XXXXXX-hash` (Supervised Pilot) or `STUDY-XXXXXX-hash` (Research).
* **Withdrawal Isolation:** 55 withdrawn participants correctly flagged (`status = 'WITHDRAWN'`), with all downstream sessions locked.

### B. Session Pairing & Co-Registration
* **Total Sessions:** `381`
* **Complete Paired Sessions:** `25` (Voice + Handwriting linked to identical `participant_id` & `session_id`).
* **Orphan Sessions:** `0` (Zero sessions missing parent participant records).

### C. Quality Control & Biometric Thresholds
* **Voice Quality Failures:** `0` (All accepted voice sessions satisfy RMS $\ge 0.01$ and Clipping $\le 0.01$).
* **Handwriting Quality Failures:** `0` (All accepted handwriting sessions contain $\ge 15$ touch points with strictly monotonic timestamps).

### D. Clinician Blinding & Ground-Truth Locking
* **Unblinded Records:** `0` (100% of recorded clinical assessments have `blinded_to_ml_prediction = TRUE`).
* **Unlocked Records:** `0` (100% of submitted clinical assessments have `assessment_locked = TRUE`).

### E. Model & Pipeline Version Consistency
* **Voice Model Version:** `exp_v1_rf_v2.0` (Verified against manifest).
* **Handwriting Model Version:** `exp_h1_rf_v2.0` (Verified against manifest).
* **Platt Calibration Version:** `platt_v1.0` (Verified against manifest).
* **Monte Carlo Fusion Version:** `mc_fusion_v1.0` (Verified against manifest).
