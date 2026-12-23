# 01 Dataset Final Specification Report

**Document Version:** 1.0.0  
**Date:** August 28, 2026  
**Protocol:** Final Pre-Pilot Scientific Validation  

---

## 1. Executive Summary

This report establishes the final dataset specifications for the pre-pilot research pipeline and the upcoming real supervised pilot study. To maintain scientific integrity, raw clinical datasets are segregated by acquisition domain, modality, and participant identity.

---

## 2. Benchmark Research Datasets

| Dataset ID | Modality | Participant Count | Sample Count | Primary Target | Split Grouping Strategy | Access Isolation Status |
|---|---|---|---|---|---|---|
| **Oxford Parkinson's Voice** | Acoustic Voice | 31 | 195 | PD vs Control | `StratifiedGroupKFold` (by subject ID) | Development Baseline |
| **Replicated Acoustic Features** | Acoustic Voice | 80 | 240 | PD vs Control | `StratifiedGroupKFold` | External Validation |
| **PaHaW Dynamic Handwriting** | Kinematic Handwriting | 75 | 600 | PD vs Control | `StratifiedGroupKFold` (75 subjects $\times$ 8 tasks) | Development Baseline |
| **NewHandPD Spatial** | Static Handwriting | 66 | 924 | PD vs Control | `StratifiedGroupKFold` | External Spatial Validation |

---

## 3. Real Pilot Data Schema & Isolation Rules

- **Supervised Pilot Mode:** `study_mode = 'SUPERVISED_PILOT'`
- **Participant ID Isolation:** Pseudonymous `PILOT-XXXXXX-hash` string format.
- **Blinded Ground Truth:** `blinded_to_ml_prediction = TRUE` and `assessment_locked = TRUE` enforced prior to prediction release.
- **Locked Test Isolation:** `LOCKED_TEST` split is protected by database constraints; zero model retraining or hyperparameter tuning occurs on locked test participants.
