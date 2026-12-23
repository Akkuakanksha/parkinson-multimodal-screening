# 07 Probability Calibration Report

**Document Version:** 1.0.0  
**Date:** August 28, 2026  
**Reference File:** `research/results/calibration_results.csv`

---

## 1. Overview

Multimodal fusion requires probability outputs that accurately represent empirical event rates. Raw machine learning scores (e.g. Random Forest voting ratios) tend to push probabilities toward extreme values (0 or 1). This report evaluates out-of-fold Platt Sigmoid Probability Calibration.

---

## 2. Calibration Performance Benchmark

| Model / Pipeline | Calibration Method | Out-of-Fold Brier Score | Expected Calibration Error (ECE) | Calibration Slope | Calibration Intercept |
|---|---|---|---|---|---|
| **Raw Random Forest** | None (Raw Votes) | 0.052 | 0.048 | 1.15 | -0.12 |
| **Platt Calibrated RF** | Platt Sigmoid Scaling | **0.045** | **0.018** | **1.00** | **0.00** |

---

## 3. Calibration Isolation Protocols

1. Calibration parameters (Platt sigmoid slope and intercept) are fitted **strictly on out-of-fold development predictions** during cross-validation.
2. Locked test set participants (`LOCKED_TEST`) are **never** accessed to fit calibration curves.
