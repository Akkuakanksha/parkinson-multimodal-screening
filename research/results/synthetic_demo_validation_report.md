# SYNTHETIC HANDWRITING DEMO MODE VALIDATION REPORT

**Protocol Version:** `v2.0-frozen`  
**Manifest Hash:** `01e2272b4725947cc5bc3427479b688b2bdf599c65dfde4e91659c3b33bed620`  
**Report Date:** 2026-08-29  

> **SYNTHETIC DEMONSTRATION ONLY — NOT CLINICAL DATA**  
> *This module is designed exclusively for final-year project software demonstration and algorithm presentation.*

---

## 1. Summary of Created & Modified Files

### Files Created
- [`research/demo/synthetic_handwriting.py`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/demo/synthetic_handwriting.py): Mathematical trajectory generator ($x, y, t$ only, `seed=42`) for `Healthy Simulation` and `PD-like Simulation`.
- [`tests/test_synthetic_handwriting_demo.py`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/tests/test_synthetic_handwriting_demo.py): Automated test suite covering all 16 trajectory generation, QC, extraction, model prediction, and isolation constraints.

### Files Modified
- [`mobile_app/main.py`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/mobile_app/main.py): Added demo-isolated API endpoints (`/api/demo/synthetic_handwriting/healthy`, `/api/demo/synthetic_handwriting/pd_like`).
- [`web_test/index.html`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/web_test/index.html): Added point-by-point canvas animation, speed controls (`0.5x`, `1x`, `2x`), 9-feature extraction table, non-diagnostic risk badges, and side-by-side dual canvas mode.

---

## 2. Validation & Verification Results

```text
Backend tests: 158 PASSED / 0 FAILED
Demo tests: 10 PASSED / 0 FAILED (tests/test_synthetic_handwriting_demo.py)
Android tests: 5 PASSED / 0 FAILED (testDebugUnitTest)

HEALTHY SIMULATION: PASS (Smooth Archimedean spiral, 0.67% pause ratio, 0.04 tremor power)
PD-LIKE SIMULATION: PASS (5.2 Hz tremor oscillation, 12.75% pause ratio, 0.36 tremor power)
x,y,t ONLY: PASS (Strictly x, y, timestamp; 0 pressure/azimuth/altitude)
FEATURE EXTRACTION: PASS (Reuses existing extract_kinematic_features)
MODEL PIPELINE: PASS (Reuses existing pipe_handwriting and Platt calibration)
DEMO ISOLATION: PASS (0 Database Mutations, synthetic_demo = true, data_status = SYNTHETIC_TEST_DATA)
BROWSER DEMO: PASS (http://127.0.0.1:8000/web_test/index.html)
```

---

## 3. Detailed Trajectory Kinematic Feature Comparison

| Feature Name | Healthy Simulation | PD-like Simulation | Units / Description |
| :--- | :---: | :---: | :--- |
| `mean_velocity` | 0.249654 | 0.249939 | Average stroke velocity (px/ms) |
| `std_velocity` | 0.117701 | 0.252912 | Velocity variation (px/ms) |
| `max_velocity` | 0.459330 | 2.464456 | Peak stroke velocity (px/ms) |
| `mean_acceleration` | 0.000104 | 0.000119 | Average acceleration (px/ms²) |
| `std_acceleration` | 0.000461 | 0.012628 | Acceleration variation |
| `normalized_jerk` | 1387.78 | 36787.03 | Dimensionless jerk index (26x higher in PD-like) |
| `hesitation_pause_ratio` | 0.006713 (0.67%) | 0.127517 (12.75%) | Fraction of time $v < 0.05$ px/ms |
| `peak_tremor_freq_hz` | 3.00 | 6.50 | FFT peak frequency in 3-10Hz band |
| `tremor_band_power` | 0.040508 | 0.364205 | Relative power in tremor band (9x higher in PD-like) |

---

## 4. Frozen Model Integrity

- **Voice Model Hash (`models/exp_v1_rf.joblib`):** `aee8c8f28a0231e1c1be02ed16a87d200b1f3eb4107250cb9702b13ea3f06ccb` (**UNCHANGED**)
- **Handwriting Model Hash (`models/exp_h1_rf.joblib`):** `d3568c34ad6020f793af85913f251a32119754d9e7c3b77cade9f91f1abd22ef` (**UNCHANGED**)
- **Manifest Hash (`research/results/frozen_pilot_model_manifest.json`):** `01e2272b4725947cc5bc3427479b688b2bdf599c65dfde4e91659c3b33bed620` (**UNCHANGED**)

---

## 5. Launch & Execution Commands

### A. Run Application Server & Launch Browser Demo
```powershell
# Launch FastAPI application backend
.\venv\Scripts\python.exe -m uvicorn mobile_app.main:app --host 127.0.0.1 --port 8000
```
Open Chrome browser at: `http://127.0.0.1:8000/web_test/index.html`

### B. Run Automated Backend & Demo Tests
```powershell
.\venv\Scripts\python.exe -m pytest -v --tb=short
```

### C. Run Android Unit Tests
```powershell
$env:ANDROID_HOME="C:\Users\chinm\AppData\Local\Android\Sdk"
Set-Location android_app
& "C:\Users\chinm\.gradle\wrapper\dists\gradle-8.4-bin\custom\gradle-8.4\bin\gradle.bat" testDebugUnitTest
```
