# REAL PARTICIPANT PROSPECTIVE COLLECTION STATUS

**Protocol Version:** `v2.0-frozen`  
**Manifest Identifier:** `MANIFEST-PILOT-v2.0-FROZEN-20260828`  
**Last Audit Timestamp:** 2026-08-28T18:45:39Z  
**Overall Collection Status:** `NO REAL PARTICIPANT ENROLLED — COLLECTION NOT YET COMMENCED`

---

## 1. Real Prospective Cohort Registry

| Participant Pseudonym | Session ID | Enrollment Date | Voice QC | Handwriting QC | Pairing Status | Clinician Assessment | Blinding & Locking | Protocol Deviations | Audit Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| *None* | *None* | *None* | *None* | *None* | *None* | *None* | *None* | *None* | *Awaiting Participant #1* |

---

## 2. Summary Database Baseline Metrics

* **Genuine Prospective Participants Enrolled:** `0`
* **Valid Prospective Paired Sessions:** `0`
* **Independent Clinical Ground-Truth Records:** `0`
* **Logged Protocol Deviations:** `0`
* **Withdrawn Participants:** `0`
* **Real Locked Test Participants:** `0`
* **Automated Data-Quality Audit:** `PASSED (Zero orphan sessions, zero unblinded records)`
* **Cryptographic Frozen Model Integrity:** `100% MATCHED`

---

## 3. Mandatory Protocol Safeguards & Disclaimers

1. **Zero Data Fabrication Policy:** Synthetic or development data are strictly isolated and will never be presented as prospective clinical evidence.
2. **Frozen Model Weights:** ML models (`exp_v1_rf_v2.0` & `exp_h1_rf_v2.0`), Platt calibration (`platt_v1.0`), Monte Carlo uncertainty fusion (`mc_fusion_v1.0`, seed=42), and screening thresholds (`0.35` / `0.65`) are strictly locked against modification or re-training.
3. **Double-Blind Release Barrier:** Clinician assessment forms remain blinded (`blinded_to_ml_prediction = TRUE`) and locked (`assessment_locked = TRUE`) before ML screening predictions are released.
4. **Clinical Validation Disclaimer:** System status is **SOFTWARE / INFRASTRUCTURE VALIDATED**. Clinical accuracy metrics (ROC-AUC, Sensitivity, Specificity) remain **NOT AVAILABLE** until genuine prospective recruitment ($N=100$) and formal data lock are complete.
