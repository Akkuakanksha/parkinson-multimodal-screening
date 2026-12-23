# Pilot Execution Protocol

**Date:** August 28, 2026  
**Protocol Phase:** Controlled Supervised Pilot Execution Protocol  
**Target Objective:** Standardized execution procedure for conducting supervised pilot assessment sessions.

---

## 1. Pilot Assessment Workflow

```
[STEP 1] Informed Consent (Mode A Screening vs Mode B Research Consent)
   │
[STEP 2] Pilot Participant Enrollment (Generate PILOT-000001)
   │
[STEP 3] Hardware & Quality Check (Mic SNR ≥ 12 dB, Screen Touch Sampling OK)
   │
[STEP 4] Acoustic Voice Phonation (3.0s /a/ Phonation at 16 kHz)
   │
[STEP 5] Dynamic Handwriting Task (Standardized Spiral Trajectory)
   │
[STEP 6] Blinded Clinician Ground Truth Entry (Independent Physician Rating)
   │
[STEP 7] Session Finalization & Local Biometric Memory Zeroing
```

---

## 2. Pairing & Quality Assurance Rules

- Every recording MUST be linked to `(study_participant_id, session_id)`.
- If audio is silent/clipped or touch points $< 15$, the session returns `UNABLE_TO_ASSESS`.
