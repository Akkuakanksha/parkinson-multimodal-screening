# PROSPECTIVE COLLECTION PROTOCOL SPECIFICATION

**Protocol Identifier:** `PROTOCOL-SUPERVISED-PILOT-v2.0-FROZEN`  
**Study Mode:** `SUPERVISED_PILOT`  
**Target Sample Size:** $N=100$ Real Participants  

---

## 1. Study Objectives & Design
* **Design:** Prospective, observational, blinded multi-modal screening study.
* **Primary Objective:** Evaluate prospective ROC-AUC and incremental diagnostic value ($\Delta \text{AUC}$) of frozen multimodal Monte Carlo fusion (`mc_fusion_v1.0`) relative to single-modality screening on smartphone hardware.
* **Target Sample Size:** $N=100$ participants enrolled prospectively.
* **Blinding Protocol:** Double-blinded server release barrier (`assessment_locked = TRUE`).

---

## 2. Frozen Specifications
1. **Voice Feature Specification:** `oxford_22_v2.0` (22 acoustic features).
2. **Handwriting Specification:** Touchscreen $x(t), y(t), timestamp$ dynamic kinematics only. Pressure/stylus hardware variables excluded.
3. **Voice Classifier:** `exp_v1_rf_v2.0` (Random Forest, seed=42).
4. **Handwriting Classifier:** `exp_h1_rf_v2.0` (Random Forest, seed=42).
5. **Calibration:** `platt_v1.0` (Platt sigmoid logit calibration).
6. **Fusion Engine:** `mc_fusion_v1.0` (Logit-normal Monte Carlo uncertainty sampling, seed=42).
