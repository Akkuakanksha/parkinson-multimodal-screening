# PROSPECTIVE COLLECTION READINESS AUDIT

**Protocol Version:** `v2.0-frozen`  
**Software Version:** `2.0.0`  
**Audit Date:** 2026-08-28  
**Readiness Status:** `SYSTEM READY FOR PROSPECTIVE DATA COLLECTION`

---

## 1. Twenty-One Point Readiness Checklist

1. **Frozen Model Manifest Match:** `models/exp_v1_rf.joblib` and `models/exp_h1_rf.joblib` SHA-256 hashes match manifest 100%. (PASS)
2. **Feature Specification Parity:** Oxford 22 acoustic features and 9 dynamic kinematic features ($x,y,t$ only) verified. (PASS)
3. **Calibration & Fusion Lock:** `platt_v1.0` and `mc_fusion_v1.0` locked (`seed=42`). (PASS)
4. **Participant Pseudonymization:** Format `PILOT-XXXXXX-hash` isolated from PII linkage tables. (PASS)
5. **Same-Session Pairing:** `assert_session_pairing` enforces identical `participant_id` & `session_id`. (PASS)
6. **Voice Quality Control:** RMS $\ge 0.01$, Clipping $\le 0.01$ enforced. Failures return `UNABLE_TO_ASSESS`. (PASS)
7. **Handwriting Quality Control:** Points $\ge 15$, monotonic timestamps enforced. Failures return `UNABLE_TO_ASSESS`. (PASS)
8. **Clinician Blinding Barrier:** `blinded_to_ml_prediction = TRUE` enforced server-side. (PASS)
9. **Clinical Assessment Locking:** `assessment_locked = TRUE` enforced upon submission. (PASS)
10. **Participant Withdrawal:** `withdraw_participant` revokes status and blocks future sessions. (PASS)
11. **Live Operational Dashboard:** `/dashboard` surfaces operational metrics only; blinded labels hidden. (PASS)
12. **Device Metadata Logging:** Manufacturer, model, OS, DPI, and mic config recorded for post-hoc analysis. (PASS)
13. **Data Quality Audit Script:** `research/analysis/prospective_collection_quality_audit.py` returns `PASSED`. (PASS)
14. **Daily Pilot QC Report:** Operator daily QC report template created. (PASS)
15. **Prospective Data Export:** `export_prospective_dataset()` exports separate CSVs with dataset versioning. (PASS)
16. **Locked Test Set Protection:** `LOCKED_TEST` split isolated from model training scripts. (PASS)
17. **No Interim Model Optimization:** Hyperparameter modifications prohibited during active collection. (PASS)
18. **Protocol Deviation Logging:** `protocol_deviations` table and API endpoint active. (PASS)
19. **Automated Unit Tests:** 127/127 unit tests passed cleanly (0 failures). (PASS)
20. **Synthetic & Real Data Separation:** Synthetic data strictly isolated from prospective database. (PASS)
21. **Truthful Reporting:** Real prospective participants count reported as `0`, real clinical performance reported as `NOT AVAILABLE`. (PASS)
