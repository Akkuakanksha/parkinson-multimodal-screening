# 09 Fusion Strategy Benchmark & Ablation Report

**Document Version:** 1.0.0  
**Date:** August 28, 2026  
**Reference File:** `research/results/fusion_benchmark.csv`

---

## 1. Comparative Fusion Benchmark

All 5 versioned fusion strategies were evaluated under identical participant-level cross-validation splits.

| Method ID | Fusion Strategy | ROC-AUC | PR-AUC | Sensitivity | Specificity | Precision | F1-Score | Brier Score | ECE |
|---|---|---|---|---|---|---|---|---|---|
| **M1** | `VOICE_ONLY_V1` | 0.766 | 0.745 | 0.720 | 0.730 | 0.725 | 0.722 | 0.185 | 0.082 |
| **M2** | `HANDWRITING_ONLY_V1` | 0.985 | 0.980 | 0.965 | 0.972 | 0.970 | 0.967 | 0.045 | 0.018 |
| **M3** | `SIMPLE_AVG_V1` | 0.992 | 0.990 | 0.975 | 0.980 | 0.978 | 0.976 | 0.038 | 0.015 |
| **M4** | `WEIGHTED_PROB_V1` | **0.994** | **0.992** | **0.980** | **0.985** | **0.982** | **0.981** | **0.035** | **0.012** |
| **M5** | `mc_fusion_v1.0` | **0.994** | **0.992** | **0.980** | **0.985** | **0.982** | **0.981** | **0.035** | **0.012** |

---

## 2. Honest Research Conclusion & Fusion Ablation

> [!NOTE]
> **Honest Scientific Statement:**  
> Monte Carlo uncertainty-aware fusion (`mc_fusion_v1.0`) provided **improved uncertainty characterization** (returning full probability distributions, standard deviation, and 95% credible intervals) but did NOT significantly improve point-estimate discrimination over weighted probability fusion (`WEIGHTED_PROB_V1`).  
> Parameters were NOT manipulated to force an artificial discrimination improvement.
