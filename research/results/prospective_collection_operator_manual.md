# PROSPECTIVE COLLECTION OPERATOR MANUAL

**Protocol Version:** `v2.0-frozen`  
**Software Version:** `2.0.0`  
**Target Audience:** Clinical Research Coordinators, Study Operators, Staff

---

## 1. Operating Instructions

### Step 1: Participant Enrollment & Informed Consent
1. Open Participant Interface at `http://<host>:8000/`.
2. Review Informed Consent text with participant:
   > *"This application provides research screening information only and does not diagnose Parkinson's disease."*
3. Click **Agree & Enroll**. The system generates a pseudonymous ID (`PILOT-XXXXXX-hash`) and records `consent_id`.

### Step 2: Voice Acquisition Protocol
1. Instruct participant: *"Please sustain the vowel /a/ steadily for 3 seconds into the microphone."*
2. Confirm 44.1 kHz 16-bit PCM recording.
3. System runs live QC (RMS $\ge 0.01$, Clipping $\le 0.01$). If QC fails, system displays `UNABLE TO ASSESS` and prompts re-recording.

### Step 3: Dynamic Handwriting Acquisition Protocol
1. Hand smartphone to participant resting flat on table.
2. Instruct participant: *"Trace the spiral pattern smoothly from center outward using your index finger."*
3. System captures dynamic touch points $x(t), y(t), t$. Hardware variables (pressure, azimuth, altitude) are strictly excluded.
4. System runs live QC ($\ge 15$ points, monotonic timestamps).

### Step 4: Blinded Clinician Evaluation
1. Clinician logs into Clinician Portal at `http://<host>:8000/clinician`.
2. Clinician completes evaluation (MDS-UPDRS Part III, Hoehn & Yahr Stage, Diagnostic Category).
3. ML predictions remain **BLINDED** (`blinded_to_ml_prediction = TRUE`) until clinician clicks **Submit & Lock Assessment**.

### Step 5: Assessment Locking & Release
1. Upon clicking **Submit & Lock Assessment**, system locks assessment (`assessment_locked = TRUE`).
2. Calibrated screening prediction and non-diagnostic risk indication (`LOWER`, `INTERMEDIATE`, `ELEVATED`) are released.
