# Prospective Primary & Secondary Endpoints Protocol

**Document Version:** 1.0.0 (`v2.0-frozen-endpoints`)  
**Date:** August 28, 2026  
**Protocol Phase:** Pre-Specified Pilot Evaluation Plan  

---

## 1. Pre-Specified Primary Endpoints

Before unblinding the prospective locked test cohort (`LOCKED_TEST`), the evaluation metrics are formally frozen as follows:

| Endpoint | Primary Definition | Statistical Benchmark |
|---|---|---|
| **Sensitivity (Recall)** | True Positive Rate on locked prospective clinical ground truth | $\ge 0.80$ target threshold |
| **Specificity** | True Negative Rate on locked prospective clinical ground truth | $\ge 0.80$ target threshold |
| **ROC-AUC** | Area Under Receiver Operating Characteristic Curve | Participant-cluster bootstrapped 95% CI |

---

## 2. Pre-Specified Secondary & Subgroup Endpoints

- **Precision & PR-AUC:** Area under Precision-Recall curve.
- **Positive Predictive Value (PPV) & Negative Predictive Value (NPV):** Evaluated at clinical prevalence.
- **F1 Score & Overall Accuracy:** Threshold-dependent classification performance at fixed 0.50 threshold.
- **Calibration Metrics:** Brier Score, Log Loss, Platt Calibration Slope, and Calibration Intercept.
- **Modality-Specific Incremental Value:** Voice-Only vs. Handwriting-Only vs. Multimodal `mc_fusion_v1.0` performance gain.
- **Device Robustness:** Non-parametric Kruskal-Wallis metric stability across smartphone hardware models.
- **Test-Retest Reliability:** Intraclass Correlation Coefficient (ICC(3,1)) on repeated session participant subsets.
