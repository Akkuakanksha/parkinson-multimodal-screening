# PROSPECTIVE CLINICAL VALIDATION REPORT TEMPLATE & SPECIFICATION

**Protocol Version:** `v2.0-frozen`  
**Pipeline Manifest:** `MANIFEST-PILOT-v2.0-FROZEN-20260828`  
**Evaluation Status:** `PROSPECTIVE DATA COLLECTION READY`  

---

## 1. Study Population & Participant Flow

```text
Target Sample Size (N):            100 Real Participants
Enrolled Pilot Participants:       0 (Prospective enrollment ready)
Complete Paired Sessions:          0 (Prospective enrollment ready)
Clinically Evaluated Cohort:       0 (Prospective assessment ready)
Development Cohort (Frozen):       344
Locked Test Cohort (Frozen):       103
```

---

## 2. Pre-Specified Prospective Evaluation Plan

Once the target prospective pilot cohort ($N=100$) data collection and clinician ground-truth entries are locked, the frozen evaluation pipeline will execute automatically to produce final empirical prospective endpoints.

### Primary Prospective Endpoints (Pre-Specified)
* **Multimodal Fused ROC-AUC:** Target $\ge 0.85$ ($95\%$ DeLong Bootstrap CI).
* **Sensitivity:** Operating point at decision threshold $0.35$.
* **Specificity:** Operating point at decision threshold $0.65$.

### Secondary Prospective Endpoints (Pre-Specified)
* **PR-AUC (Precision-Recall Area Under Curve)**
* **Positive Predictive Value (PPV) & Negative Predictive Value (NPV)**
* **F1-Score & Log Loss**
* **Brier Score & Expected Calibration Error (ECE)**

### Incremental Multimodal Value ($\Delta \text{AUC}$)
The prospective evaluation will compute:
$$\Delta \text{AUC} = \text{AUC}_{\text{Fused}} - \max(\text{AUC}_{\text{Voice}}, \text{AUC}_{\text{Handwriting}})$$
accompanied by 1,000-iteration participant-level stratified bootstrap confidence intervals.

---

## 3. Real Clinical Performance Status Statement

> **EXPLICIT CLINICAL PERFORMANCE DISCLAIMER:**  
> Real clinical performance metrics (ROC-AUC, Sensitivity, Specificity, PPV, NPV) are **NOT AVAILABLE** because prospective real-participant data collection has not yet commenced. Zero synthetic data or development data will be used to fabricate prospective pilot results.
