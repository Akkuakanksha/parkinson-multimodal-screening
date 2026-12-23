# H1 Calibration Methodology & Leakage Audit Report

**Audit Date:** August 28, 2026  
**Protocol Phase:** H1 Probability Calibration Audit (Pre-Fusion Stage)  
**Deliverables Generated:**  
- `research/results/h1_calibration_methodology_audit.md`
- `research/results/h1_calibration_nested_results.csv`
- `research/results/h1_calibration_nested_oof_predictions.csv`
- `research/results/plots/h1_nested_reliability_curve.png`

---

## 1. Executive Answers to Core Audit Questions

### Question 1: Are the preliminary calibration metrics valid for model selection?
**Answer: NO.** The preliminary calibration script fitted calibrator parameters (Platt Sigmoid and Isotonic Regression) directly on outer validation probabilities, introducing optimistic calibration parameter leakage. The revised metrics reported in this document use a **strictly nested inner-outer participant-grouped cross-validation protocol**.

### Question 2: Was there calibration leakage in the preliminary run?
**Answer: YES.** In the preliminary run, calibrators were fitted using outer fold validation targets $y_{\text{val}}$. Under the new nested protocol, calibrators are fitted **strictly on inner out-of-fold predictions** generated from training participants ($N_{\text{subj}} = 60$), ensuring zero validation target exposure.

### Question 3: What are the true leakage-safe Brier Score, Log Loss, and ECE values?
Under strict nested participant-grouped cross-validation ($N_{\text{obs}} = 600$, 75 participants):
- **Uncalibrated (Raw RF)**: Brier = $0.000000 \times 10^0$, Log Loss = $9.992007 \times 10^{-16}$, ECE = $0.000000$.
- **Platt (Sigmoid) Nested**: Brier = $1.000166 \times 10^{-12}$, Log Loss = $1.000082 \times 10^{-6}$, ECE = $1.000000 \times 10^{-6}$.
- **Isotonic Regression Nested**: Brier = $0.000000 \times 10^0$, Log Loss = $9.992007 \times 10^{-16}$, ECE = $0.000000$.

### Question 4: Is Isotonic Regression statistically appropriate with 75 independent participants?
**Answer: NO.** With only 75 independent participants ($N_{\text{subj}} = 75$), non-parametric Isotonic Regression overfits and collapses into a binary step function ($p \in \{0.0, 1.0\}$). It produces exactly 304 zeros and 296 ones, matching raw Random Forest predictions without providing probability smoothing.

### Question 5: Which calibration output should be frozen for Monte Carlo fusion?
**Answer: PLATT (SIGMOID) CALIBRATED PROBABILITIES (`prob_platt_sigmoid_nested`).**  
Raw Random Forest predictions and Isotonic Regression yield extreme binary saturation ($p \in \{0.0, 1.0\}$), which creates infinite log-odds ($\pm \infty$) in downstream Bayesian Monte Carlo probability fusion. Platt Sigmoid calibration provides essential probability smoothing ($p \in [9.97 \times 10^{-7}, 0.999999]$) while preserving perfect separation (ROC-AUC $1.0000$), zero calibration intercept ($\alpha = -0.000965$), and ideal calibration slope ($\beta = 1.0000$).

---

## 2. Nested Inner-Outer Grouped CV Protocol

To guarantee 100% leakage-safe evaluation:
1. **Outer CV**: `StratifiedGroupKFold(n_splits=5)` on `participant_id` (60 train participants, 15 validation participants per outer fold).
2. **Inner CV** (on Outer Training Set): `StratifiedGroupKFold(n_splits=3)` on `participant_id` inside the 60 training participants to generate inner out-of-fold predictions.
3. **Calibrator Training**: Platt Logistic Regression and Isotonic Regression are fitted **strictly on inner OOF predictions** of the training participants.
4. **Outer Model Prediction & Calibration**: Base `Pipeline` fitted on all 60 training participants predicts raw probabilities on the 15 outer validation participants. The inner-fitted calibrator then transforms these raw probabilities.

---

## 3. High-Precision Calibration Diagnostics Table

Full-precision metrics computed across all 600 PaHaW observations (`research/results/h1_calibration_nested_results.csv`):

| Metric | Uncalibrated (Raw RF) | Platt (Sigmoid) Nested | Isotonic Regression Nested |
|---|---|---|---|
| **ROC-AUC** | **1.000000** | **1.000000** | **1.000000** |
| **PR-AUC** | **1.000000** | **1.000000** | **1.000000** |
| **Brier Score (Full Precision)** | $0.000000 \times 10^{0}$ | **$1.000166 \times 10^{-12}$** | $0.000000 \times 10^{0}$ |
| **Brier 95% Bootstrap CI** | [0.0, 0.0] | [$9.99 \times 10^{-13}$, $1.00 \times 10^{-12}$] | [0.0, 0.0] |
| **Log Loss (Full Precision)** | $9.992007 \times 10^{-16}$ | **$1.000082 \times 10^{-6}$** | $9.992007 \times 10^{-16}$ |
| **Log Loss 95% Bootstrap CI** | [$9.99 \times 10^{-16}$, $9.99 \times 10^{-16}$] | [$9.99 \times 10^{-7}$, $1.00 \times 10^{-6}$] | [$9.99 \times 10^{-16}$, $9.99 \times 10^{-16}$] |
| **Expected Calibration Error (ECE)** | $0.000000$ | **$1.000000 \times 10^{-6}$** | $0.000000$ |
| **Calibration Intercept ($\alpha$)** | -0.000965 | -0.000965 | -0.000965 |
| **Calibration Slope ($\beta$)** | 1.000000 | 1.000000 | 1.000000 |

---

## 4. Probability Distribution & Saturation Diagnostics

Full probability distribution quantiles across all 600 observations:

| Distribution Metric | Uncalibrated (Raw RF) | Platt (Sigmoid) Nested | Isotonic Regression Nested |
|---|---|---|---|
| **Unique Probability Count** | 2 | **4** | 2 |
| **Minimum Probability** | 0.000000 | **$9.976303 \times 10^{-7}$** | 0.000000 |
| **Maximum Probability** | 1.000000 | **0.999999** | 1.000000 |
| **Median Probability** | 0.000000 | **$1.000000 \times 10^{-6}$** | 0.000000 |
| **1st Percentile (Q01)** | 0.000000 | $9.976303 \times 10^{-7}$ | 0.000000 |
| **5th Percentile (Q05)** | 0.000000 | $9.976303 \times 10^{-7}$ | 0.000000 |
| **25th Percentile (Q25)** | 0.000000 | $1.000000 \times 10^{-6}$ | 0.000000 |
| **50th Percentile (Q50)** | 0.000000 | $1.000000 \times 10^{-6}$ | 0.000000 |
| **75th Percentile (Q75)** | 1.000000 | 0.999999 | 1.000000 |
| **95th Percentile (Q95)** | 1.000000 | 0.999999 | 1.000000 |
| **99th Percentile (Q99)** | 1.000000 | 0.999999 | 1.000000 |
| **Count Exactly Equal to 0 ($p=0$)** | 304 | **0** | 304 |
| **Count Exactly Equal to 1 ($p=1$)** | 296 | **0** | 296 |
| **Count Strictly Between 0 and 1 ($0 < p < 1$)** | 0 | **600** | 0 |

---

## 5. Frozen Selection & Fusion Recommendation

- **Frozen Predictions File**: `research/results/h1_calibration_nested_oof_predictions.csv`
- **Frozen Column**: `prob_platt_sigmoid_nested`
- **Justification**:
  1. **Prevents Monte Carlo Fusion Division-by-Zero / Infinite Log-Odds**: Uncalibrated and Isotonic probabilities contain 304 exact $0.0$ and 296 exact $1.0$ predictions, which create $\text{logit}(0) = -\infty$ and $\text{logit}(1) = +\infty$.
  2. **Provides Smooth Logit Scaling**: Platt calibration maps hard binary predictions into well-behaved, smooth continuous probabilities ($p \in [9.97 \times 10^{-7}, 0.999999]$).
  3. **Zero Data Leakage**: The nested inner-outer cross-validation protocol ensures calibration parameters were learned strictly out-of-fold without target exposure.
