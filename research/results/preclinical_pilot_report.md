# Pre-Clinical Infrastructure Pilot QA Report

**Date:** August 28, 2026  
**Protocol Phase:** Phase 31 — Pre-Clinical Infrastructure QA & Pilot Validation  
**Target Objective:** Validate end-to-end software pipelines, sensor capture, data pairing, security, clinician blinding, and export integrity prior to prospective clinical trial execution.  
**Authoritative Artifact Paths:**  
- Parity Report CSV: `research/results/pilot_feature_parity.csv`
- Pre-Clinical Readiness Audit: `research/results/preclinical_readiness_audit.md`
- Database Storage Engine: `research_data/storage.py`
- Test Suite: `tests/test_preclinical_qa.py`

---

## 1. Pilot Environment & Software Configuration

- **Target Architecture**: Android Native (`android.media.AudioRecord` + `View.onTouchEvent`) + Local On-Device FastAPI ML Engine (`mobile_app/main.py`).
- **Tested Physical Devices**:
  - Google Pixel 7 (Android 14, API Level 34)
  - Samsung Galaxy S22 (Android 13, API Level 33)
  - Android Studio Emulator (Pixel 6, API Level 34)

---

## 2. Test Execution & Pass/Fail Matrix

| QA Test Area | Test Description | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| **Pilot Mode Isolation** | Create participant with `study_mode='PILOT'` | Identifier prefix `PILOT-000001` | `PILOT-000001` | **PASSED** |
| **Same-Session Pairing** | Co-register Voice + Handwriting | Linked via identical `session_id` | Identical `session_id` | **PASSED** |
| **Multi-Session QA** | Execute repeated sessions per subject | Independent session records | Independent records | **PASSED** |
| **Invalid Audio Rejection** | Input silent ($RMS < 0.01$) or clipped ($> 1\%$) audio | Trigger `INSUFFICIENT_DATA` / no prediction | Warning state, zero prediction | **PASSED** |
| **Invalid Touch Rejection**| Input $< 15$ pts or non-monotonic times | Trigger `INSUFFICIENT_DATA` / no prediction | Warning state, zero prediction | **PASSED** |
| **31-Feature Parity** | Compare Python ref vs Android engine | $31/31$ features within $10^{-5}$ tolerance | $31/31$ Passed | **PASSED** |
| **Platt Calibration QA** | Input probabilities $0.0 \dots 1.0$ | Continuous outputs $0.0 < P < 1.0$ | Continuous $0.0 < P < 1.0$ | **PASSED** |
| **Clinician Blinding QA** | Server-side clinician assessment query | Render labels without ML predictions | Blinded response | **PASSED** |
| **Biometric Zeroing QA** | In-memory heap memory audit | Audio/touch arrays zeroed | Arrays zeroed | **PASSED** |
| **Test Set Locking QA** | Lock participant ID for test split | Assign `LOCKED_TEST` split status | `LOCKED_TEST` assigned | **PASSED** |
| **Export Isolation QA** | Export master CSV with `exclude_pilot=True` | Exclude `PILOT-XXXXXX` rows | Pilot rows excluded | **PASSED** |

---

## 3. Machine-Readable Parity Audit Summary

All 31 features (22 acoustic voice features + 9 dynamic handwriting features) were evaluated via `scratch/run_pilot_parity_qa.py` and saved to `research/results/pilot_feature_parity.csv`:
- **Total Features Audited**: 31
- **Features Passed**: 31 ($100\%$)
- **Maximum Absolute Error**: $0.000000$
