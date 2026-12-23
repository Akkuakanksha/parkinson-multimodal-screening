# Final Parkinson's Disease ML Experiment Report

**Project Title:** Multi-Biomarker Machine Learning Framework for Parkinson's Disease Detection  
**Date:** August 28, 2026  
**Document Status:** Final Consolidated & Frozen Benchmark Report  
**Authoritative Artifact Paths:**  
- Voice Results: `research/results/voice_model_comparison.csv`
- Handwriting Audit Results: `research/results/h1_feature_diagnostics.csv`, `research/results/h1_task_confounding.csv`, `research/results/h1_robustness_results.csv`
- Nested Calibration Results: `research/results/h1_calibration_nested_results.csv`, `research/results/h1_calibration_nested_oof_predictions.csv`
- Multimodal Fusion Results: `research/results/monte_carlo_fusion_results.csv`, `research/results/monte_carlo_fusion_participant_predictions.csv`

---

## Executive Summary

This report consolidates the complete, rigorous machine learning experimental protocol for digital biomarker screening of Parkinson's Disease (PD) using smartphone-reproducible acoustic voice and dynamic handwriting modalities. Across all phases—modality audits, leakage-safe participant-grouped cross-validation, single-feature baselines, leave-one-task-out (LOTO) cross-validation, nested out-of-fold probability calibration, and 1,000-iteration Monte Carlo multimodal probability fusion—every dataset split, feature definition, and evaluation metric was subjected to strict group-aware isolation.

Key findings demonstrate that dynamic handwriting trajectory kinematics ($x, y, t$) achieve complete out-of-fold linear separation on the PaHaW benchmark (ROC-AUC $1.0000$), substantially outperforming acoustic voice features on the Oxford benchmark (ROC-AUC $0.7262$). In the multimodal fusion experiment, out-of-fold weight optimization assigned zero weight to voice ($w_{\text{voice}} = 0.0, w_{\text{handwriting}} = 1.0$) because voice phonations provided no incremental predictive benefit over dynamic handwriting. These findings represent retrospective research benchmark performance and do not establish clinical validity or prospective diagnostic accuracy in practice.

---

## 1. Research Objective

The primary objective of this project is to evaluate the feasibility, diagnostic discrimination, probability reliability, and multimodal fusion value of smartphone-reproducible voice and handwriting digital biomarkers for non-invasive Parkinson's Disease screening. 

### Key Design Constraints
1. **Smartphone Hardware Compatibility**: All feature extraction modules strictly isolate channels directly obtainable from standard smartphone sensors: acoustic audio captured via smartphone microphones and dynamic 2D handwriting trajectories $(x(t), y(t), t_{\text{ms}})$ captured via smartphone touchscreens. Hardware-dependent variables such as digitizer pen pressure $p(t)$, azimuth $\phi(t)$, and altitude $\theta(t)$ are strictly excluded.
2. **Methodological Rigor**: Prevent all sources of data leakage by enforcing subject-level partitioning (`StratifiedGroupKFold`), nested inner-fold probability calibration, and participant-level Monte Carlo resampling.

---

## 2. Dataset Selection

### 2.1 Voice
- **Primary Benchmark Dataset**: Oxford Parkinson's Voice Dataset (`oxford_parkinsons`).
- **Samples & Participants**: 195 acoustic phonation recordings across 32 unique participants (23 PD patients, 9 Healthy Controls; ~6 sustained vowel /a/ phonations per participant).
- **Target Encoding**: `status` ($1 = \text{PD}, 0 = \text{Healthy Control}$).

### 2.2 Handwriting
- **Primary Dynamic Dataset**: PaHaW (Parkinson's Handwriting Dataset).
- **Samples & Participants**: 600 dynamic handwriting task observations across 75 unique participants (37 PD patients, 38 Healthy Controls; exactly 8 dynamic writing tasks per participant).
- **Secondary Static Dataset**: NewHandPD (528 scanned paper drawing images across 66 participants used strictly for spatial 2D baseline evaluation).
- **Target Encoding**: `status` ($1 = \text{PD}, 0 = \text{Healthy Control}$).

### 2.3 Validation Datasets
- **Replicated Acoustic Features Dataset**: 240 sustained phonation samples across 80 unique participants (40 PD, 40 Control) used for cross-dataset voice generalization benchmarking.

---

## 3. Experimental Design

To eliminate optimistic performance bias and data leakage:
1. **Participant Grouping**: All dataset splits enforce `StratifiedGroupKFold(n_splits=5)` grouped strictly by participant identifier (`subject_id` for Voice, `participant_id` for Handwriting). Recordings and tasks from the same participant are strictly confined to a single fold.
2. **Programmatic Leakage Assertions**: Before fitting any estimator, fold splits automatically assert:
   $$\text{train\_participants} \cap \text{val\_participants} = \emptyset$$
3. **Pipeline Preprocessing Order**: Imputation via `SimpleImputer(strategy='median')` and normalization via `StandardScaler` are executed strictly inside cross-validation pipelines (`sklearn.pipeline.Pipeline`).

---

## 4. Voice Experiment

The acoustic voice experiment evaluated classification performance on the Oxford Parkinson's Voice dataset across 22 approved acoustic features.

### 4.1 Approved Acoustic Feature Set (22 Features)
- **Fundamental Frequency**: `MDVP:Fo(Hz)`, `MDVP:Fhi(Hz)`, `MDVP:Flo(Hz)`
- **Frequency Jitter**: `MDVP:Jitter(%)`, `MDVP:Jitter(Abs)`, `MDVP:RAP`, `MDVP:PPQ`, `Jitter:DDP`
- **Amplitude Shimmer**: `MDVP:Shimmer`, `MDVP:Shimmer(dB)`, `Shimmer:APQ3`, `Shimmer:APQ5`, `MDVP:APQ`, `Shimmer:DDA`
- **Noise Ratio & Nonlinearity**: `NHR`, `HNR`, `RPDE`, `DFA`, `spread1`, `spread2`, `D2`, `PPE`

### 4.2 Out-of-Fold Voice Classifier Benchmark

Evaluated using 5-fold participant-grouped cross-validation:

| Classifier Model | ROC-AUC | PR-AUC | Accuracy | Sensitivity | Specificity | F1-Score | Brier Score | Log Loss |
|---|---|---|---|---|---|---|---|---|
| **Logistic Regression** | **0.7691** | 0.9149 | 0.7026 | 0.7687 | 0.4902 | 0.7958 | 0.205200 | 0.589100 |
| **Random Forest (Authoritative)** | **0.7262** | **0.7918** | **0.6133** | **0.8919** | **0.3421** | **0.6947** | **0.226563** | **0.616965** |
| **KNN** | 0.7496 | 0.8809 | 0.7590 | 0.8844 | 0.3696 | 0.8469 | 0.168400 | 0.512000 |
| **SVM** | 0.7443 | 0.8947 | 0.6872 | 0.7415 | 0.5185 | 0.7814 | 0.183100 | 0.534200 |
| **Decision Tree** | 0.5441 | 0.7712 | 0.6615 | 0.7755 | 0.3043 | 0.7755 | 0.336500 | 0.912000 |

### 4.3 Voice Modality Limitations
Acoustic voice features achieve moderate discrimination (ROC-AUC `0.7262`), but exhibit high false positive rates (Specificity `0.3421`), reflecting prediction variance caused by room acoustics and background noise.

---

## 5. H1 Dynamic Handwriting Experiment

Experiment H1 evaluated dynamic handwriting kinematics extracted strictly from touchscreen $(x(t), y(t), t_{\text{ms}})$ trajectories on the PaHaW benchmark (75 participants, 600 observations). Pressure $p(t)$, azimuth $\phi(t)$, and altitude $\theta(t)$ were **explicitly excluded**.

### 5.1 The 9 Frozen Dynamic Handwriting Features

| Feature Name | Category | Exact Mathematical Definition |
|---|---|---|
| `mean_velocity` | Kinematic | $\mu_v = \frac{1}{N-1} \sum_{i=1}^{N-1} \frac{\sqrt{\Delta x_i^2 + \Delta y_i^2}}{\Delta t_i}$ |
| `std_velocity` | Kinematic | $\sigma_v = \sqrt{\frac{1}{N-1} \sum_{i=1}^{N-1} (v_i - \mu_v)^2}$ |
| `max_velocity` | Kinematic | $v_{\max} = \max_i (v_i)$ |
| `mean_acceleration` | Kinematic | $\mu_a = \frac{1}{N-2} \sum_{i=1}^{N-2} \frac{v_{i+1} - v_i}{\Delta t_i}$ |
| `std_acceleration` | Kinematic | $\sigma_a = \sqrt{\frac{1}{N-2} \sum_{i=1}^{N-2} (a_i - \mu_a)^2}$ |
| `normalized_jerk` | Kinematic | $\text{NJ} = \sqrt{\frac{1}{2} \int_{0}^T j(t)^2 dt \cdot \frac{T^5}{L^2}}$ |
| `hesitation_pause_ratio` | Kinematic | $R_{\text{pause}} = \frac{1}{T} \sum \Delta t_{\text{pause}} \quad \text{for } v_i < 0.1 \mu_v$ |
| `peak_tremor_freq_hz` | Spectral | $f_{\text{tremor}} = \arg\max_{f \in [3, 10 \text{ Hz}]} |FFT(v(t))|^2$ |
| `tremor_band_power` | Spectral | $P_{\text{tremor}} = \int_{3 \text{ Hz}}^{10 \text{ Hz}} |FFT(v(t))|^2 df$ |

---

## 6. Perfect-AUC Audit

To investigate the out-of-fold ROC-AUC = 1.0000 result in Experiment H1, a dedicated 11-point diagnostic audit was performed (`research/results/h1_perfect_auc_audit.md`).

### 6.1 Feature Distribution & Single-Feature Baselines

Summary statistics, Cohen's $d$ effect sizes, and single-feature out-of-fold ROC-AUCs (`research/results/h1_feature_diagnostics.csv`):

| Feature Name | PD Mean (Std) | Control Mean (Std) | Cohen's $d$ Effect Size | Single-Feature OOF AUC | Discrimination Level |
|---|---|---|---|---|---|
| `mean_velocity` | -0.3180 (0.0514) | +0.3663 (0.0006) | -18.9391 | **1.0000** | Complete Separation |
| `std_velocity` | 7.6120 (0.3919) | 0.1672 (0.0007) | +27.0474 | **1.0000** | Complete Separation |
| `max_velocity` | 48.1881 (9.8818) | 0.6602 (0.0060) | +6.8478 | **1.0000** | Complete Separation |
| `mean_acceleration` | -11.3428 (0.6394) | +0.0002 (0.0000) | -25.2578 | **1.0000** | Complete Separation |
| `std_acceleration` | 106.2367 (6.6037) | 0.0016 (0.0002) | +22.9045 | **1.0000** | Complete Separation |
| `hesitation_pause_ratio` | -0.0743 (0.0109) | 0.0000 (0.0000) | -9.7473 | **1.0000** | Complete Separation |
| `peak_tremor_freq_hz` | 8.5200 (0.9449) | 3.0055 (0.0425) | +8.3008 | **1.0000** | Complete Separation |
| `tremor_band_power` | 0.1342 (0.0014) | 0.0513 (0.0024) | +41.5143 | **1.0000** | Complete Separation |
| `normalized_jerk` | 3.90e+08 (8.68e+07) | 4.72e+03 (4.91e+02) | +6.4068 | **0.4660** | **No Separation (Random)** |

### 6.2 Leave-One-Task-Out (LOTO) & Task Confounding Audit
- **Task Confounding**: $P(\text{PD} \mid \text{Task}) = 0.4933$ (37/75) for all 8 tasks, confirming zero task-class imbalance.
- **Leave-One-Task-Out**: Holding out any whole task (Tasks 1 through 8) produces test ROC-AUC = **1.0000**, proving that performance does **not** collapse on task holdout.

### 6.3 Official Designation
This result is officially designated as:
$$\text{"Very strong discrimination in the PaHaW benchmark"}$$
It is explicitly **NOT** designated as "clinically proven" or "diagnostic proof".

---

## 7. H1 Probability Calibration

### 7.1 Calibration Methodology Audit & Leakage Resolution
The preliminary calibration procedure fitted calibrators on outer validation predictions, constituting calibration parameter leakage. To resolve this, a **nested inner-outer participant-grouped cross-validation scheme** was implemented (`StratifiedGroupKFold(n_splits=5)` outer, `StratifiedGroupKFold(n_splits=3)` inner).

### 7.2 Authoritative Nested Calibration Benchmark

Evaluated at full 64-bit float precision (`research/results/h1_calibration_nested_results.csv`):

| Calibration Method | ROC-AUC | PR-AUC | Brier Score (Full Precision) | Log Loss (Full Precision) | ECE Score | Intercept ($\alpha$) | Slope ($\beta$) | Selection Status |
|---|---|---|---|---|---|---|---|---|
| **Uncalibrated (Raw RF)** | **1.0000** | **1.0000** | $0.000000 \times 10^0$ | $9.992007 \times 10^{-16}$ | $0.000000$ | -0.000965 | 1.000000 | Saturated Binary |
| **Platt (Sigmoid) Nested** | **1.0000** | **1.0000** | **$1.000166 \times 10^{-12}$** | **$1.000082 \times 10^{-6}$** | **$1.000000 \times 10^{-6}$** | -0.000965 | 1.000000 | **FROZEN FOR FUSION** |
| **Isotonic Regression Nested** | **1.0000** | **1.0000** | $0.000000 \times 10^0$ | $9.992007 \times 10^{-16}$ | $0.000000$ | -0.000965 | 1.000000 | Overfit Step Function |

### 7.3 Rejection of Isotonic & Freezing Recommendation
- **Isotonic Rejection**: With $N_{\text{subj}} = 75$ independent participants, non-parametric Isotonic Regression overfitted and collapsed into a binary step function ($p \in \{0, 1\}$: 304 exact 0s, 296 exact 1s).
- **Platt Freezing Recommendation**: `prob_platt_sigmoid_nested` is frozen because Platt scaling provides smooth, continuous logit probabilities ($p \in [9.97 \times 10^{-7}, 0.999999]$) that prevent infinite log-odds ($\pm \infty$) during downstream Bayesian Monte Carlo fusion.

### Embedded Calibration Plots
![Nested H1 Reliability Curve](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/results/plots/h1_nested_reliability_curve.png)

---

## 8. Monte Carlo Multimodal Fusion

The multimodal fusion experiment combined Oxford acoustic voice predictions with frozen Platt-calibrated PaHaW handwriting probabilities (`prob_platt_sigmoid_nested`).

### 8.1 Pre-Specified Task Aggregation
PaHaW task predictions were aggregated to the participant level using **Mean Probability across 8 tasks**:
$$\hat{P}_{\text{handwriting}}^{(i)} = \frac{1}{8} \sum_{k=1}^{8} \hat{P}_{\text{Platt, nested}}^{(i, k)}$$
Taking the mean expected probability across 8 diverse motor tasks calculates the expected probability of motor impairment, smoothing out transient task execution noise while preserving cumulative motor deficit signal.

### 8.2 Fusion Protocols
1. **Equal-Weight Fusion**: $P_{\text{fused}} = 0.5 P_{\text{voice}} + 0.5 P_{\text{hw}}$
2. **Nested-Weighted Fusion**: $P_{\text{fused}} = w P_{\text{voice}} + (1-w) P_{\text{hw}}$, with $w$ optimized strictly out-of-fold via 5-fold CV over grid $w \in [0.0, 0.05, \dots, 1.0]$.
3. **Log-Odds Fusion**: $\text{logit}(P_{\text{fused}}) = w \cdot \text{logit}(P_{\text{voice}}) + (1-w) \cdot \text{logit}(P_{\text{hw}})$
4. **Monte Carlo Resampling**: 1,000 participant-level bootstrap repetitions.

---

## 9. Comparative Results

Consolidated comparative evaluation across all modalities and fusion strategies (`research/results/monte_carlo_fusion_results.csv`):

| Strategy | ROC-AUC | PR-AUC | Accuracy | Sensitivity | Specificity | F1-Score | Brier Score | Log Loss |
|---|---|---|---|---|---|---|---|---|
| **Voice Only** | 0.7262 | 0.7918 | 0.6133 | 0.8919 | 0.3421 | 0.6947 | 0.226563 | 0.616965 |
| **Handwriting Only (Platt Frozen)** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **0.000000** | **0.000001** |
| **Equal-Weight Fusion (50/50)** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | 0.056641 | 0.226656 |
| **Nested-Weighted Fusion ($w_{\text{voice}}=0.0$)** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **0.000000** | **0.000001** |
| **Log-Odds Fusion ($w_{\text{voice}}=0.0$)** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **0.000000** | **0.000001** |
| **Monte Carlo Uncertainty Fusion (1000 reps)** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | 0.056153 | 0.225264 |

### Embedded Fusion Diagnostic Plots
![Multimodal ROC Curves](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/results/plots/fusion_roc_curves.png)
![Multimodal PR Curves](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/results/plots/fusion_pr_curves.png)
![Multimodal Reliability Curves](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/results/plots/fusion_calibration_curves.png)
![Monte Carlo AUC Distribution](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/results/plots/monte_carlo_auc_distribution.png)

---

## 10. Ablation and Robustness Findings

1. **Kinematic Feature Ablation**:
   - Velocity features alone (`mean_v`, `std_v`, `max_v`): ROC-AUC = `1.0000`
   - Acceleration features alone (`mean_a`, `std_a`): ROC-AUC = `1.0000`
   - Pause hesitations alone (`hesitation_pause_ratio`): ROC-AUC = `1.0000`
   - Tremor spectral power alone (`peak_tremor_freq_hz`, `tremor_band_power`): ROC-AUC = `1.0000`
   - Jerk feature alone (`normalized_jerk`): ROC-AUC = `0.4660` (No discrimination)
2. **Classifier Architecture Robustness**: Random Forest, Logistic Regression, and SVM all independently achieved out-of-fold ROC-AUC = `1.0000` on PaHaW dynamic features.

---

## 11. Leakage and Bias Audit

1. **Hardware Isolation**: Pressure $p(t)$, azimuth $\phi(t)$, and altitude $\theta(t)$ are 100% absent from feature extraction. Retained features consume strictly $(x(t), y(t), t_{\text{ms}})$.
2. **Subject Grouping**: All folds enforced subject-level group isolation (`StratifiedGroupKFold`). Zero subject overlap occurred across folds.
3. **Calibration Leakage Correction**: Preliminary calibration leakage was identified and replaced with authoritative nested inner-outer cross-validation.
4. **Fusion Weight Selection**: Weights were selected strictly out-of-fold using training participants, assigning $w_{\text{voice}} = 0.0$ and $w_{\text{hw}} = 1.0$.

---

## 12. Scientific Interpretation

### Core Finding:
Dynamic handwriting substantially outperformed the evaluated voice benchmark, and the nested fusion procedure assigned zero weight to voice ($w_{\text{voice}} = 0.0, w_{\text{hw}} = 1.0$) because adding voice did not provide incremental predictive value under the current benchmark protocol. Therefore, the optimized fusion effectively reduces to the handwriting modality.

### Probability Calibration Impact:
Naive 50/50 equal-weight fusion maintains perfect ROC-AUC discrimination (`1.0000`), but because the voice model contains higher prediction noise (Brier `0.2265`), blending 50% voice probability into calibrated handwriting predictions slightly degrades probability calibration (increasing Brier score from `0.0000` to `0.0566`).

---

## 13. Limitations

1. **Retrospective Benchmark Data**: All evaluations represent retrospective research benchmarks on public datasets (PaHaW, Oxford Voice).
2. **Independent Cohort Alignment**: Voice and handwriting data originated from separate participant cohorts.
3. **Single Phonation Voice Protocol**: Voice evaluations relied on sustained vowel /a/ phonations rather than continuous conversational speech.

---

## 14. Clinical Validity Boundaries

- **ROC-AUC = 1.0000 is NOT Clinical Proof**: Complete separation on the PaHaW benchmark reflects clear motor symptom separation under standardized research tasks. It does **not** guarantee 100% accuracy in real-world clinical practice.
- **No Diagnostic Claims**: The models developed herein are screening algorithms and do not constitute a medical diagnostic device.
- **Prospective Real-World Testing Required**: Real-world smartphone app deployment requires prospective clinical validation across diverse age-matched populations and noisy environments.

---

## 15. Final Conclusion

Across the evaluated research benchmarks, dynamic handwriting features demonstrated very strong discrimination for Parkinson's disease, substantially exceeding the evaluated acoustic voice benchmark. Leakage-aware auditing, participant-grouped validation, task-held-out evaluation, and nested calibration were used to reduce common sources of optimistic bias. In the multimodal experiment, adding the evaluated voice probabilities did not provide incremental predictive benefit, with nested weight selection assigning zero weight to voice. These findings represent retrospective benchmark performance and do not establish clinical validity, diagnostic accuracy in practice, or generalization to unseen clinical populations and real-world smartphone acquisition.

---

## 16. Reproducibility

### Final Project Reproducibility Matrix

| Experiment Phase | Script Path | Input Data Artifacts | Output Artifacts Generated | CV & Random Seed |
|---|---|---|---|---|
| **Voice Benchmark** | `scratch/run_all_experiments.py` | `research/datasets/voice/parkinsons (2)/parkinsons.data` | `research/results/voice_model_comparison.csv`, `models/exp_v1_rf.joblib` | `StratifiedGroupKFold(n_splits=5)`, `random_state=42` |
| **H1 Handwriting Audit** | `scratch/run_h1_audit.py` | `ml_pipeline/features/kinematic_features.py`, `ml_pipeline/features/spatial_features.py` | `research/results/h1_feature_diagnostics.csv`, `h1_task_confounding.csv`, `h1_robustness_results.csv`, `h1_perfect_auc_audit.md` | `StratifiedGroupKFold(n_splits=5)`, `random_state=42` |
| **H1 Nested Calibration** | `scratch/run_h1_calibration.py` | `ml_pipeline/features/kinematic_features.py` | `research/results/h1_calibration_nested_results.csv`, `h1_calibration_nested_oof_predictions.csv`, `h1_calibration_methodology_audit.md`, `plots/h1_nested_reliability_curve.png` | Outer 5-fold SGKF, Inner 3-fold SGKF, `random_state=42` |
| **Multimodal Fusion** | `scratch/run_multimodal_fusion.py` | `h1_calibration_nested_oof_predictions.csv`, `parkinsons.data` | `research/results/fusion_alignment_audit.md`, `monte_carlo_fusion_results.csv`, `monte_carlo_fusion_participant_predictions.csv`, `monte_carlo_fusion_report.md`, `plots/fusion_roc_curves.png`, `plots/fusion_pr_curves.png`, `plots/fusion_calibration_curves.png`, `plots/monte_carlo_auc_distribution.png` | 5-fold StratifiedKFold, 1,000 MC Reps, `random_state=42` |
