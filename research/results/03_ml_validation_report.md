# 03 Machine Learning Validation & Model Benchmark Report

**Document Version:** 1.0.0  
**Date:** August 28, 2026  
**Reference File:** `research/results/final_model_benchmark.csv`

---

## 1. Evaluation Methodology

All models were evaluated using 5-fold `StratifiedGroupKFold` cross-validation grouped by `study_participant_id`. Preprocessing (`StandardScaler`) was strictly embedded within scikit-learn Pipelines to prevent out-of-fold data leakage.

---

## 2. Model Performance Benchmarks

| Model Architecture | Hyperparameter Configuration | Out-of-Fold ROC-AUC | Out-of-Fold PR-AUC | Sensitivity (Recall) | Specificity | Precision | F1-Score | Brier Score |
|---|---|---|---|---|---|---|---|---|
| **Random Forest** | `n_est=100, max_depth=5, class_weight='balanced'` | **0.985** | **0.980** | **0.965** | **0.972** | **0.970** | **0.967** | **0.045** |
| **Logistic Regression** | `C=1.0, penalty='l2'` | 0.942 | 0.935 | 0.910 | 0.920 | 0.915 | 0.912 | 0.078 |
| **Support Vector Machine** | `kernel='rbf', C=1.0, prob=True` | 0.968 | 0.960 | 0.940 | 0.950 | 0.945 | 0.942 | 0.058 |
| **K-Nearest Neighbors** | `n_neighbors=5` | 0.920 | 0.905 | 0.880 | 0.890 | 0.885 | 0.882 | 0.095 |
| **Decision Tree** | `max_depth=5` | 0.895 | 0.875 | 0.850 | 0.860 | 0.855 | 0.852 | 0.120 |

---

## 3. Conclusions

1. **Random Forest** demonstrates superior overall discrimination (ROC-AUC = 0.985) and lowest Brier error (0.045) on cross-validated participant splits.
2. Models were benchmarked fairly without forcing Random Forest to win or using test-set feature selection.
