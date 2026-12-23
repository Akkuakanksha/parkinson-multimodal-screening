# Pilot Analysis Plan

**Date:** August 28, 2026  
**Protocol Phase:** Analysis Plan for Pilot Study Data  

---

## 1. Planned Statistical Analysis

1. **Dataset Integrity Audit**: Validate session completion rates, missing modalities, and split isolation via `pilot_dataset_validation.py`.
2. **Unimodal vs Multimodal Incremental Value**: Evaluate ROC-AUC, PR-AUC, Sensitivity, Specificity, Brier score, Log loss, and $\Delta \text{AUC}$ via `pilot_statistical_analysis.py`.
3. **1,000-Repetition Bootstrap CIs**: Compute 95% confidence intervals using participant-level resampling.
4. **Test-Retest Reliability**: Compute Intra-Class Correlation (ICC) across repeated sessions via `pilot_reliability_analysis.py`.
5. **Device Robustness**: Analyze model outputs across hardware configurations via `pilot_device_analysis.py`.
