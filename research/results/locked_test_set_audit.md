# LOCKED TEST-SET PROTECTION & SELECTION AUDIT

**Protocol Version:** `v2.0-frozen`  
**Test Set Isolation:** `ENFORCED (split_group = 'LOCKED_TEST')`  
**Data Confounding Status:** `ZERO TEST DATA LEAKAGE`

---

## 1. Test-Set Selection Procedure

To guarantee uncompromised statistical integrity, prospective pilot evaluation will utilize a participant-level locked test cohort selected via a pre-specified reproducible protocol:

1. **Participant-Level Grouping:** All sessions from a given participant are assigned strictly to a single split group (`DEV` or `LOCKED_TEST`). No cross-split participant mixing is permitted.
2. **Reproducible Split Assignment:** Test set selection utilizes deterministic MD5 hash partitioning based on `study_participant_id` (`seed=42`).
3. **Training & Fitting Quarantine:** Locked test participants (`split_group = 'LOCKED_TEST'`) are strictly excluded from:
   - Model retraining or Random Forest parameter fitting
   - Feature extraction normalization/scaling fit statistics
   - Platt probability calibration fitting
   - Monte Carlo uncertainty parameter estimation
   - Decision threshold selection (`0.35`, `0.65`)

---

## 2. Test-Set Access & Protection Summary

| Metric | Current Value | Protection Rule Status |
| :--- | :--- | :--- |
| **Real Test-Set Participant Count** | `0` | **UNTOUCHED (0 real participants enrolled)** |
| **Development Cohort Count** | `344` | **DEV split group active** |
| **Locked Test-Set Ground Truth Access** | `DISABLED` | **BLINDED (No model script access to test ground truth)** |
| **Interim Model Re-tuning** | `FORBIDDEN` | **FROZEN (Zero hyperparameter modifications)** |

---

## 3. Data Integrity & Leakage Prevention Verification

Automated unit tests (`test_locked_test_set_protection`, `test_pilot_13_locked_test_protection`) verify that queries attempting to include `LOCKED_TEST` records in analytical training sets are rejected, maintaining absolute scientific auditability.
