# Real Supervised Pilot Readiness Checklist

**Date:** August 28, 2026  
**Protocol Phase:** Supervised Pilot Infrastructure & Production Workflow Preparation  
**Status:** **READY FOR REAL PILOT EXECUTION**

---

## 1. Production Pilot Workflow Verification Matrix

| Workflow Stage | Specification & Constraint | Verification Status | Implementation & Audit Result |
|---|---|---|---|
| **Participant Enrollment** | Pseudonymous ID generation (`PILOT-XXXXXX-hash`) & mode isolation | **VERIFIED** | Enforced in `research_data/storage.py` and REST API |
| **Voice Acquisition** | Acoustic features (`oxford_22_v2.0`), device metadata, duration, RMS/clipping QA | **VERIFIED** | Enforced in `mobile_app/main.py`; raw audio deleted immediately post-extraction |
| **Handwriting Acquisition** | Touchscreen $x,y,t$ acquisition ONLY; no pressure/azimuth/altitude/smart-pen data | **VERIFIED** | Filtered in `mobile_app/main.py` REST payload models |
| **Quality Control** | Return `UNABLE TO ASSESS` state with `calibrated_probability: None` on QA failure | **VERIFIED** | Enforced in `AssessmentSafetyLayer` (RMS < 0.01, clipping > 1%, pts < 15, non-monotonic) |
| **Clinician Assessment** | Clinician assessment saved & server-side locked prior to ML prediction viewing | **VERIFIED** | Enforced in `record_clinical_assessment` and `get_blinded_clinical_assessment` |
| **ML Prediction** | Computed only after clinical assessment lock | **VERIFIED** | Blinding layer blocks ML prediction output until assessment is locked |
| **Participant / Test-Set Lock** | Split group set to `LOCKED_TEST` upon study completion | **VERIFIED** | Enforced in `lock_test_set_participant` table and state machine |

---

## 2. Research Fusion Framework Readiness

| Fusion Method | Version Identifier | Status | Specification Summary |
|---|---|---|---|
| **Voice-Only** | `VOICE_ONLY_V1` | **VERIFIED** | Calibrated probability score ($p_{voice}$) derived from acoustic pipeline |
| **Handwriting-Only** | `HANDWRITING_ONLY_V1` | **VERIFIED** | Calibrated probability score ($p_{hw}$) derived from kinematic pipeline |
| **Simple Probability Average** | `SIMPLE_AVG_V1` | **VERIFIED** | Unweighted linear arithmetic mean: $(p_{voice} + p_{hw}) / 2$ |
| **Weighted Probability Fusion** | `WEIGHTED_PROB_V1` | **VERIFIED** | Weighted linear combination with normalized weights: $w_v p_{voice} + w_h p_{hw}$ |
| **Monte Carlo Uncertainty Fusion** | `mc_fusion_v1.0` | **VERIFIED** | Logit-space normal uncertainty sampling with fixed seed reproducibility |

---

## 3. Real Pilot Data Analysis Engine Readiness

- **Statistical Metrics Engine:** Evaluates ROC-AUC, PR-AUC, Sensitivity, Specificity, Precision, F1, Brier score, Expected Calibration Error (ECE), calibration slope & intercept.
- **Participant-Level Grouping:** Cluster bootstrapping groups by `study_participant_id` across 1,000 iterations to calculate 95% confidence intervals. Repeated sessions from the same participant are sampled as a cluster and **never** treated as independent.
- **Smartphone Device Robustness Analysis:** Evaluates feature stability and prediction shifts across hardware models using non-parametric Kruskal-Wallis H-testing. Device identity is strictly isolated and **never** used as a predictive feature.

---

## 4. Governance & Safety Declarations

> [!IMPORTANT]
> 1. **Zero Clinical Claims:** This system is a research infrastructure pipeline and does NOT claim clinical validation or provide medical diagnoses.
> 2. **Zero Synthetic / Fabricated Data:** Real pilot evaluation code operates exclusively on real pilot data once collected. Synthetic data is prohibited from mixing with real pilot data.
> 3. **Locked-Test Protection:** The locked test set (`LOCKED_TEST`) remains untouched, un-retrained, and isolated behind strict database constraints.
