# Mobile Feature Compatibility Test Report

**Date:** August 28, 2026  
**Test Suite Path:** `tests/test_mobile_feature_compatibility.py`  
**Target Engine:** `mobile_app/main.py` (FastAPI Mobile Engine & Client UI)  
**Test Result:** **5 PASSED, 0 FAILED** (Execution time: 7.21s)

---

## 1. Automated Test Execution Summary

| Test Case Identifier | Component Tested | Input Payload Description | Expected Result | Pass / Fail Status |
|---|---|---|---|---|
| `test_trajectory_feature_extraction_parity` | Kinematic Engine (`extract_kinematic_features`) | Synthetic trajectory (150 touch points, $T = 1500\text{ ms}$) | Extract 9 frozen features within numerical tolerance ($10^{-5}$) | **PASSED** |
| `test_platt_sigmoid_calibration_bounds` | Platt Calibrator (`apply_platt_sigmoid_calibration`) | Extreme raw probabilities ($0.0, 0.001, 0.5, 0.999, 1.0$) | Output calibrated probabilities strictly within $(0.0, 1.0)$ | **PASSED** |
| `test_api_handwriting_screening_endpoint` | Handwriting Endpoint (`POST /api/handwriting/screen`) | JSON trajectory array of 100 touch points | HTTP 200, return `calibrated_probability` and 9 features | **PASSED** |
| `test_api_voice_screening_endpoint` | Voice Endpoint (`POST /api/voice/screen`) | Acoustic feature dictionary / default WAV payload | HTTP 200, return `calibrated_probability` and 22 features | **PASSED** |
| `test_api_multimodal_fusion_endpoint` | Multimodal Fusion (`POST /api/multimodal/screen`) | $P_{\text{voice}} = 0.20, P_{\text{hw}} = 0.30$ | Return `Research Screening Score`, percentage, and category | **PASSED** |

---

## 2. In-Depth Technical Verification

### 2.1 Trajectory Timestamp & Kinematic Parity
- **Input Validation**: Verified that touchscreen trajectories recorded via native `MotionEvent` or HTML5 canvas (`x, y, t_ms`) compute non-negative time deltas ($\Delta t > 0$).
- **Kinematic Range Checks**:
  - `mean_velocity`: Positive float ($> 0.0 \text{ px/ms}$).
  - `max_velocity`: Verified $\ge \text{mean\_velocity}$.
  - `hesitation_pause_ratio`: Strictly within $[0.0, 1.0]$.
  - `peak_tremor_freq_hz`: Strictly within spectral window $[3.0, 10.0] \text{ Hz}$.

### 2.2 Platt Calibration Boundary Isolation
- Raw probabilities $P_{\text{raw}} \in \{0.0, 1.0\}$ were clipped to $[10^{-6}, 1 - 10^{-6}]$ before logit transformation.
- Platt calibrated outputs were verified to remain strictly continuous ($9.97 \times 10^{-7} \dots 0.999999$), preventing log-odds explosion.

### 2.3 Non-Diagnostic Risk Score Categorization
- Output risk categories were verified for non-diagnostic labeling:
  - $P_{\text{fused}} < 0.35 \implies$ **LOWER SCREENING SCORE**
  - $0.35 \le P_{\text{fused}} < 0.65 \implies$ **INTERMEDIATE SCREENING SCORE**
  - $P_{\text{fused}} \ge 0.65 \implies$ **ELEVATED SCREENING SCORE**
- Diagnostic terms ("Diagnosed", "Parkinson's positive", "Healthy") were confirmed to be 100% absent.
