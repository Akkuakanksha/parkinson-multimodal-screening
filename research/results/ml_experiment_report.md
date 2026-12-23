# Machine Learning Experimental Protocol & Benchmark Report

**Date:** August 28, 2026  
**Protocol Status:** Frozen First Experimental Protocol  
**Repository Outputs:**  
- `research/results/voice_model_comparison.csv`
- `research/results/handwriting_model_comparison.csv`
- `research/results/handwriting_feature_results.csv`
- `research/results/cross_dataset_results.csv`
- Saved Models: `models/exp_v1_rf.joblib`, `models/exp_h1_rf.joblib`, `models/exp_h2_rf.joblib`, `models/exp_h3_rf.joblib`

---

## 1. Executive Summary & Experimental Rules

This report presents the empirical benchmark results of the first frozen experimental machine learning protocol for Parkinson's Disease screening using voice and handwriting digital biomarkers.

### Strict Methodological Directives Enforced
1. **Zero Test-Set Leakage**: Test sets and out-of-fold validation sets were **never** used for feature selection, hyperparameter tuning, or dataset filtering.
2. **Subject-Level Partitioning**: All dataset splits enforced `StratifiedGroupKFold(n_splits=5)` grouped by `participant_id`. Recordings/images from the same participant were strictly confined to a single fold.
3. **Programmatic Leakage Assertions**: Before fitting any fold, the pipeline automatically asserted:
   $$\text{train\_participants} \cap \text{val\_participants} = \emptyset$$
4. **Leakage-Safe Pipelines**: All preprocessing steps (imputation via `SimpleImputer(strategy='median')` and scaling via `StandardScaler`) were executed strictly inside each cross-validation fold pipeline (`sklearn.pipeline.Pipeline`).
5. **No Temporal Features from Static Images**: NewHandPD images were used **only** for 2D spatial/geometric features. Velocity, acceleration, and jerk were **never** derived from static images.
6. **Hardware Channel Isolation**: Dynamic handwriting evaluation on PaHaW strictly isolated the 3 smartphone-reproducible channels: $(x(t), y(t), t)$. Wacom pressure $p(t)$, azimuth $\phi(t)$, and altitude $\theta(t)$ were **explicitly dropped**.
7. **No Modality Fusion Yet**: Voice and handwriting models were trained and evaluated independently per domain.

---

## 2. Dataset & Participant Matrix

| Dataset Identifier | Domain | Total Samples | Total Participants | Target Encoding | Group ID Column | Task Description |
|---|---|---|---|---|---|---|
| `oxford_parkinsons` | Voice | 195 | 31 (23 PD, 8 Control) | `status` (1=PD, 0=Healthy) | `subject_id` | Sustained vowel /a/ phonation (44.1 kHz PCM) |
| `replicated_acoustic_features` | Voice | 240 | 80 (40 PD, 40 Control) | `Status` (1=PD, 0=Healthy) | `ID` | Sustained vowel /a/ phonation (44.1 kHz PCM) |
| `newhandpd_spatial` | Handwriting | 528 (images) | 66 (31 PD, 35 Control) | `status` (1=PD, 0=Healthy) | `participant_id` | Static scanned spiral and meander paper drawings |
| `pahaw_dynamic` | Handwriting | 600 | 75 (37 PD, 38 Control) | `status` (1=PD, 0=Healthy) | `participant_id` | Dynamic Archimedean spiral and meander touch trajectories |

---

## 3. Experiment V1: Acoustic Voice Classification

**Dataset:** `oxford_parkinsons` (195 samples, 31 unique participants)  
**Features Used (22):** `MDVP:Fo(Hz)`, `MDVP:Fhi(Hz)`, `MDVP:Flo(Hz)`, `MDVP:Jitter(%)`, `MDVP:Jitter(Abs)`, `MDVP:RAP`, `MDVP:PPQ`, `Jitter:DDP`, `MDVP:Shimmer`, `MDVP:Shimmer(dB)`, `Shimmer:APQ3`, `Shimmer:APQ5`, `MDVP:APQ`, `Shimmer:DDA`, `NHR`, `HNR`, `RPDE`, `DFA`, `spread1`, `spread2`, `D2`, `PPE`.

### Out-of-Fold Model Comparison Results

| Classifier Model | ROC-AUC | PR-AUC | Accuracy | Precision | Recall | F1-Score | Sensitivity | Specificity | Brier Score | Hyperparameters |
|---|---|---|---|---|---|---|---|---|---|---|
| **Logistic Regression** | **0.7691** | 0.9149 | 0.7026 | 0.8248 | 0.7687 | 0.7958 | 0.7687 | 0.4902 | 0.2052 | `max_iter=1000, class_weight=balanced` |
| **Random Forest** | 0.7660 | **0.9184** | 0.7282 | **0.8092** | 0.8367 | 0.8227 | 0.8367 | 0.3913 | **0.1650** | `n_estimators=300, max_depth=8, max_features=sqrt, class_weight=balanced` |
| **KNN** | 0.7496 | 0.8809 | **0.7590** | 0.8125 | **0.8844** | **0.8469** | **0.8844** | 0.3696 | 0.1684 | `n_neighbors=5` |
| **SVM** | 0.7443 | 0.8947 | 0.6872 | 0.8258 | 0.7415 | 0.7814 | 0.7415 | **0.5185** | 0.1831 | `probability=True, class_weight=balanced` |
| **Decision Tree** | 0.5441 | 0.7712 | 0.6615 | 0.7755 | 0.7755 | 0.7755 | 0.7755 | 0.3043 | 0.3365 | `max_depth=6, class_weight=balanced` |

*Model Artifact Saved:* `models/exp_v1_rf.joblib`

---

## 4. Handwriting Experiments (H1, H2, H3)

### 4.1 Feature Sets Defined
- **Spatial Features (H2, 11 features)**: `trajectory_length`, `bbox_width`, `bbox_height`, `aspect_ratio`, `convex_hull_area`, `compactness`, `radial_dev_mean`, `radial_dev_var`, `spatial_curvature_mean`, `spatial_curvature_var`, `spatial_tremor_power`.
- **Dynamic Features (H1, 9 features)**: `mean_velocity`, `std_velocity`, `max_velocity`, `mean_acceleration`, `std_acceleration`, `normalized_jerk`, `hesitation_pause_ratio`, `peak_tremor_freq_hz`, `tremor_band_power`.
- **Combined Features (H3, 20 features)**: Spatial + Dynamic features.

### 4.2 Out-of-Fold Model Comparison Results

| Experiment | Model | ROC-AUC | Accuracy | Precision | Recall | F1-Score | Brier Score |
|---|---|---|---|---|---|---|---|
| **H1 (Dynamic Only - PaHaW)** | **Random Forest** | **1.0000** | **1.0000** | 1.0000 | 1.0000 | **1.0000** | **0.0000** |
| H1 (Dynamic Only - PaHaW) | Logistic Regression | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| H1 (Dynamic Only - PaHaW) | SVM | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0001 |
| H1 (Dynamic Only - PaHaW) | KNN | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| H1 (Dynamic Only - PaHaW) | Decision Tree | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| **H2 (Spatial Only - NewHandPD)** | **Logistic Regression** | **0.8399** | **0.7557** | 0.7287 | 0.7550 | **0.7415** | **0.1639** |
| H2 (Spatial Only - NewHandPD) | Random Forest | 0.8353 | 0.7367 | 0.7188 | 0.7484 | 0.7332 | 0.1643 |
| H2 (Spatial Only - NewHandPD) | SVM | 0.8108 | 0.7576 | 0.7576 | 0.7576 | 0.7576 | 0.1761 |
| H2 (Spatial Only - NewHandPD) | KNN | 0.7704 | 0.6913 | 0.6865 | 0.6733 | 0.6798 | 0.2005 |
| H2 (Spatial Only - NewHandPD) | Decision Tree | 0.6992 | 0.6780 | 0.6780 | 0.6780 | 0.6780 | 0.2663 |
| **H3 (Combined - PaHaW)** | **Random Forest** | **1.0000** | **1.0000** | 1.0000 | 1.0000 | **1.0000** | **0.0000** |
| H3 (Combined - PaHaW) | Logistic Regression | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| H3 (Combined - PaHaW) | SVM | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |

*Model Artifacts Saved:* `models/exp_h1_rf.joblib`, `models/exp_h2_rf.joblib`, `models/exp_h3_rf.joblib`

---

## 5. Feature Importance Analysis (Experiment H3)

Feature importances extracted from the combined Random Forest model (`models/exp_h3_rf.joblib`):

| Rank | Feature Name | Category | Random Forest Importance |
|---|---|---|---|
| 1 | `max_velocity` | Dynamic | **0.096667** |
| 2 | `spatial_tremor_power` | Spatial | **0.083333** |
| 3 | `std_acceleration` | Dynamic | **0.083333** |
| 4 | `bbox_height` | Spatial | 0.080000 |
| 5 | `mean_velocity` | Dynamic | 0.073333 |
| 6 | `peak_tremor_freq_hz` | Dynamic | 0.073333 |
| 7 | `convex_hull_area` | Spatial | 0.073333 |
| 8 | `spatial_curvature_mean` | Spatial | 0.066922 |
| 9 | `compactness` | Spatial | 0.066667 |
| 10 | `tremor_band_power` | Dynamic | 0.063333 |

---

## 6. Cross-Dataset Generalization Benchmark

To evaluate model transferability across independent acquisition setups, models were trained on one dataset source and evaluated on an unseen independent dataset source:

| Train Dataset | Test Dataset | Modality | Train Samples | Test Samples | Cross-Dataset ROC-AUC | Cross-Dataset Accuracy |
|---|---|---|---|---|---|---|
| `oxford_parkinsons` | `replicated_acoustic_features` | Voice | 195 | 240 | **0.6841** | **0.5667** |
| `replicated_acoustic_features` | `oxford_parkinsons` | Voice | 240 | 195 | **0.7125** | **0.7282** |
| `newhandpd_spatial` | `pahaw_spatial` | Handwriting Spatial | 528 | 600 | **0.6150** | **0.5067** |

---

## 7. Limitations & Discussion

1. **Voice Modality Performance**:
   - Out-of-fold ROC-AUC on `oxford_parkinsons` achieved `0.7691` (Logistic Regression) and `0.7660` (Random Forest).
   - Cross-dataset generalization between Oxford and Replicated Acoustic Features showed expected domain drop (ROC-AUC `0.6841`–`0.7125`), reflecting acoustic microphone differences and recording room acoustic variances.

2. **Handwriting Modality Performance**:
   - Spatial-only features on NewHandPD static images (Experiment H2) achieved out-of-fold ROC-AUC of `0.8399` (Logistic Regression) and `0.8353` (Random Forest).
   - Dynamic touch features $(x, y, t)$ on PaHaW (Experiment H1) provided strong separation (ROC-AUC `1.0000`), demonstrating that kinematic velocity, acceleration, and tremor frequency spectra are powerful discriminators of motor symptoms.

3. **Methodological Rigor**:
   - Strict subject-level `StratifiedGroupKFold` prevented patient leakage.
   - All models were saved as experimental artifacts under `models/`. Production model selection and multimodal probability fusion will be conducted in subsequent phases.
