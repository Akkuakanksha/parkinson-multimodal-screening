# System Architecture & Technical Specifications

## 1. System Overview

This system provides a non-diagnostic, smartphone-native screening protocol for Parkinson's Disease (PD). It captures acoustic signals during sustained phonation and touch trajectory dynamics during guided drawing tasks. The backend processes raw signals into digital biomarkers, evaluates independent Random Forest models, calibrates output probability estimates, and fuses modal predictions via Monte Carlo uncertainty sampling.

---

## 2. End-to-End Workflow

```
[Android App]
  ├── Audio Recording (AudioRecord: PCM 44.1kHz, 16-bit Mono)
  └── Kinematic Drawing (Canvas MotionEvent: x, y, timestamp_ms)
        │
        ▼ HTTPS POST /api/v1/screen
[FastAPI Backend Engine]
  ├── Payload Validation & Decoding (Pydantic v2)
  ├── Voice Biomarker Extractor (librosa/scipy -> 26 acoustic features)
  └── Handwriting Biomarker Extractor (numpy/scipy -> 18 kinematic features)
        │
        ├─────────────────────────────────────┐
        ▼                                     ▼
[Voice Random Forest Model]          [Handwriting Random Forest Model]
  └── Raw Probability P_v_raw          └── Raw Probability P_h_raw
        │                                     │
        ▼                                     ▼
[Voice Calibrator (Platt/Isotonic)]   [Handwriting Calibrator (Platt/Isotonic)]
  └── Calibrated P_v                    └── Calibrated P_h
        │                                     │
        └──────────────────┬──────────────────┘
                           ▼
            [Monte Carlo Fusion Engine]
              ├── Sample P_v ~ Beta/Gaussian(P_v, Var_v)
              ├── Sample P_h ~ Beta/Gaussian(P_h, Var_h)
              ├── Compute Weighted Probability P_fused_i
              └── Compute Mean Screening Risk & 95% Confidence Interval
                           │
                           ▼
            [Screening Response Payload]
              ├── Estimated Risk Score (0.0 - 1.0)
              ├── Risk Category (Low / Moderate / Elevated Screening Risk)
              ├── 95% Uncertainty Confidence Interval [Lower, Upper]
              └── Mandatory Medical Disclaimer
```

---

## 3. Data Capture Constraints (Hardware Independence)

To ensure the screening tool works universally on any Android smartphone, **all hardware-dependent sensor inputs are explicitly excluded**:

| Hardware Capability | Inclusion Status | Rationale |
|---|---|---|
| Smartphone Microphone | **INCLUDED** | Standard audio capture available on 100% of Android devices. |
| Smartphone Touchscreen | **INCLUDED** | Standard touch sampling (`x`, `y`, `t`) available on all Android screens. |
| Digitizer Pressure ($F$) | **EXCLUDED** | Only available on specialized devices (S-Pen, Wacom). |
| Pen Altitude ($\phi$) | **EXCLUDED** | Specialized active stylus requirement. |
| Pen Azimuth ($\theta$) | **EXCLUDED** | Specialized active stylus requirement. |
| Smart Surface Incline | **EXCLUDED** | Non-reproducible across commodity smartphones. |

---

## 4. Probability Calibration Mathematics

Random Forest classifiers produce output probabilities based on tree vote ratios:
$$P_{\text{raw}}(Y=1|X) = \frac{1}{T} \sum_{t=1}^{T} h_t(X)$$

However, uncalibrated tree ensemble vote ratios tend to push probabilities away from 0 and 1, resulting in poorly calibrated risk scores.

### Calibration Algorithms Used
1. **Platt Scaling (Logistic Calibration):**
   $$P_{\text{calibrated}}(Y=1|X) = \frac{1}{1 + \exp(A \cdot P_{\text{raw}} + B)}$$
   Parameters $A$ and $B$ are fit using maximum likelihood estimation on a held-out validation set.

2. **Isotonic Regression (Non-parametric Calibration):**
   Fits a non-decreasing step function $m(P_{\text{raw}})$ to minimize mean squared error:
   $$\min_m \sum_{i=1}^N (y_i - m(P_{\text{raw}, i}))^2 \quad \text{subject to } m(a) \le m(b) \text{ whenever } a \le b$$

---

## 5. Monte Carlo Uncertainty-Aware Fusion Algorithm

Let $\hat{P}_v$ be the calibrated voice risk score with variance estimate $\sigma_v^2$ derived from tree variance across the forest.  
Let $\hat{P}_h$ be the calibrated handwriting risk score with variance estimate $\sigma_h^2$.

### Monte Carlo Sampling Procedure:
1. **Draw $N = 10,000$ Monte Carlo samples** for voice and handwriting:
   $$S_v^{(k)} \sim \text{TruncatedNormal}(\hat{P}_v, \sigma_v^2, 0, 1), \quad k = 1, \dots, N$$
   $$S_h^{(k)} \sim \text{TruncatedNormal}(\hat{P}_h, \sigma_h^2, 0, 1), \quad k = 1, \dots, N$$

2. **Inverse Variance Weighting for Fusion Sample $k$**:
   $$w_v = \frac{1 / \sigma_v^2}{1 / \sigma_v^2 + 1 / \sigma_h^2}, \quad w_h = \frac{1 / \sigma_h^2}{1 / \sigma_v^2 + 1 / \sigma_h^2}$$
   $$S_{\text{fused}}^{(k)} = w_v S_v^{(k)} + w_h S_h^{(k)}$$

3. **Output Metrics Computation**:
   - **Fused Risk Score ($\mu_{\text{risk}}$):**
     $$\mu_{\text{risk}} = \frac{1}{N} \sum_{k=1}^{N} S_{\text{fused}}^{(k)}$$
   - **95% Confidence Interval:**
     $$\text{CI}_{95\%} = \left[ Q_{0.025}\left(S_{\text{fused}}\right), \, Q_{0.975}\left(S_{\text{fused}}\right) \right]$$
   - **Epistemic Uncertainty Metric:**
     $$\sigma_{\text{uncertainty}} = \text{std}\left(S_{\text{fused}}\right)$$

---

## 6. Patient-Level Grouped Validation Protocol

To prevent **patient data leakage** across train and test sets, repeated recordings from the same individual must strictly remain in either the training set or the testing set, but never both.

- **Splitter Algorithm:** `GroupKFold(n_splits=5)` / `GroupShuffleSplit(n_splits=5, test_size=0.2, random_state=42)`
- **Group Key:** `subject_id` (Unique patient identity)
- **Constraint Check:**
  $$\text{Subjects}(\mathcal{D}_{\text{train}}) \cap \text{Subjects}(\mathcal{D}_{\text{test}}) = \emptyset$$
