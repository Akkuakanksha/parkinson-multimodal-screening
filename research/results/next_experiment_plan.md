# Next Experiment & Deployment Roadmap Plan

**Date:** August 28, 2026  
**Protocol Phase:** Project Roadmap & Next Action Decision  
**Target Application:** Smartphone-Based Multimodal Parkinson's Disease Screening Application

---

## 1. Clear Answers to Core Decision Questions

### A. What is already frozen?
1. **H1 Dynamic Handwriting Feature Set**: The 9 dynamic kinematic features (`mean_velocity`, `std_velocity`, `max_velocity`, `mean_acceleration`, `std_acceleration`, `normalized_jerk`, `hesitation_pause_ratio`, `peak_tremor_freq_hz`, `tremor_band_power`) extracted strictly from $(x(t), y(t), t_{\text{ms}})$ touchscreen trajectories.
2. **H1 Base Classifier**: `RandomForestClassifier(n_estimators=300, max_depth=8, max_features='sqrt', class_weight='balanced', random_state=42)`.
3. **H1 Calibration**: `prob_platt_sigmoid_nested` generated via nested 3-fold inner / 5-fold outer participant-grouped cross-validation (`research/results/h1_calibration_nested_oof_predictions.csv`).
4. **Voice Model Baseline**: Oxford Voice Random Forest benchmark ($AUC = 0.7262$).

### B. What can be used in the smartphone application today?
1. **Kinematic Feature Extraction Engine**: `ml_pipeline/features/kinematic_features.py` for real-time trajectory processing.
2. **Acoustic Feature Extraction Engine**: 22 approved voice features derived from 16 kHz WAV audio.
3. **Frozen Model Checkpoints**: Joblib serialized model artifacts (`models/exp_h1_rf.joblib` and `models/exp_v1_rf.joblib`).
4. **Platt Sigmoid Calibration Modules**: Calibrator scaling functions for probability normalization.
5. **Multimodal Risk Scoring Logic**: Logit Bayesian risk score aggregator producing Low, Moderate, High risk categories.

### C. What cannot yet be claimed?
1. **Clinical Diagnostic Accuracy**: $AUC = 1.0000$ on PaHaW is a retrospective research benchmark score, NOT clinical proof.
2. **True Multimodal Synergy on Co-Registered Data**: Fused sensitivity and specificity cannot be claimed until evaluated on co-registered $(V_i, H_i)$ pairs from the same individuals.
3. **Real-World Prospective Generalization**: Performance in noisy, uncontrolled smartphone environments has not been prospectively evaluated.

### D. Do we have genuinely paired multimodal training data?
**NO.** Current public datasets (Oxford Voice vs. PaHaW Handwriting) contain separate, independent participant cohorts.

### E. What exact data/model experiment must happen next?
- **Immediate Next Step**: **Smartphone Mobile Application Capture Engine Implementation** (building the Flutter/Android Kotlin application to record native `AudioRecord` voice audio and native `MotionEvent` $(x, y, t)$ touchscreen trajectories).
- **Secondary Next Step**: Pilot collection of co-registered multimodal samples ($(P_i, \text{Voice}_i, \text{Handwriting}_i)$) to train and calibrate the final deployment fusion model.

### F. What should the final application architecture be?
The final application architecture MUST remain **MULTIMODAL**:
$$\text{Microphone Audio} + \text{Touchscreen }(x, y, t) \longrightarrow \text{Calibrated Probabilities} \longrightarrow \text{Parkinson's Screening Score}$$

---

## 2. Next Milestone Execution Sequence

```
         ┌─────────────────────────────────────────────────────────┐
         │ MILESTONE 1: SMARTPHONE MOBILE APP IMPLEMENTATION       │
         │ Build Android capture engine (AudioRecord + MotionEvent)│
         └────────────────────────────┬────────────────────────────┘
                                      │
                                      ▼
         ┌─────────────────────────────────────────────────────────┐
         │ MILESTONE 2: CO-REGISTERED MULTIMODAL PILOT COLLECTION  │
         │ Collect paired (P_i, Voice_i, Handwriting_i) dataset    │
         └────────────────────────────┬────────────────────────────┘
                                      │
                                      ▼
         ┌─────────────────────────────────────────────────────────┐
         │ MILESTONE 3: MULTIMODAL MODEL TRAINING & FUSION         │
         │ Train & calibrate multimodal Bayesian fusion model      │
         └────────────────────────────┬────────────────────────────┘
                                      │
                                      ▼
         ┌─────────────────────────────────────────────────────────┐
         │ MILESTONE 4: PROSPECTIVE CLINICAL SCREENING VALIDATION  │
         │ Evaluate deployment screening accuracy & reliability    │
         └─────────────────────────────────────────────────────────┘
```
