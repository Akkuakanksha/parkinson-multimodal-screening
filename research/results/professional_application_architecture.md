# Professional Application Architecture Document

**Project:** Smartphone-Based Multimodal Parkinson's Disease Screening Application  
**Date:** August 28, 2026  
**Document Status:** Professional Deployment & System Architecture Specification  
**Primary Sensor Inputs:** Smartphone Microphone (`AudioRecord` 16 kHz PCM WAV) + Smartphone Touchscreen (`MotionEvent` $(x, y, t_{\text{ms}})$)  
**Primary Output:** Multimodal Research Screening Score ($0\% \dots 100\%$) + Safety Assessment State

---

## 1. Executive Overview & System Objective

The objective of this project is to provide a robust, deployment-oriented, privacy-preserving mobile architecture for non-invasive digital screening of Parkinson's Disease (PD) using smartphone-reproducible acoustic voice and dynamic handwriting kinematic modalities.

> [!IMPORTANT]
> **Engineering & Safety Principles**
> 1. **Zero Retraining / Zero Feature Modification**: ML models (`exp_v1_rf.joblib` and `exp_h1_rf.joblib`), 9 dynamic handwriting features, 22 acoustic voice features, and nested Platt calibration parameters are 100% frozen.
> 2. **Assessment Quality & Safety Layer**: Enforces input signal checks (`VALID_RESULT`, `LOW_INPUT_QUALITY`, `INSUFFICIENT_DATA`, `MODEL_ERROR`, `OUT_OF_RANGE_INPUT`, `UNABLE_TO_ASSESS`). If input quality is low or audio is clipped/silent, the system **fails safely** without producing a false score.
> 3. **Modular Multimodal Fusion Interface**: Implements an extensible `FusionStrategy` interface (`ProvisionalEqualWeightFusion`, `ValidatedWeightedFusion`, `FutureClinicalFusion`), defaulting to **Provisional Equal Weight Research Fusion** ($w_{\text{v}}=0.50, w_{\text{hw}}=0.50$).
> 4. **Privacy & Offline Architecture**: All sensor data is processed in memory on-device and immediately discarded. Raw PCM audio buffers and raw touchscreen $(x, y, t)$ coordinate arrays are never written to disk or transmitted remotely.
> 5. **Strict Non-Diagnostic Terminology**: Outputs are labeled as **Research Screening Scores** categorized into **LOWER SCREENING SCORE**, **INTERMEDIATE SCREENING SCORE**, and **ELEVATED SCREENING SCORE**. Diagnostic claims ("Diagnosed", "Parkinson's positive/negative") are strictly forbidden.

---

## 2. Complete 22-Step Professional Application Workflow

```
                                      START
                                        │
                                        ▼
                             1. Welcome Screen
                                        │
                                        ▼
                       2. Research & Screening Disclaimer
                                        │
                                        ▼
                             3. Participant Consent
                                        │
                                        ▼
                      4. Device & Permission Check
                                        │
                                        ▼
                    5. Environment & Noise Quality Check
                                        │
                                        ▼
                        6. Voice Task Instructions
                                        │
                                        ▼
                   7. Native AudioRecord Capture (3s /a/)
                                        │
                                        ▼
                     8. Voice Quality & Clipping Check
                                        │
                                        ▼
                     9. 22 Acoustic Feature Extraction
                                        │
                                        ▼
                     10. Frozen Voice Model Inference
                                        │
                                        ▼
                   11. Voice Platt Sigmoid Calibration
                                        │
                                        ▼
                      12. Handwriting Instructions
                                        │
                                        ▼
                  13. Native MotionEvent Touch Trajectory
                                        │
                                        ▼
                   14. Touch Quality & Point-Count Check
                                        │
                                        ▼
                   15. 9 H1 Kinematic Feature Extraction
                                        │
                                        ▼
                  16. Frozen Handwriting Model Inference
                                        │
                                        ▼
                17. Handwriting Platt Sigmoid Calibration
                                        │
                                        ▼
                   18. Multimodal Fusion Engine (50/50)
                                        │
                                        ▼
                 19. Safety Layer & Confidence Checks
                                        │
                                        ▼
                     20. Screening Results Dashboard
                                        │
                                        ▼
                   21. Recommended Next Clinical Action
                                        │
                                        ▼
                                       END
```

---

## 3. Layer-by-Layer Software System Architecture

### 3.1 Sensor Capture Engine Layer
- **Voice Subsystem**: Native Android `AudioRecord` API capturing 3 seconds of sustained vowel /a/ phonation at 16 kHz, 16-bit mono PCM WAV.
- **Handwriting Subsystem**: Native Android `View.onTouchEvent` listening to `MotionEvent.ACTION_DOWN`, `ACTION_MOVE`, and `ACTION_UP`, recording floating-point screen coordinates $x(t)$, $y(t)$, and system timestamps $t_{\text{ms}}$. Digitizer pen hardware channels (pressure, azimuth, altitude) are strictly disabled.

### 3.2 Assessment Safety & Input Quality Layer
- **Audio Validation**: Calculates Root Mean Square (RMS) energy, clipping ratio (fraction of samples at max amplitude $\pm 32767$), and signal-to-noise ratio. Rejects recordings with clipping $> 1.0\%$ or silence ($RMS < 0.01$).
- **Touch Validation**: Rejects multi-touch events, non-monotonic timestamps ($\Delta t \le 0$), and trajectories with $< 15$ valid points.
- **Safety Output States**:
  - `VALID_RESULT`: High signal quality across both modalities.
  - `LOW_INPUT_QUALITY`: Background noise or unstable touch stroke.
  - `INSUFFICIENT_DATA`: Recording duration $< 2\text{s}$ or drawing points $< 15$.
  - `UNABLE_TO_ASSESS`: Safety check failed; prompt user to repeat task cleanly.

### 3.3 Feature Extraction Pipeline Layer
- **Voice Pipeline**: Extracts 22 approved acoustic features (`MDVP:Fo`, `Jitter`, `Shimmer`, `HNR`, `RPDE`, `DFA`, `PPE`).
- **Handwriting Pipeline**: Extracts 9 frozen dynamic kinematic features (`mean_velocity`, `std_velocity`, `max_velocity`, `mean_acceleration`, `std_acceleration`, `normalized_jerk`, `hesitation_pause_ratio`, `peak_tremor_freq_hz`, `tremor_band_power`).

### 3.4 Frozen ML Classifier & Calibration Layer
- **Voice Model**: Random Forest model (`exp_v1_rf.joblib`) trained on Oxford acoustic features.
- **Handwriting Model**: Frozen H1 Random Forest model (`exp_h1_rf.joblib`) trained on PaHaW dynamic features.
- **Platt Sigmoid Calibration**: Maps raw probability outputs to continuous calibrated probabilities $P_{\text{calibrated}} \in [9.97 \times 10^{-7}, 0.999999]$ using frozen out-of-fold parameters $\alpha = -0.000965, \beta = 1.000000$.

### 3.5 Extensible Modular Multimodal Fusion Engine
- **Interface Definition**:
  ```kotlin
  interface FusionStrategy {
      fun fuseProbabilities(probVoice: Double, probHandwriting: Double): FusionResult
  }
  ```
- **Current Implementation**: `ProvisionalEqualWeightFusion` ($w_{\text{voice}} = 0.50, w_{\text{handwriting}} = 0.50$) operating in logit space:
  $$\text{logit}(P_{\text{fused}}) = 0.50 \cdot \text{logit}(P_{\text{voice}}) + 0.50 \cdot \text{logit}(P_{\text{handwriting}})$$
  $$P_{\text{fused}} = \frac{1}{1 + \exp(-\text{logit}(P_{\text{fused}}))}$$
