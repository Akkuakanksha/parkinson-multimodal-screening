# Paired Multimodal Data Collection Protocol

**Date:** August 28, 2026  
**Protocol Phase:** Standardized Co-Registered Data Collection Protocol  
**Target Objective:** Establish genuinely paired voice and handwriting recordings from the SAME participant for prospective clinical validation.

---

## 1. Executive Summary & Non-Negotiable Rules

To transition from retrospective research benchmarks to prospective clinical research, this protocol defines a standardized, 11-step data collection procedure linking acoustic voice and dynamic handwriting recordings to identical pseudonymous participant session identifiers (`(study_participant_id, session_id)`).

> [!IMPORTANT]
> **Non-Negotiable Scientific Controls**
> 1. **Zero Public Cohort Merging**: Oxford Voice participants (`S01`...`S42`) and PaHaW Handwriting participants (`P_1`...`P_75`) must NEVER be artificially merged as paired subjects.
> 2. **Blinded Clinical Labels**: Clinical ground-truth labels (PD vs. Control) must originate independently from qualified clinicians without clinician exposure to ML outputs.
> 3. **Dual Consent Modes**: Operating in Mode A (Screening only; raw biometrics discarded) or Mode B (Consented research data retention).

---

## 2. Standardized 11-Step Collection Procedure

```
STEP 1: Participant Consent (Mode A Screening vs Mode B Research Data Retention)
   │
   ▼
STEP 2: Pseudonymous Participant & Session Creation (Assign STUDY-000001, SESSION-0001)
   │
   ▼
STEP 3: Device Sensor & Quality Check (Mic SNR, Screen Touch Sampling Check)
   │
   ▼
STEP 4: Native AudioRecord Voice Recording (3s Sustained Vowel /a/ at 16 kHz)
   │
   ▼
STEP 5: Voice Quality Assessment (RMS Energy, Silence Check, Clipping Validation)
   │
   ▼
STEP 6: Native MotionEvent Dynamic Handwriting Task (Standardized Spiral Trajectory)
   │
   ▼
STEP 7: Handwriting Quality Assessment (Point Count ≥ 15, Monotonicity Check)
   │
   ▼
STEP 8: Blinded Clinical Assessment (Independent Clinician Diagnosis & UPDRS Scores)
   │
   ▼
STEP 9: On-Device Research ML Inference (Frozen Models & Platt Calibration)
   │
   ▼
STEP 10: Store Co-Registered Pseudonymous Research Record
   │
   ▼
STEP 11: Raw Data Retention Control (Discard raw audio/touch unless Mode B consented)
```

---

## 3. Co-Registered Record Data Linkage

Every assessment session generates co-registered records linked via identical identifiers:

```json
{
  "study_participant_id": "STUDY-000001",
  "session_id": "SESSION-0001",
  "modality": "VOICE",
  "capture_timestamp": "2026-09-01T10:30:00Z",
  "device_id_hash": "a1b2c3d4e5f6...",
  "app_version": "2.0.0",
  "model_version": "exp_v1_rf",
  "feature_version": "oxford_22_v1"
}
```

```json
{
  "study_participant_id": "STUDY-000001",
  "session_id": "SESSION-0001",
  "modality": "HANDWRITING",
  "capture_timestamp": "2026-09-01T10:33:00Z",
  "device_id_hash": "a1b2c3d4e5f6...",
  "app_version": "2.0.0",
  "model_version": "exp_h1_rf",
  "feature_version": "pahaw_kinematic_v1"
}
```
