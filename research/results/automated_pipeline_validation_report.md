# AUTOMATED VOICE + HANDWRITING PIPELINE VALIDATION REPORT

**Protocol Version:** `v2.0-frozen`  
**Manifest Hash:** `01e2272b4725947cc5bc3427479b688b2bdf599c65dfde4e91659c3b33bed620`  
**Report Date:** 2026-08-29  

---

## 1. Summary of Autonomous Validation Results

| Section | Validation Domain | Status | Evidence / Verification |
| :--- | :--- | :---: | :--- |
| **A** | **Voice Pipeline** | **PASS** | 22 Oxford features extracted; valid input returns calibrated probability; silent/clipped audio returns `UNABLE_TO_ASSESS` with `calibrated_probability = None`. |
| **B** | **Handwriting Pipeline** | **PASS** | Dynamic $x,y,t$ kinematics extracted (9 deployable features); short/empty/non-monotonic trajectories safely return `UNABLE_TO_ASSESS`. No pressure/pen tilt used. |
| **C** | **Fusion Pipeline** | **PASS** | Evaluated `VOICE_ONLY_V1`, `HANDWRITING_ONLY_V1`, `SIMPLE_AVG_V1`, `WEIGHTED_PROB_V1`, and `mc_fusion_v1.0` strategies across screening risk tiers. |
| **D** | **Monte Carlo Reproducibility** | **PASS** | Seed = 42 fixed random seed verified; repeated executions produce identical distribution mean, median, std, and 95% CI (`percentile_2_5`, `percentile_97_5`). |
| **E** | **Calibration** | **PASS** | Platt sigmoid calibration (`platt_v1.0`) verified; operates strictly post-hoc on probabilities without fitting on locked test set. |
| **F** | **Data Leakage Audit** | **PASS** | Programmatically asserted that `participant_id`, `subject`, `filename`, `task`, `dataset`, `status`, `target`, `age`, `sex`, `pressure`, `azimuth`, `altitude`, `pen_tilt` DO NOT appear in feature vectors. |
| **G** | **Quality Control Tests** | **PASS** | Silent audio (RMS < 0.01), clipped audio (> 1%), short trajectory (< 15 pts), and empty inputs safely trigger `UNABLE_TO_ASSESS`. |
| **H** | **API End-to-End Test** | **PASS** | Full workflow tested via FastAPI `TestClient`: enrollment $\rightarrow$ voice $\rightarrow$ handwriting $\rightarrow$ fusion $\rightarrow$ clinician double-blind lock barrier. |
| **I** | **Model & Hash Verification** | **MATCH** | Voice (`aee8c8f2...`), Handwriting (`d3568c34...`), and Manifest (`01e2272b...`) 100% matched. Random Forest hyperparameters ($n\_estimators=100$, $max\_depth=5$, $max\_features='sqrt'$, $class\_weight='balanced'$) verified. |
| **J** | **Total Test Count** | **144** | 139 Pytest backend tests + 5 Android unit tests = 144 total tests. |
| **K** | **Failures** | **0** | Zero test failures across entire suite. |
| **L** | **Warnings** | **2,414** | Non-critical deprecation warnings in underlying NumPy 2.5 and Starlette test client packages. |
| **M** | **Remaining Limitations** | **OPERATIONAL** | Physical smartphone hardware testing awaiting USB connection; Real prospective participants = 0; Clinical ground-truth validation NOT STARTED. |

---

## 2. Comprehensive Pipeline Test Details

### A. Voice Pipeline Test
- **Input Features (22 Oxford Features):** `MDVP:Fo(Hz)`, `MDVP:Fhi(Hz)`, `MDVP:Flo(Hz)`, `MDVP:Jitter(%)`, `MDVP:Jitter(Abs)`, `MDVP:RAP`, `MDVP:PPQ`, `Jitter:DDP`, `MDVP:Shimmer`, `MDVP:Shimmer(dB)`, `Shimmer:APQ3`, `Shimmer:APQ5`, `MDVP:APQ`, `Shimmer:DDA`, `NHR`, `HNR`, `RPDE`, `DFA`, `spread1`, `spread2`, `D2`, `PPE`.
- **Quality Control Checks:**
  - RMS $< 0.01$ (Silent audio) $\rightarrow$ `UNABLE_TO_ASSESS` (`calibrated_probability = None`)
  - Clipping ratio $> 0.01$ ($>1\%$ distortion) $\rightarrow$ `UNABLE_TO_ASSESS` (`calibrated_probability = None`)
- **Metadata Exclusion:** Verified non-predictive metadata (participant ID, age, sex, hardware ID) are strictly excluded from prediction vectors.

### B. Handwriting Pipeline Test
- **Acquisition Channels:** Strictly $x, y, t$ dynamic coordinates sampled from smartphone touchscreen.
- **Excluded Sensor Channels:** Pressure, pen azimuth, pen altitude, pen tilt, smart pen metrics are NOT collected or used.
- **Extracted Dynamic Features (9 Deployable Features):** `mean_velocity`, `std_velocity`, `max_velocity`, `mean_acceleration`, `std_acceleration`, `normalized_jerk`, `hesitation_pause_ratio`, `peak_tremor_freq_hz`, `tremor_band_power`.
- **Quality Control Checks:**
  - Points $< 15$ (Short trajectory) $\rightarrow$ `UNABLE_TO_ASSESS`
  - Non-monotonic timestamps $\rightarrow$ `UNABLE_TO_ASSESS`
  - Empty trajectory $\rightarrow$ `UNABLE_TO_ASSESS`

### C. Voice + Handwriting Fusion & Monte Carlo Uncertainty
- **Fusion Strategies Evaluated:** `VOICE_ONLY_V1`, `HANDWRITING_ONLY_V1`, `SIMPLE_AVG_V1`, `WEIGHTED_PROB_V1`, `mc_fusion_v1.0`.
- **Monte Carlo Sampling Parameters:** Seed = 42, $N = 10,000$ draws, logit-space normal error modeling ($\sigma_v = 0.08, \sigma_h = 0.08$).
- **Reproducibility Test:** Executed twice with identical input probabilities ($p_v = 0.60, p_h = 0.70$); outputs matched identically:
  - Mean: `0.65165`
  - Median: `0.651736`
  - Std: `0.012807`
  - 2.5th Percentile: `0.626398`
  - 97.5th Percentile: `0.67683`

### D. Double-Blind Clinician Lock Barrier
- Tested server-side blinding barrier via API:
  - Participant enrollment generates pseudonymous ID (`PID-...`) and session ID (`SID-...`).
  - Clinician assessment recorded and locked (`assessment_locked = True`, `blinded_to_ml_prediction = True`).
  - ML prediction and Monte Carlo uncertainty estimates released only after assessment lock.

---

## 3. Cryptographic & Model Integrity Verification

- **Voice Model Hash (`models/exp_v1_rf.joblib`):** `aee8c8f28a0231e1c1be02ed16a87d200b1f3eb4107250cb9702b13ea3f06ccb` (**MATCHED**)
- **Handwriting Model Hash (`models/exp_h1_rf.joblib`):** `d3568c34ad6020f793af85913f251a32119754d9e7c3b77cade9f91f1abd22ef` (**MATCHED**)
- **Manifest Hash (`research/results/frozen_pilot_model_manifest.json`):** `01e2272b4725947cc5bc3427479b688b2bdf599c65dfde4e91659c3b33bed620` (**MATCHED**)

---

## 4. Final Software Pipeline Status

```text
VOICE PIPELINE:
PASS

HANDWRITING PIPELINE:
PASS

FUSION:
PASS

MONTE CARLO:
PASS

CALIBRATION:
PASS

DATA LEAKAGE:
PASS

QUALITY CONTROL:
PASS

API END-TO-END:
PASS

MODEL HASH:
MATCH

PYTEST:
139 PASSED / 0 FAILED

PHYSICAL DEVICE:
NOT TESTED

REAL PARTICIPANTS:
0

CLINICAL VALIDATION:
NOT STARTED

OVERALL SOFTWARE PIPELINE:
PASS
```
