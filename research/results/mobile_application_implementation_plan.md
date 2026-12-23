# Mobile Application Implementation Plan

**Project:** Smartphone-Based Multimodal Parkinson's Disease Screening Application  
**Date:** August 28, 2026  
**Status:** Implementation Architecture & Execution Plan  
**Target Platform:** Mobile-First Web & Native Android Application Client + On-Device / Local FastAPI Inference Engine

---

## 1. Existing Application Architecture & Codebase Review

### 1.1 Existing Repository Inventory
- **Machine Learning Pipelines**: `ml_pipeline/features/kinematic_features.py` (9 dynamic features) and `ml_pipeline/features/spatial_features.py`.
- **Frozen Models**: `models/exp_v1_rf.joblib` (Voice Random Forest) and `models/exp_h1_rf.joblib` (Handwriting Random Forest).
- **Frozen Calibration Data**: `research/results/h1_calibration_nested_oof_predictions.csv` (`prob_platt_sigmoid_nested`).
- **Target Application Stack**: FastAPI (Python local/backend ML engine) + Modern HTML5 Canvas / JS (`AudioRecord` audio capture & `MotionEvent` touchscreen capture).

---

## 2. Required Components & User Flow Architecture

### 2.1 Complete 12-Step User Flow
1. **Welcome Screen**: Overview of the research screening tool.
2. **Consent & Disclaimer**: Mandatory research disclaimer stating that the app produces a **Research Screening Score**, NOT a clinical diagnosis.
3. **Participant / Session Setup**: Optional session identifier for local tracking.
4. **Task 1 — Voice Task Instructions**: Clear instructions for performing a 3-second sustained vowel /a/ phonation.
5. **Task 1 — Microphone Recording**: Recording interface with microphone permission check, start/stop, countdown timer, and waveform visualization.
6. **Task 1 — Voice Feature Processing**: Local feature extraction (22 acoustic features) and model inference.
7. **Task 2 — Dynamic Handwriting Instructions**: Instructions for drawing a standardized spiral on the touchscreen.
8. **Task 2 — Touchscreen Trajectory Capture**: Native HTML5 Canvas / `MotionEvent` capturing **strictly** $(x, y, t_{\text{ms}})$. Pressure, azimuth, and altitude hardware dependencies are 100% disabled.
9. **Task 2 — Handwriting Feature Processing**: Local/API extraction of the 9 frozen dynamic kinematic features (`mean_velocity`, `std_velocity`, `max_velocity`, `mean_acceleration`, `std_acceleration`, `normalized_jerk`, `hesitation_pause_ratio`, `peak_tremor_freq_hz`, `tremor_band_power`).
10. **Multimodal Screening Score Calculation**: Bayesian logit fusion of calibrated voice and handwriting probabilities.
11. **Results Dashboard**: Displaying **LOWER SCREENING SCORE**, **INTERMEDIATE SCREENING SCORE**, or **ELEVATED SCREENING SCORE**, individual probability breakdowns, and radar metrics.
12. **Non-Diagnostic Disclaimer & Privacy Reset**: Explanation of screening results, recommendation to consult a neurologist if concerned, and local cache reset.

---

## 3. Frozen ML Assets Integration

### 3.1 Handwriting Pipeline
- **Inputs**: Touchscreen trajectory $T = \{(x_i, y_i, t_i)\}_{i=1}^N$.
- **Features**: 9 kinematic features computed via `ml_pipeline/features/kinematic_features.py`.
- **Base Model**: `exp_h1_rf.joblib` (`RandomForestClassifier`, 300 estimators, max_depth 8).
- **Calibration**: Platt Sigmoid scaling mapping raw model probabilities into `prob_platt_sigmoid_nested`.

### 3.2 Voice Pipeline
- **Inputs**: 16 kHz PCM WAV audio recording of sustained vowel /a/.
- **Features**: 22 approved acoustic features (`MDVP:Fo`, `Jitter`, `Shimmer`, `HNR`, `RPDE`, `DFA`, `PPE`).
- **Base Model**: `exp_v1_rf.joblib`.
- **Calibration**: Platt Sigmoid scaling.

---

## 4. Privacy & Local Storage Architecture

1. **In-Memory Processing**: Raw PCM audio audio buffers and raw touchscreen $(x, y, t)$ coordinate arrays are held strictly in memory during feature extraction, then **immediately garbage-collected**.
2. **Zero Unnecessary Cloud Upload**: Feature extraction and model inference occur locally or via localhost REST API. No raw biometric audio or raw drawing strokes are transmitted or stored remotely.
3. **Opt-In Session Storage**: Only aggregated feature vectors and screening scores are retained locally in the user's browser `localStorage` or app sqlite cache if explicitly opted in.

---

## 5. Testing & Verification Strategy

- **Feature Parity Testing**: Unit tests verifying that API feature extraction on synthetic trajectory inputs matches reference Python definitions within a numerical tolerance of $10^{-5}$.
- **Calibration Bounds Testing**: Verification that Platt calibration outputs strictly remain within $(0.0, 1.0)$.
- **Non-Diagnostic UI Enforcement**: Automated string checks verifying zero occurrence of diagnostic terms ("Diagnosed", "Parkinson's positive/negative") in application templates.
