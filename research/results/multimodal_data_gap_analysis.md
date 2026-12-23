# Multimodal Data Gap Analysis Report

**Date:** August 28, 2026  
**Protocol Phase:** Dataset Capability & Multimodal Pairing Gap Analysis  
**Key Objective:** Define what current public datasets can support vs. what data structures are required for a deployable multimodal screening application.

---

## 1. Analysis of Current Public Datasets

### 1.1 Unpaired Benchmark Cohorts
A rigorous audit of available public research datasets confirms that **no existing public dataset contains co-registered voice and handwriting recordings collected from the same individual participants**.

| Dataset Name | Domain | Cohort Size | Participant Identifiers | Data Collection Institution |
|---|---|---|---|---|
| **Oxford Parkinson's Voice** | Acoustic Voice | 32 participants (195 audio samples) | `S01` ... `S42` | University of Oxford, UK |
| **PaHaW** | Dynamic Handwriting | 75 participants (600 task samples) | `P_1` ... `P_75` | Masaryk University, Czech Republic |
| **NewHandPD** | Static Drawing Images | 66 participants (528 drawing images) | `ID_01` ... `ID_66` | Federal University of São Carlos, Brazil |

### 1.2 Scientific Consequence: Zero True Multimodal Pairing
Because Oxford Voice and PaHaW Handwriting originate from different clinical research studies conducted in different countries on separate patient cohorts, **there is zero participant overlap across modalities**.

> [!WARNING]
> **Methodological Restriction**  
> Randomly or deterministically matching a voice participant (`S01`) with a handwriting participant (`P_1`) creates **class-aligned synthetic benchmark pairs**, NOT true multimodal clinical observations. Consequently, any fusion weights ($w_{\text{voice}}, w_{\text{hw}}$) derived from such artificial pairings reflect benchmark prediction variance rather than true biological co-occurrence of vocal dysphonia and dysgraphia in individual patients.

---

## 2. Dataset Capability Matrix: A, B, C, D Evaluation

| Benchmark Experiment Level | Supported by Public Datasets? | Evidence & Dataset Foundation | Scientific Status |
|---|---|---|---|
| **A. Unimodal Training** | **YES** | Oxford Voice (22 acoustic features) & PaHaW Handwriting (9 dynamic $(x, y, t)$ features) train unimodal models effectively. | **VALID & FROZEN** |
| **B. Unimodal External Validation** | **YES** | Replicated voice datasets and Leave-One-Task-Out (LOTO) task holdouts validate unimodal generalization. | **VALID & FROZEN** |
| **C. Multimodal Training** | **NO** | Requires co-registered $(V_i, H_i)$ feature pairs from single individual $P_i$. Public datasets lack paired participants. | **DATA GAP IDENTIFIED** |
| **D. Multimodal Validation** | **NO** | True multimodal sensitivity, specificity, and ROC-AUC cannot be claimed on unpaired public datasets. | **DATA GAP IDENTIFIED** |

---

## 3. Minimum Data Collection Structure for Application Deployment

To transition from unimodal research benchmarks to a true multimodal clinical screening application, the target application architecture requires the following paired data collection schema:

```
Participant (P_i)
│
├── 1. Voice Acquisition (Smartphone Microphone)
│   └── Audio File -> Acoustic Preprocessing -> 22 Voice Features (V_i)
│
├── 2. Dynamic Handwriting Acquisition (Smartphone Touchscreen)
│   └── Raw MotionEvent (x, y, t) -> Kinematic Extraction -> 9 H1 Features (H_i)
│
└── 3. Ground-Truth Clinical Metadata (Y_i)
    ├── Clinical Diagnosis: PD (1) vs. Control (0)
    ├── Clinical Scale Ratings: UPDRS-III Motor Subscore, Hoehn & Yahr Stage
    └── Demographic Variables: Age, Sex, Handedness
```

---

## 4. Architectural Recommendation

1. **Do NOT Drop Voice**: Voice remains an essential, non-invasive screening modality. The benchmark fusion weight ($w_{\text{voice}} = 0$) must not be used to justify removing voice from the smartphone application.
2. **Dual-Engine Architecture**: The deployable mobile application must maintain dual unimodal inference engines (Voice Model + Handwriting Model) combined via a **Probabilistic Bayesian Risk Scoring Fusion Layer**.
