# Final Multimodal Smartphone Screening Architecture

**Date:** August 28, 2026  
**System Target:** Smartphone-Based Multimodal Parkinson's Disease Screening Application  
**Primary Inputs:** Smartphone Microphone (Audio) + Smartphone Touchscreen ($(x, y, t)$ native `MotionEvent`)  
**Primary Output:** Calibrated Parkinson's Screening / Risk Score ($0\% \dots 100\%$)

---

## 1. End-to-End System Architecture

```
                                  SMARTPHONE HARDWARE
                                           │
                    ┌──────────────────────┴──────────────────────┐
                    │                                             │
            MICROPHONE SENSOR                             TOUCHSCREEN SENSOR
       (Native Android AudioRecord)                  (Native Android MotionEvent)
                    │                                             │
                    ▼                                             ▼
          16 kHz PCM Audio WAV                         (x, y, timestamp_ms)
                    │                                             │
                    ▼                                             ▼
        VOICE PREPROCESSING                          KINEMATIC PREPROCESSING
    (Segmenting Vowel Phonation)                  (Trajectory Length & Time Diffs)
                    │                                             │
                    ▼                                             ▼
      22 ACOUSTIC FEATURES                        9 FROZEN DYNAMIC FEATURES
   (MDVP Jitter, Shimmer, HNR, PPE)             (Velocity, Accel, Jerk, Tremor Power)
                    │                                             │
                    ▼                                             ▼
        FROZEN VOICE MODEL                        FROZEN H1 HANDWRITING MODEL
       (exp_v1_rf Benchmark)                         (exp_h1_rf Benchmark)
                    │                                             │
                    ▼                                             ▼
       CALIBRATED VOICE PROB                       CALIBRATED HANDWRITING PROB
        P_voice ∈ (0.0, 1.0)                      prob_platt_sigmoid_nested ∈ (0.0, 1.0)
                    │                                             │
                    └──────────────────────┬──────────────────────┘
                                           │
                                           ▼
                            MULTIMODAL PROBABILISTIC FUSION
                         (Bayesian Logit Risk Scoring Engine)
                                           │
                                           ▼
                           PARKINSON'S SCREENING RISK SCORE
                          [ Low Risk | Moderate | High Risk ]
```

---

## 2. Layer-by-Layer Architectural Specification

### Layer 1: Sensor Data Capture Engine
- **Voice Subsystem**: Native Android `AudioRecord` API capturing 3 seconds of sustained vowel /a/ phonation at 16 kHz, 16-bit mono PCM WAV.
- **Handwriting Subsystem**: Native Android `View.onTouchEvent` listening to `MotionEvent.ACTION_DOWN`, `ACTION_MOVE`, and `ACTION_UP`, recording floating-point screen coordinates $x(t)$, $y(t)$, and system timestamps $t_{\text{ms}}$. No digitizer pen or pressure hardware required.

### Layer 2: Feature Extraction Pipeline
- **Voice Pipeline**: Extracts 22 acoustic features (pitch jitter, amplitude shimmer, harmonic-to-noise ratio, pitch period entropy).
- **Handwriting Pipeline**: Extracts the 9 frozen dynamic kinematic features (`mean_velocity`, `std_velocity`, `max_velocity`, `mean_acceleration`, `std_acceleration`, `normalized_jerk`, `hesitation_pause_ratio`, `peak_tremor_freq_hz`, `tremor_band_power`).

### Layer 3: Frozen Machine Learning Classifiers
- **Voice Classifier**: Random Forest model (`exp_v1_rf`) trained on Oxford acoustic features.
- **Handwriting Classifier**: Frozen H1 Random Forest model (`exp_h1_rf`) trained on PaHaW dynamic touchscreen features.

### Layer 4: Nested Probability Calibration Layer
- **Handwriting Probability**: Consumes `prob_platt_sigmoid_nested` generated strictly via nested inner 3-fold / outer 5-fold participant-grouped cross-validation, mapping outputs into smooth non-extreme bounds ($9.97 \times 10^{-7} \dots 0.999999$).
- **Voice Probability**: Consumes Platt-calibrated voice probabilities $P_{\text{voice}}$.

### Layer 5: Multimodal Bayesian Fusion & Risk Engine
- Combines calibrated probabilities in logit space:
  $$\text{logit}(P_{\text{fused}}) = w_{\text{v}} \cdot \text{logit}(P_{\text{voice}}) + w_{\text{hw}} \cdot \text{logit}(P_{\text{hw}})$$
  $$P_{\text{final}} = \frac{1}{1 + \exp(-\text{logit}(P_{\text{fused}}))}$$
- Output Categories:
  - **Low Risk**: $P_{\text{final}} < 0.35$
  - **Moderate Risk**: $0.35 \le P_{\text{final}} < 0.65$
  - **High Risk**: $P_{\text{final}} \ge 0.65$

---

## 3. Clear Boundaries Between Pipeline Stages

| Pipeline Stage | Inputs | Processing Logic | Output Data |
|---|---|---|---|
| **Training** | Oxford Voice & PaHaW Touch Datasets | Subject-grouped 5-fold CV, inner-fold calibration fitting. | Frozen Base Pipelines & Calibrator Parameters. |
| **Validation** | Replicated Voice & PaHaW LOTO Tasks | External dataset holdouts, task-level robustness testing. | Generalization bounds & diagnostic metrics. |
| **Test** | Held-out participant folds | Final leakage-free evaluation. | Frozen benchmark metrics. |
| **Deployment** | Smartphone Audio & Touch Trajectories | Real-time feature extraction, frozen pipeline transform. | Calibrated Multimodal Risk Score. |
