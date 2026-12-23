# REAL PARTICIPANT COLLECTION OPERATIONAL RUNBOOK

**Protocol Identifier:** `PROTOCOL-SUPERVISED-PILOT-v2.0-FROZEN`  
**Software Version:** `2.0.0`  
**Target Audience:** Clinical Research Coordinators, Study Operators, Principal Investigators

---

## 1. System Setup & Pre-Collection Verification
1. Launch backend server using command:
   ```powershell
   .\venv\Scripts\python.exe -m uvicorn mobile_app.main:app --host 0.0.0.0 --port 8000
   ```
2. Verify server health by navigating to `http://localhost:8000/docs` or checking health status.
3. Confirm frozen model hashes using `verify_frozen_manifest_integrity()`.

---

## 2. Participant Enrollment & Screening Flow

### Phase 1: Participant Eligibility & Informed Consent
* Staff verifies participant eligibility according to study inclusion criteria.
* Staff reviews Informed Consent text on smartphone screen (`http://localhost:8000/`).
* Display Notice: *"This application provides research screening information only and does not diagnose Parkinson's disease."*
* Participant agrees to consent. System records pseudonymous `study_participant_id` (`PILOT-XXXXXX-hash`) and `consent_id`.

### Phase 2: Standardized Voice Acquisition
* Place smartphone microphone 15 cm from participant's mouth.
* Instruct participant: *"Please sustain the vowel /a/ steadily for 3 seconds."*
* Recording executes at 44.1 kHz 16-bit PCM mono.
* Live QC runs: RMS $\ge 0.01$, Clipping $\le 0.01$. If silent or clipped, system outputs `UNABLE TO ASSESS` and requires re-take. Raw audio is zeroed post-extraction.

### Phase 3: Standardized Touchscreen Handwriting Acquisition
* Place smartphone flat on table.
* Instruct participant: *"Trace the spiral pattern from center outward using your index finger."*
* System captures $x, y, t$ touch trajectory points. Pressure and stylus variables are excluded.
* Live QC runs ($\ge 15$ points, monotonic timestamps). If invalid, outputs `UNABLE TO ASSESS`.

### Phase 4: Blinded Clinician Ground-Truth Assessment
* Independent clinician logs into `http://localhost:8000/clinician`.
* Clinician enters evaluation: Diagnostic Category (`PD` vs `CONTROL`), MDS-UPDRS Part III score, Hoehn & Yahr stage.
* ML outputs remain **STRICTLY BLINDED** (`blinded_to_ml_prediction = TRUE`) until clinician clicks **Submit & Lock Assessment**.

### Phase 5: Assessment Locking & ML Screening Release
* Server sets `assessment_locked = TRUE`.
* Server releases calibrated multimodal screening risk indication (`LOWER`, `INTERMEDIATE`, `ELEVATED`).
