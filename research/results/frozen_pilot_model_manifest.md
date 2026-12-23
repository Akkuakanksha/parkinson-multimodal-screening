# Frozen Pilot Model & Protocol Manifest

**Manifest ID:** `MANIFEST-PILOT-v2.0-FROZEN-20260828`  
**Software Version:** `2.0.0`  
**Protocol Version:** `v2.0-frozen`  
**Study Mode:** `SUPERVISED_PILOT`  

---

## 1. Frozen Multimodal Specification

This document establishes the frozen technical specification for the supervised real-participant pilot study. Once real participant data collection commences, no silents modifications to models, feature definitions, calibration curves, or fusion weights are permitted.

---

## 2. Subsystem Specifications

### Voice Modality Pipeline
- **Feature Extractor:** `oxford_22_v2.0` (22 Oxford acoustic features)
- **Model Version:** `exp_v1_rf_v2.0` (Random Forest Classifier, `n_est=100`, `max_depth=5`)
- **Sampling Rate:** 44,100 Hz 16-bit PCM native (with DSP resampler fallback to 16,000 Hz)
- **Recording Duration:** 3.0 seconds continuous sustained phonation ("Ahhhhh")
- **Quality Thresholds:** RMS $\ge 0.01$, Clipping Ratio $\le 1.0\%$
- **Raw Audio Policy:** Zeroed and deleted in-memory immediately post-extraction (`raw_audio_retained=False`)

### Handwriting Modality Pipeline
- **Feature Extractor:** `v1.0-frozen` (9 touchscreen $x,y,t$ kinematic features)
- **Model Version:** `exp_h1_rf_v2.0` (Random Forest Classifier, `n_est=100`, `max_depth=5`)
- **Excluded Features:** Smart-pen pressure, pen azimuth, pen altitude, smart-pen metrics
- **Input Coordinates:** Touchscreen $x, y, t$ pointer events ONLY
- **Quality Thresholds:** Minimum touch points $\ge 15$, monotonic timestamps required

### Probability Calibration
- **Method:** Platt Sigmoid Calibration (`platt_v1.0`)
- **Fitting Data:** Out-of-fold cross-validation predictions strictly from development data
- **Locked Test Protection:** Zero access to `LOCKED_TEST` split participants

### Multimodal Fusion Engine
- **Primary Method:** `mc_fusion_v1.0` (Monte Carlo Uncertainty-Aware Fusion)
- **Logit Uncertainty Parameters:** $\sigma_{voice} = 0.08$, $\sigma_{hw} = 0.08$, $N = 10,000$ draws, fixed seed = $42$
- **Modal Weights:** $w_{voice} = 0.50$, $w_{hw} = 0.50$
- **Screening Indication Thresholds:** Lower $< 0.35$, Intermediate $0.35 - 0.65$, Elevated $> 0.65$
- **Quality Failure Output:** `UNABLE TO ASSESS` (`calibrated_probability = None`)
