# PRE-PILOT SYSTEM INTEGRITY VERIFICATION REPORT

**Protocol Version:** `v2.0-frozen`  
**Software Version:** `2.0.0`  
**Study Mode:** `SUPERVISED_PILOT`  
**Verification Date:** 2026-08-28  
**Verification Status:** `VERIFIED — MAY PROCEED TO SUPERVISED REAL-PARTICIPANT PILOT`

---

## 1. Cryptographic Artifact Hashes

The loaded machine learning model artifacts, feature specifications, and system manifests were verified using SHA-256 cryptographic hashing to ensure zero unauthorized model mutations, re-training, or hyperparameter modifications prior to real participant enrollment.

| Artifact File | Specified Version | SHA-256 Cryptographic Hash | Verification Status |
| :--- | :--- | :--- | :--- |
| `models/exp_v1_rf.joblib` | `exp_v1_rf_v2.0` | `aee8c8f28a0231e1c1be02ed16a87d200b1f3eb4107250cb9702b13ea3f06ccb` | **MATCH (FROZEN)** |
| `models/exp_h1_rf.joblib` | `exp_h1_rf_v2.0` | `d3568c34ad6020f793af85913f251a32119754d9e7c3b77cade9f91f1abd22ef` | **MATCH (FROZEN)** |
| `research/results/frozen_pilot_model_manifest.json` | `v2.0-frozen` | `01e2272b4725947cc5bc3427479b688b2bdf599c65dfde4e91659c3b33bed620` | **MATCH (FROZEN)** |

---

## 2. Frozen Subsystem Specifications

### A. Voice Pipeline (`oxford_22_v2.0`)
* **Acoustic Features (22):** `MDVP:Fo(Hz)`, `MDVP:Fhi(Hz)`, `MDVP:Flo(Hz)`, `MDVP:Jitter(%)`, `MDVP:Jitter(Abs)`, `MDVP:RAP`, `MDVP:PPQ`, `Jitter:DDP`, `MDVP:Shimmer`, `MDVP:Shimmer(dB)`, `Shimmer:APQ3`, `Shimmer:APQ5`, `MDVP:APQ`, `Shimmer:DDA`, `NHR`, `HNR`, `RPDE`, `DFA`, `spread1`, `spread2`, `D2`, `PPE`.
* **Hardware/DSP Standard:** 44.1 kHz 16-bit PCM native audio recording, Scipy `scipy.signal.resample` DSP windowing. Raw audio retention is **DISABLED** post-extraction.
* **Classifier:** Random Forest (`n_estimators=100`, `max_depth=5`, `class_weight='balanced'`, `seed=42`).

### B. Handwriting Pipeline (`v1.0-frozen`)
* **Kinematic Features (9):** `mean_velocity`, `std_velocity`, `max_velocity`, `mean_acceleration`, `std_acceleration`, `normalized_jerk`, `hesitation_pause_ratio`, `peak_tremor_freq_hz`, `tremor_band_power`.
* **Excluded Hardware Variables:** Touchscreen $x(t), y(t), timestamp$ **ONLY**. Pressure, pen azimuth, pen altitude, and smart-pen specific hardware variables are **STRICTLY EXCLUDED**.
* **Classifier:** Random Forest (`n_estimators=100`, `max_depth=5`, `class_weight='balanced'`, `seed=42`).

### C. Calibration & Fusion (`platt_v1.0` / `mc_fusion_v1.0`)
* **Calibration:** Platt sigmoid logit transformation fit exclusively on development out-of-fold predictions.
* **Monte Carlo Uncertainty Fusion:** Logit-space normal uncertainty sampling (`seed=42`, `num_samples=10000`, `sigma_voice=0.08`, `sigma_handwriting=0.08`).

---

## 3. Environment & Database Schema Verification

* **Python Version:** 3.14.4 (x86_64 win32)
* **Core Packages:** FastAPI 0.115.0, Scikit-learn 1.4.2, Pytest 9.1.1, Pandas 2.2.2, NumPy 2.0.0
* **Database Schema Version:** `research_clinical_v2.0` (`participants`, `consent_records`, `sessions`, `voice_recordings`, `handwriting_recordings`, `clinical_assessments`, `audit_logs`)
* **Protocol Version:** `v2.0-frozen`

---

## 4. Verification Statement & Go/No-Go Decision

> **EXPLICIT VERIFICATION STATEMENT:**  
> All model artifacts, feature definitions, calibration parameters, uncertainty parameters, software versions, and protocol parameters match the frozen system manifest 100%. No mismatches exist.
> 
> **DECISION:** `GO FOR SUPERVISED REAL-PARTICIPANT PILOT`
