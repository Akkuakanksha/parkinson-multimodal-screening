# Machine Learning Pipeline & Evaluation Specification

## 1. Overview

This document specifies the training, validation, probability calibration, and fusion algorithms for the Parkinson's Disease screening machine learning pipeline.

---

## 2. Validation Protocol & Patient Leakage Prevention

### 2.1 Grouped Partitioning Rule
Multiple voice or handwriting recordings collected from the same participant must **never** appear in both training and evaluation folds. 

- **Cross-Validation Scheme:** 5-Fold Grouped Cross-Validation (`GroupKFold` / `GroupShuffleSplit`).
- **Group Identifier:** `subject_id`.
- **Validation Metric:** Out-of-fold predictions pooled across all 5 folds.

```
Full Dataset (Subjects S1, S2, ..., S100)
    ├── Fold 1: Train (S21-S100), Test (S1-S20)
    ├── Fold 2: Train (S1-S20, S41-S100), Test (S21-S40)
    ├── Fold 3: Train (S1-S40, S61-S100), Test (S41-S60)
    ├── Fold 4: Train (S1-S60, S81-S100), Test (S61-S80)
    └── Fold 5: Train (S1-S80), Test (S81-S100)
```

---

## 3. Independent Random Forest Classifiers

Two separate, un-fused Random Forests are trained for voice and handwriting domains.

### 3.1 Model Hyperparameters
- **Estimators ($N_{\text{trees}}$):** 200 – 500 decision trees.
- **Max Depth:** 6 – 12 (restricted to prevent overfitting on clinical biomarker tables).
- **Criterion:** Gini Impurity or Log Loss (Entropy).
- **Class Weighting:** `class_weight='balanced'` to compensate for dataset positive/control imbalances.
- **Feature Subsampling (`max_features`):** `'sqrt'` or $\log_2(M)$.

---

## 4. Post-Hoc Probability Calibration

Because decision tree ensembles output uncalibrated vote fractions, out-of-fold predictions are calibrated prior to Monte Carlo fusion.

### 4.1 Calibration Schemes Compared
1. **Platt Scaling (Sigmoid):**
   ```python
   from sklearn.calibration import CalibratedClassifierCV
   calibrated_rf = CalibratedClassifierCV(estimator=rf_model, method='sigmoid', cv='prefit')
   ```
2. **Isotonic Regression:**
   ```python
   calibrated_rf = CalibratedClassifierCV(estimator=rf_model, method='isotonic', cv='prefit')
   ```

### 4.2 Calibration Quality Assessment
- **Brier Score:**
  $$\text{BS} = \frac{1}{N} \sum_{i=1}^N (P_i - y_i)^2$$
- **Expected Calibration Error (ECE):**
  Divide predicted probabilities into $M=10$ equal-width bins $B_m$:
  $$\text{ECE} = \sum_{m=1}^M \frac{|B_m|}{N} \left| \text{acc}(B_m) - \text{conf}(B_m) \right|$$

---

## 5. Monte Carlo Uncertainty-Aware Probability Fusion

```python
import numpy as np

def monte_carlo_fusion(
    p_voice: float,
    var_voice: float,
    p_handwriting: float,
    var_handwriting: float,
    n_samples: int = 10000,
    confidence_level: float = 0.95
) -> dict:
    # Handle zero variance edge cases
    var_v = max(var_voice, 1e-4)
    var_h = max(var_handwriting, 1e-4)

    # Inverse variance weights
    w_v = (1.0 / var_v) / ((1.0 / var_v) + (1.0 / var_h))
    w_h = (1.0 / var_h) / ((1.0 / var_v) + (1.0 / var_h))

    # Monte Carlo normal sampling
    samples_v = np.random.normal(loc=p_voice, scale=np.sqrt(var_v), size=n_samples)
    samples_h = np.random.normal(loc=p_handwriting, scale=np.sqrt(var_h), size=n_samples)

    # Clip to valid probability bounds [0, 1]
    samples_v = np.clip(samples_v, 0.0, 1.0)
    samples_h = np.clip(samples_h, 0.0, 1.0)

    # Weighted probability fusion samples
    fused_samples = w_v * samples_v + w_h * samples_h

    # Output metrics
    mean_risk = float(np.mean(fused_samples))
    alpha = (1.0 - confidence_level) / 2.0
    ci_lower = float(np.quantile(fused_samples, alpha))
    ci_upper = float(np.quantile(fused_samples, 1.0 - alpha))
    epistemic_std = float(np.std(fused_samples))

    return {
        "fused_risk_score": round(mean_risk, 4),
        "ci_lower": round(ci_lower, 4),
        "ci_upper": round(ci_upper, 4),
        "uncertainty_std": round(epistemic_std, 4)
    }
```

---

## 6. Model Evaluation Metrics Suite

All model iterations and final validation results must report the following comprehensive metric set:

1. **ROC-AUC:** Area under the Receiver Operating Characteristic curve.
2. **PR-AUC:** Area under the Precision-Recall curve (critical for imbalanced datasets).
3. **Accuracy:** Overall proportion of correct predictions.
4. **Precision:** $\frac{TP}{TP + FP}$
5. **Recall / Sensitivity:** $\frac{TP}{TP + FN}$
6. **Specificity:** $\frac{TN}{TN + FP}$
7. **F1-Score:** Harmonic mean of precision and recall.
8. **Brier Score:** Mean squared error of calibrated probability estimates.
9. **ECE:** Expected Calibration Error across 10 probability bins.
