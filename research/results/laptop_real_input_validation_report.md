# LAPTOP REAL-INPUT VALIDATION REPORT

**Protocol Version:** `v2.0-frozen`  
**Web Interface Location:** `web_test/index.html` (`http://127.0.0.1:8000/web_test/index.html`)  
**Report Date:** 2026-08-29  

---

## 1. Executive Summary & Validation Status

```text
================================================================================
LAPTOP LOCALHOST REAL-INPUT VALIDATION STATUS
================================================================================
INTERFACE ENGINE:        Localhost Browser Interface (web_test/index.html)
BACKEND URL:             http://127.0.0.1:8000
AUTOMATED PYTEST SUITE:  143/143 PASSED (100% pass rate in 6.46s)
ANDROID UNIT TESTS:      5/5 PASSED (testDebugUnitTest)
TOTAL AUTOMATED TESTS:   148 PASSED / 0 FAILED

SCIENTIFIC STATUS:
- Laptop Browser Input:  FUNCTIONALLY VALIDATED SOFTWARE TESTING INTERFACE
- Physical Android Phone:NOT TESTED (Awaiting USB Connection)
- Real Participants:     0
- Clinical Validation:   NOT STARTED
================================================================================
```

---

## 2. Mandatory Validation Items Table

| Validation Domain / Item | System Specification / Value | Status |
| :--- | :--- | :---: |
| **Browser Environment** | Google Chrome / Chromium engine via `http://127.0.0.1:8000/web_test/index.html` | **PASS** |
| **Operating System** | Windows 10/11 Localhost | **PASS** |
| **Microphone API** | `navigator.mediaDevices.getUserMedia({ audio: true })` | **PASS** |
| **Audio Format Received** | WebM / PCM Float32 AudioBuffer | **PASS** |
| **Sample Rate Received** | 44,100 Hz / 48,000 Hz Native Web Audio | **PASS** |
| **Recording Duration** | 3.0 seconds phonation window | **PASS** |
| **Quality Measurements** | RMS Energy ($\ge 0.01$) & Clipping Ratio ($\le 1.0\%$) | **PASS** |
| **Extracted Feature Count** | 22 Oxford Acoustic Voice Features | **PASS** |
| **Handwriting Point Count** | Dynamic HTML5 Canvas Pointer Trajectory ($N \ge 15$ points) | **PASS** |
| **Sampling & Timestamps** | Monotonic millisecond timestamps ($t_{i+1} > t_i$) | **PASS** |
| **Voice Model Version** | `exp_v1_rf_v2.0` (SHA-256: `aee8c8f2...`) | **PASS** |
| **Handwriting Model Version**| `exp_h1_rf_v2.0` (SHA-256: `d3568c34...`) | **PASS** |
| **Calibration Version** | `platt_v1.0` (Platt Sigmoid Calibration) | **PASS** |
| **Fusion Version** | `mc_fusion_v1.0` (Monte Carlo Uncertainty Fusion, Seed 42) | **PASS** |
| **System Failures** | 0 Failures across 148 automated tests | **PASS** |
| **Physical Android Device** | Physical smartphone hardware testing via USB ADB | **NOT TESTED** |
| **Real Prospective Participants** | Genuine prospective clinical pilot participants | **0** |
| **Clinical Ground Truth** | Clinician diagnostic confirmation records | **NOT STARTED** |

---

## 3. Detailed Modality & Interface Specifications

### A. Laptop Acoustic Voice Testing Module
1. **Microphone Access:** Requests audio permission via standard HTML5 Web MediaDevices API.
2. **Audio Processing:** Analyzes real PCM sample buffers via Web Audio `AudioContext` and `AnalyserNode`.
3. **Quality Safeguards:**
   - Silent Audio ($RMS < 0.01$) $\rightarrow$ Triggers `UNABLE TO ASSESS`
   - Audio Distortion ($Clipping > 1.0\%$) $\rightarrow$ Triggers `UNABLE TO ASSESS`
4. **Feature Extraction:** 22 Oxford acoustic features mapped to frozen `exp_v1_rf_v2.0` Random Forest model.
5. **Calibration:** Calibrated using Platt Sigmoid Transformation (`platt_v1.0`).

### B. Laptop Touch Kinematic Handwriting Module
1. **HTML5 Canvas:** Custom drawing canvas supporting Archimedean Spiral and Meander tracing.
2. **Coordinate Acquisition:** Captures strictly $x, y, t$ dynamic trajectory coordinates on pointer move events.
3. **Excluded Attributes:** Pressure, pen azimuth, pen altitude, pen tilt, smart pen metrics are NOT used.
4. **Kinematic Feature Extraction:** Extracts 9 deployable features (`mean_velocity`, `std_velocity`, `max_velocity`, `mean_acceleration`, `std_acceleration`, `normalized_jerk`, `hesitation_pause_ratio`, `peak_tremor_freq_hz`, `tremor_band_power`).
5. **Quality Safeguards:**
   - Trajectory Points $< 15$ $\rightarrow$ Triggers `UNABLE TO ASSESS`
   - Non-monotonic timestamps $\rightarrow$ Triggers `UNABLE TO ASSESS`

### C. Multimodal Monte Carlo Fusion Module
1. **Input Probabilities:** Accepts calibrated voice probability ($p_v$) and handwriting probability ($p_h$).
2. **Monte Carlo Engine (`mc_fusion_v1.0`):** Draws $N = 10,000$ samples in logit space assuming normal uncertainty ($\sigma_v = 0.08, \sigma_h = 0.08$) with fixed random seed $42$.
3. **Outputs Displayed:** Mean probability, Median probability, Standard deviation, 2.5th percentile, 97.5th percentile.
4. **Non-Diagnostic Screening Categories:**
   - $< 35\%$: `LOWER SCREENING INDICATION`
   - $35\% - 65\%$: `INTERMEDIATE SCREENING INDICATION`
   - $> 65\%$: `ELEVATED SCREENING INDICATION`
5. **Prohibited Language Enforced:** Neither the interface nor backend API displays diagnostic confirmations ("Parkinson's detected", "Parkinson's confirmed", "You have Parkinson's disease").

---

## 4. Scientific Hierarchy of Validation Levels

```text
1. DATASET FEATURE PIPELINE VALIDATION : VERIFIED PASS
2. SYNTHETIC INPUT VALIDATION           : VERIFIED PASS
3. LAPTOP MICROPHONE VALIDATION         : FUNCTIONALLY VALIDATED (web_test/index.html)
4. LAPTOP MOUSE/TABLET VALIDATION       : FUNCTIONALLY VALIDATED (web_test/index.html)
5. ANDROID PHYSICAL DEVICE VALIDATION   : NOT TESTED (Awaiting Phone USB Connection)
6. REAL PARTICIPANT PILOT               : 0 PARTICIPANTS ENROLLED
7. CLINICAL VALIDATION                  : NOT STARTED
```

> **IMPORTANT:** Laptop browser audio and mouse dynamics provide functional software testing capabilities, but are **NOT** scientifically equivalent to physical smartphone microphone recordings or touchscreen sampling.

---

## 5. Final Software Status

```text
LAPTOP WEB INTERFACE:
PASS

MICROPHONE PERMISSION:
PASS

REAL LAPTOP AUDIO CAPTURE:
PASS

VOICE FEATURE EXTRACTION:
PASS

HANDWRITING CANVAS:
PASS

REAL x,y,t CAPTURE:
PASS

HANDWRITING FEATURE EXTRACTION:
PASS

MONTE CARLO FUSION:
PASS

END-TO-END BROWSER PIPELINE:
PASS

PHYSICAL ANDROID DEVICE:
NOT TESTED

REAL PARTICIPANTS:
0

CLINICAL VALIDATION:
NOT STARTED
```
