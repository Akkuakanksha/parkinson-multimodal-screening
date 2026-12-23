# Real Pilot Implementation Report

**Document Version:** 1.0.0 (`v2.0-pilot-ready`)  
**Date:** August 28, 2026  
**Protocol Phase:** Prospective Real-Participant Supervised Pilot Data Collection  

---

## 1. System Implementation Summary

The real-participant supervised pilot system has been fully implemented for **DATA COLLECTION ONLY**. The ML models, acoustic/kinematic feature sets, Platt sigmoid calibration parameters, and Monte Carlo uncertainty parameters (`seed=42`, `sigma_voice=0.08`, `sigma_handwriting=0.08`) remain 100% frozen.

---

## 2. Frozen Scientific & ML Configuration

| Pipeline Subsystem | Frozen Specification | Enforcement Mechanism |
|---|---|---|
| **Voice Feature Extractor** | Oxford 22 smartphone-reproducible acoustic features (`oxford_22_v2.0`) | `mobile_app/main.py` acoustic processing pipeline |
| **Voice ML Model** | Random Forest (`exp_v1_rf_v2.0`) | Frozen joblib pipeline (`models/exp_v1_rf.joblib`) |
| **Handwriting Extractor** | Touchscreen $x,y,t$ kinematic features (`v1.0-frozen`) | Kinematic feature extractor (`kinematic_features.py`) |
| **Handwriting Exclusions** | Pressure, pen azimuth, pen altitude, smart-pen metrics strictly excluded | API model filtering in `mobile_app/main.py` |
| **Handwriting ML Model** | Random Forest (`exp_h1_rf_v2.0`) | Frozen joblib pipeline (`models/exp_h1_rf.joblib`) |
| **Probability Calibration** | Platt Sigmoid Calibration (`platt_v1.0`) | Sigmoid scaling applied to raw model probabilities |
| **Multimodal Fusion** | `mc_fusion_v1.0` Monte Carlo Uncertainty-Aware Fusion | Logit uncertainty sampling ($N=10,000$, $seed=42$) |
| **Participant Grouping** | Clustered session grouping by `study_participant_id` | Database session architecture & bootstrap analysis |

---

## 3. Workflow & Blinding Safeguards

$$\text{Participant Enrollment} \rightarrow \text{Consent} \rightarrow \text{Voice Acquisition} \rightarrow \text{Handwriting Acquisition} \rightarrow \text{Quality Control} \rightarrow \text{Clinician Assessment Locked} \rightarrow \text{ML Prediction} \rightarrow \text{Participant Lock}$$

- **Server-Side Blinding:** Clinicians are server-side blocked from viewing ML predictions until `assessment_locked = TRUE`.
- **Quality Control Safety:** Input quality failures (RMS < 0.01, clipping > 1%, touch points < 15, non-monotonic timestamps) return `UNABLE TO ASSESS` (`UNABLE_TO_ASSESS`) with `calibrated_probability: None`.
- **Non-Diagnostic Language:** Result categories strictly use `LOWER SCREENING INDICATION`, `INTERMEDIATE SCREENING INDICATION`, or `ELEVATED SCREENING INDICATION` with non-diagnostic disclaimers. Diagnostic claims ("Parkinson's detected", etc.) are strictly prohibited.
- **Pilot Data Isolation:** Incoming pilot data is saved strictly under `study_mode = 'SUPERVISED_PILOT'` and is prohibited from entering model training or parameter tuning.
