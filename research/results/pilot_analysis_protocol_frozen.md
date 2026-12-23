# Frozen Pilot Statistical Analysis Protocol

**Date:** August 28, 2026  
**Protocol Phase:** Pre-Specified Frozen Analysis Protocol  
**Lock Status:** FROZEN — Locked prior to unblinding locked clinical test set predictions.

---

## 1. Primary & Secondary Endpoints

- **Primary Endpoint**: Multimodal Screening Model ROC-AUC on locked test set participants vs independent clinician diagnosis (`PD` vs `CONTROL`).
- **Secondary Endpoints**: PR-AUC, Sensitivity, Specificity, Positive Predictive Value (PPV), Negative Predictive Value (NPV), F1, Brier score, Log loss, Expected Calibration Error (ECE).

---

## 2. Statistical Methodology & Leakage Isolation

1. **Bootstrap Resampling**: 1,000-repetition participant-level bootstrap resampling for 95% Clopper-Pearson / percentile confidence intervals.
2. **Incremental Value Analysis**: Pre-specified $\Delta \text{ROC-AUC} = \text{AUC}_{\text{fused}} - \text{AUC}_{\text{handwriting}}$ and $\Delta \text{Brier} = \text{Brier}_{\text{fused}} - \text{Brier}_{\text{handwriting}}$.
3. **Split Isolation**: Test set participants (`LOCKED_TEST`) are isolated programmatically; model parameters $w^*$ are fit on outer training splits (`TRAIN`) ONLY.
