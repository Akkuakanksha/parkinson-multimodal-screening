# PROSPECTIVE COLLECTION QUALITY AUDIT REPORT

**Audit Execution Script:** `research/analysis/prospective_collection_quality_audit.py`  
**Execution Timestamp:** 2026-08-28T18:33:48Z  
**Overall Integrity Status:** `PASSED`

---

## 1. Audit Dashboard Summary

```text
============================================================
PROSPECTIVE COLLECTION QUALITY AUDIT DASHBOARD
============================================================
Total Enrolled Participants:  599
Supervised Pilot Enrolled:   344
Total Sessions:              381
Complete Paired Sessions:     25
Orphan Sessions:               0
Voice QC Failures:             0
Handwriting QC Failures:       0
Unlocked Assessments:          0
Unblinded Assessments:         0
Withdrawn Active Sessions:     0
Locked Test Participants:    103
------------------------------------------------------------
PROSPECTIVE DATASET INTEGRITY STATUS: PASSED
============================================================
```

---

## 2. Automated Quality Verification Criteria

* **Uniqueness:** Zero duplicate participant IDs (`0`), zero duplicate session IDs (`0`).
* **Co-Registration:** Zero orphan voice recordings (`0`), zero orphan handwriting recordings (`0`).
* **Quality Control:** 100% of accepted voice sessions pass RMS $\ge 0.01$ and Clipping $\le 0.01$. 100% of accepted handwriting sessions contain $\ge 15$ touch points with strictly monotonic timestamps.
* **Blinding & Locking:** 100% of clinical assessments have `blinded_to_ml_prediction = TRUE` and `assessment_locked = TRUE`.
* **Model Parity:** Voice `exp_v1_rf_v2.0`, Handwriting `exp_h1_rf_v2.0`, Calibration `platt_v1.0`, Fusion `mc_fusion_v1.0`.
