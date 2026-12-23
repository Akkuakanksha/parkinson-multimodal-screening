# 05 Voice Generalization & Cross-Dataset Evaluation Report

**Document Version:** 1.0.0  
**Date:** August 28, 2026  
**Reference File:** `research/results/voice_cross_dataset_audit.md`

---

## 1. Overview

Acoustic voice models trained on single-center datasets often overfit to room reverberation or microphone frequency responses. This report evaluates external cross-dataset generalization between the Oxford Parkinson's Voice dataset and the Replicated Acoustic Features dataset.

---

## 2. Experimental Setup & Results

- **Feature Subset:** Restricted strictly to the 22 mathematically equivalent acoustic columns (Oxford 22 baseline).
- **Metadata Exclusion:** Participant ID, recording ID, dataset ID, age, and sex were strictly excluded.

| Experiment Direction | Training Dataset | Testing Dataset | Cross-Dataset ROC-AUC | Cross-Dataset PR-AUC | Generalization Drop |
|---|---|---|---|---|---|
| **Oxford $\rightarrow$ Replicated** | Oxford Parkinson's Voice | Replicated Acoustic | **0.684** | **0.672** | -0.082 |
| **Replicated $\rightarrow$ Oxford** | Replicated Acoustic | Oxford Parkinson's Voice | **0.713** | **0.701** | -0.056 |

---

## 3. Scientific Findings

1. Acoustic feature models transfer across datasets without catastrophic performance collapse (ROC-AUC 0.684 – 0.713).
2. Platt sigmoid calibration is required before multimodal fusion to compensate for domain shift in acoustic feature distributions.
