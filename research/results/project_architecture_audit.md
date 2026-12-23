# Project Architecture Audit Report

**Date:** August 28, 2026  
**Protocol Phase:** Project Infrastructure & Multimodal Application Audit  
**Target Goal:** Smartphone-Based Multimodal Parkinson's Disease Screening Application (Voice + Dynamic Handwriting)

---

## 1. Executive Summary & Core Audit Answers

### Question 1: What is the actual current end-to-end pipeline?
The current codebase consists of an offline research pipeline built in Python:
- **Feature Extraction Modules**: `ml_pipeline/features/kinematic_features.py` (9 dynamic trajectory features) and `ml_pipeline/features/spatial_features.py` (spatial drawing features).
- **Unimodal Experiments**: `scratch/run_all_experiments.py` executing 5-fold `StratifiedGroupKFold` on Oxford Voice (Experiment V1) and PaHaW Dynamic Handwriting (Experiment H1).
- **11-Point H1 Diagnostic Audit**: `scratch/run_h1_audit.py` auditing feature distributions, LOTO cross-validation, single-feature baselines, and hardware isolation.
- **Nested Probability Calibration**: `scratch/run_h1_nested_calibration_audit.py` executing inner 3-fold / outer 5-fold participant-grouped calibration.
- **Multimodal Fusion Simulation**: `scratch/run_multimodal_fusion.py` evaluating equal-weight, nested-weighted, log-odds, and 1,000-rep Monte Carlo probability fusion.

### Question 2: Which datasets are being used for training?
- **Voice Modality**: UCI / Oxford Parkinson's Voice Dataset (`oxford_parkinsons`, 195 samples across 32 subjects).
- **Dynamic Handwriting Modality**: PaHaW Parkinson's Handwriting Dataset (600 observations across 75 subjects).
- **Static Handwriting Baseline**: NewHandPD (528 scanned drawing images across 66 subjects used for spatial feature validation).

### Question 3: Which datasets are being used for validation?
- **Voice Validation**: Replicated acoustic features dataset (`voice_replicated`, 240 samples across 80 subjects) for cross-dataset generalization.
- **Handwriting Validation**: PaHaW Leave-One-Task-Out (LOTO) cross-validation across Tasks 1–8.

### Question 4: Which datasets contain the same participants across modalities, if any?
**NONE.** The Oxford Voice dataset (subjects `S01`...`S42`) and the PaHaW Handwriting dataset (subjects `P_1`...`P_75`) represent completely separate, independent research cohorts collected by different clinical institutions in different countries.

### Question 5: Are voice and handwriting observations actually paired at participant level?
**NO.** Voice and handwriting samples in current public research datasets do **not** belong to the same physical individuals.

### Question 6: Which features are smartphone reproducible?
- **Voice**: All 22 approved acoustic features (`MDVP:Fo`, `Jitter`, `Shimmer`, `HNR`, `RPDE`, `DFA`, `PPE`) derived from microphone audio recordings.
- **Handwriting**: All 9 dynamic kinematic features (`mean_velocity`, `std_velocity`, `max_velocity`, `mean_acceleration`, `std_acceleration`, `normalized_jerk`, `hesitation_pause_ratio`, `peak_tremor_freq_hz`, `tremor_band_power`) derived strictly from touchscreen $(x(t), y(t), t_{\text{ms}})$ trajectories.

### Question 7: Which features are NOT smartphone reproducible?
- Specialized digitizer pen hardware channels: pen pressure $p(t)$, pen azimuth $\phi(t)$, pen altitude $\theta(t)$, pen-tip contact force, and pen-integrated accelerometer/gyroscope signals.

### Question 8: Which models are currently frozen?
- **Frozen Dynamic Handwriting Model (H1)**: `RandomForestClassifier(n_estimators=300, max_depth=8, max_features='sqrt', class_weight='balanced', random_state=42)` trained on PaHaW 9 dynamic features.
- **Frozen Voice Model**: `RandomForestClassifier` trained on Oxford 22 acoustic features.

### Question 9: Which probabilities are frozen?
- **Frozen Output**: `prob_platt_sigmoid_nested` from [`h1_calibration_nested_oof_predictions.csv`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/results/h1_calibration_nested_oof_predictions.csv).

### Question 10: Which results are benchmark-only?
- The ROC-AUC = $1.0000$ performance on PaHaW, the preliminary calibration scores, and the $w_{\text{voice}} = 0.0$ fusion weight are retrospective benchmark research findings. They do **not** represent application deployment code or clinical validity.

### Question 11: What is missing to build a true multimodal smartphone screening system?
1. **Genuinely Paired Multimodal Dataset**: Co-registered voice audio + touchscreen handwriting recorded from the same individuals ($(P_i, \text{Voice}_i, \text{Handwriting}_i)$).
2. **Native Smartphone Application Capture Engine**: Android (`AudioRecord` for voice, `MotionEvent` for touchscreen $(x, y, t)$) or iOS equivalent.
3. **On-Device / Cloud Inference Pipeline**: Feature extraction engine converting raw audio and touch events into model inputs.
4. **Calibrated Multimodal Risk Scoring Layer**: Probabilistic fusion layer mapping individual modality calibrated probabilities into a user-facing **Parkinson's Risk / Screening Score**.

---

## 2. Infrastructure & Codebase Inventory Table

| Component | File / Path | Purpose & Status |
|---|---|---|
| **Kinematic Features** | `ml_pipeline/features/kinematic_features.py` | Computes 9 dynamic $(x, y, t)$ features. **FROZEN & SMARTPHONE READY** |
| **Spatial Features** | `ml_pipeline/features/spatial_features.py` | Computes 2D spatial features from trajectories. **SUPPORTING MATRIX** |
| **Master Experiments** | `scratch/run_all_experiments.py` | Runs 5-fold SGKF across Voice and Handwriting benchmarks. **BENCHMARK ONLY** |
| **H1 Diagnostic Audit** | `scratch/run_h1_audit.py` | 11-point audit verifying feature distributions and task confounding. **COMPLETED** |
| **Nested Calibration** | `scratch/run_h1_calibration.py` | Evaluates inner 3-fold / outer 5-fold nested calibration. **AUTHORITATIVE & FROZEN** |
| **Multimodal Fusion** | `scratch/run_multimodal_fusion.py` | Evaluates 1,000-rep Monte Carlo probability fusion across cohorts. **BENCHMARK FUSION** |
| **Frozen Models** | `models/exp_v1_rf.joblib`, `exp_h1_rf.joblib` | Trained benchmark model artifacts. **FROZEN** |
