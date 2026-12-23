# Statistical Analysis Plan for Clinical Validation

**Date:** August 28, 2026  
**Protocol Phase:** Statistical Analysis Plan (SAP)  
**Objective:** Predefine primary/secondary statistical endpoints prior to unblinding the locked test set.

---

## 1. Primary Statistical Endpoint

- **Endpoint**: Receiver Operating Characteristic Area Under Curve (ROC-AUC) of the Multimodal Screening Model evaluated on the locked, completely unseen participant test set against independent physician diagnosis (PD vs. Control).
- **Hypothesis Test**: $H_0: \text{AUC}_{\text{multimodal}} = 0.50$ vs $H_1: \text{AUC}_{\text{multimodal}} > 0.50$.

---

## 2. Secondary Statistical Endpoints

1. **Precision-Recall Area Under Curve (PR-AUC)**.
2. **Sensitivity & Specificity** at the predefined locked threshold, reported with 95% Clopper-Pearson Confidence Intervals.
3. **Positive Predictive Value (PPV) & Negative Predictive Value (NPV)**.
4. **Brier Score & Expected Calibration Error (ECE)**.
5. **Incremental Value Test**: DeLong's test comparing $\text{AUC}_{\text{multimodal}}$ against $\text{AUC}_{\text{voice}}$ and $\text{AUC}_{\text{handwriting}}$.
