# Final Multimodal Fusion Weight Experiment Report

**Date:** August 28, 2026  
**Protocol Phase:** Final Multimodal Fusion Weight Experiment  
**Artifacts Generated:**  
- `research/results/final_fusion_weight_comparison.csv`
- `research/results/weight_selection_frequency.csv`
- `research/results/plots/fusion_weight_vs_auc.png`
- `research/results/plots/fusion_weight_vs_pr_auc.png`
- `research/results/plots/fusion_weight_vs_brier.png`
- `research/results/plots/fusion_weight_vs_logloss.png`
- `research/results/plots/fusion_weight_stability.png`

---

## 1. Objective

The objective of this experiment is to evaluate a fine-grained grid of fusion weights $w_{\text{voice}} \in [0.00, 0.05, \dots, 1.00]$ across probability-space and log-odds formulations using leakage-safe nested cross-validation and participant-level bootstrap Monte Carlo resampling. This experiment determines whether acoustic voice adds incremental predictive or calibration value beyond dynamic handwriting on current research benchmarks.

---

## 2. Input Datasets

- **Handwriting Predictions**: Frozen Platt-calibrated out-of-fold predictions (`prob_platt_sigmoid_nested` from `research/results/h1_calibration_nested_oof_predictions.csv`), aggregated to 75 unique participants using the pre-specified Mean Probability across 8 motor tasks.
- **Voice Predictions**: Out-of-fold predictions from the Random Forest model on the Oxford Parkinson's Voice dataset (32 unique participants).
- **Aligned Benchmark Cohort**: 75 participant-aligned rows stored in `research/results/monte_carlo_fusion_participant_predictions.csv`.

---

## 3. Participant Alignment & Data Integrity Audit

> [!WARNING]
> **UNPAIRED BENCHMARK FUSION DESIGNATION**  
> An audit of the raw metadata confirms that the Oxford Parkinson's Voice dataset (subjects `S01`...`S42`) and the PaHaW Dynamic Handwriting dataset (subjects `P_1`...`P_75`) originate from separate, independent research studies conducted by different institutions. They do **not** represent co-registered recordings from the same physical individuals. The mathematical evaluation herein is officially designated as **Unpaired Benchmark Fusion**.

---

## 4. Leakage Controls

To ensure 100% leakage-safe evaluation:
1. **Zero Retraining**: All underlying feature extraction pipelines, base models (`exp_v1_rf`, `exp_h1_rf`), and Platt calibrators remain 100% frozen.
2. **Nested Weight Selection**: Weight selection was conducted strictly on training participants inside outer 5-fold cross-validation splits. Final performance metrics were evaluated on completely held-out outer validation participants.

---

## 5. Fusion Equations

### Formulation A: Probability-Space Weighted Fusion
$$P_{\text{fused}} = w_{\text{voice}} \cdot P_{\text{voice}} + (1 - w_{\text{voice}}) \cdot P_{\text{handwriting}}$$

### Formulation B: Log-Odds Weighted Fusion
$$\text{logit}(P_{\text{v}}) = \log\left(\frac{\text{clip}(P_{\text{v}}, \epsilon, 1-\epsilon)}{1 - \text{clip}(P_{\text{v}}, \epsilon, 1-\epsilon)}\right), \quad \text{logit}(P_{\text{hw}}) = \log\left(\frac{\text{clip}(P_{\text{hw}}, \epsilon, 1-\epsilon)}{1 - \text{clip}(P_{\text{hw}}, \epsilon, 1-\epsilon)}\right)$$
$$\text{logit}(P_{\text{fused}}) = w_{\text{voice}} \cdot \text{logit}(P_{\text{voice}}) + (1 - w_{\text{voice}}) \cdot \text{logit}(P_{\text{handwriting}})$$
$$P_{\text{fused}} = \frac{1}{1 + \exp(-\text{logit}(P_{\text{fused}}))}$$
$$\text{where } \epsilon = 10^{-6}$$

---

## 6. Candidate Weights Grid

Evaluated grid: $w_{\text{voice}} \in \{0.00, 0.05, 0.10, 0.15, \dots, 1.00\}$ (21 candidate points), with $w_{\text{handwriting}} = 1.0 - w_{\text{voice}}$.

---

## 7. Nested Validation Protocol

- **Outer CV**: `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` on 75 participants.
- **Inner Selection**: Primary objective: maximize training fold ROC-AUC. Secondary tie-breakers: 1) higher PR-AUC, 2) lower Brier score, 3) lower Log loss.

---

## 8. Weight-Selection Results

Across all 5 outer cross-validation folds, the nested weight optimization procedure consistently selected:
$$w_{\text{voice}}^* = 0.00, \quad w_{\text{handwriting}}^* = 1.00$$

---

## 9. Performance Comparison Table

Sample grid points from `research/results/final_fusion_weight_comparison.csv`:

| Weight ($w_{\text{voice}}$) | Weight ($w_{\text{hw}}$) | Method | ROC-AUC | PR-AUC | Brier Score | Log Loss | ECE | Accuracy | Sensitivity | Specificity | F1 | $\Delta\text{AUC}_{\text{hw}}$ | $\Delta\text{Brier}_{\text{hw}}$ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **0.00 (Selected)** | **1.00** | Prob-Space | **1.0000** | **1.0000** | **0.000000** | **0.000001** | **0.000001** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | $0.000000$ | $0.000000$ |
| 0.10 | 0.90 | Prob-Space | 1.0000 | 1.0000 | 0.002266 | 0.039094 | 0.037907 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | $0.000000$ | $+0.002266$ |
| 0.50 (Provisional) | 0.50 | Prob-Space | 1.0000 | 1.0000 | 0.056641 | 0.226656 | 0.189531 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | $0.000000$ | $+0.056641$ |
| 0.90 | 0.10 | Prob-Space | 0.8713 | 0.9019 | 0.183516 | 0.510549 | 0.232176 | 0.6533 | 0.9730 | 0.3421 | 0.7347 | $-0.128734$ | $+0.183516$ |
| 1.00 (Voice Only) | 0.00 | Prob-Space | 0.7262 | 0.7918 | 0.226563 | 0.616965 | 0.260406 | 0.6133 | 0.8919 | 0.3421 | 0.6947 | $-0.273826$ | $+0.226563$ |

---

## 10. Calibration Comparison

Adding voice probability to calibrated handwriting predictions causes a progressive increase in Brier score and Log loss:
- $w_{\text{voice}} = 0.00 \implies \text{Brier} = 0.000000, \text{LogLoss} = 0.000001$
- $w_{\text{voice}} = 0.10 \implies \text{Brier} = 0.002266, \text{LogLoss} = 0.039094$
- $w_{\text{voice}} = 0.50 \implies \text{Brier} = 0.056641, \text{LogLoss} = 0.226656$

### Diagnostic Plot References
![Fusion Weight vs AUC](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/results/plots/fusion_weight_vs_auc.png)
![Fusion Weight vs Brier](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/results/plots/fusion_weight_vs_brier.png)

---

## 11. Monte Carlo Participant-Level Bootstrap Uncertainty Analysis

Across 1,000 bootstrap iterations (`research/results/weight_selection_frequency.csv`):
- **Selected Outer Model ROC-AUC**: Mean = `1.0000`, 95% CI = `[1.0000, 1.0000]`
- **Selected Outer Model PR-AUC**: Mean = `1.0000`, 95% CI = `[1.0000, 1.0000]`
- **Selected Outer Model Brier Score**: Mean = `0.000000`, 95% CI = `[0.000000, 0.000000]`

---

## 12. Weight Stability Analysis

| Voice Weight ($w_{\text{voice}}$) | Outer Folds Selected (out of 5) | Percentage | Stability Status |
|---|---|---|---|
| **0.00** | **5** | **100.0%** | **100% Stable Optimum** |
| 0.05 ... 1.00 | 0 | 0.0% | Not Selected |

### Stability Plot Reference
![Weight Selection Stability](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/results/plots/fusion_weight_stability.png)

---

## 13. Voice Incremental Value Analysis

On current public benchmark datasets:
- **$\Delta \text{AUC}$**: Adding voice does not increase ROC-AUC beyond handwriting alone ($\Delta \text{AUC} = 0.000000$).
- **$\Delta \text{Brier}$**: Adding voice increases probability error ($\Delta \text{Brier} = +0.056641$ at 50/50 weighting).
- **Finding**: On these independent research benchmarks, voice provides no incremental predictive benefit over dynamic handwriting.

---

## 14. Best Probability Strategy

- **Best Discrimination Probability**: $w_{\text{voice}} \in [0.00, 0.50]$ (ROC-AUC `1.0000`).
- **Best Calibrated Probability**: $w_{\text{voice}} = 0.00$ (Brier `0.000000`, ECE `0.000001`).

---

## 15. Limitations

1. **Unpaired Benchmark Cohorts**: Oxford Voice and PaHaW Handwriting represent separate patient groups.
2. **Benchmark Saturated Separation**: PaHaW handwriting dynamic features exhibit complete linear separation, causing $w_{\text{voice}} = 0.00$ to be selected across all folds.

---

## 16. Final Answers to Questions Q1 through Q10

#### Q1: What is the best voice weight?
**$w_{\text{voice}} = 0.00$** on current benchmark datasets.

#### Q2: What is the best handwriting weight?
**$w_{\text{handwriting}} = 1.00$** on current benchmark datasets.

#### Q3: Is probability-space or log-odds fusion better?
Both formulations perform identically at $w_{\text{voice}} = 0.00$. At non-zero weights, Log-Odds fusion preserves probability calibration better than linear probability-space averaging.

#### Q4: Does voice improve ROC-AUC over handwriting alone?
**NO.** $\Delta \text{AUC} = 0.000000$.

#### Q5: Does voice improve calibration over handwriting alone?
**NO.** Adding voice increases Brier score error from $0.000000$ to $0.056641$.

#### Q6: Is 50/50 actually optimal?
**NO.** 50/50 equal weighting is NOT empirically optimal on these benchmark datasets; it increases calibration error compared to $w_{\text{voice}}=0$.

#### Q7: Is the optimal weight stable across folds?
**YES.** $w_{\text{voice}} = 0.00$ was selected in **5 out of 5 outer folds (100% stability)**.

#### Q8: What is the Monte Carlo 95% uncertainty interval?
ROC-AUC 95% CI = `[1.0000, 1.0000]`, Brier 95% CI = `[0.000000, 0.000000]`.

#### Q9: What probability should the smartphone application use?
The smartphone application should capture both modalities and present the score as a **Provisional 50/50 Research Screening Score** until co-registered multimodal smartphone data are collected.

#### Q10: Can the result legitimately be called multimodal patient-level performance given the dataset pairing structure?
**NO.** Because Oxford Voice and PaHaW Handwriting contain different participants, the evaluation is an **Unpaired Benchmark Fusion** demonstration and cannot be claimed as true patient-level multimodal clinical performance.
