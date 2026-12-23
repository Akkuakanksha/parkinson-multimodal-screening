# Real Pilot Operator Manual & Standard Operating Procedures (SOP)

**Document Version:** 1.0.0 (`v2.0-sop`)  
**Date:** August 28, 2026  
**Target Audience:** Supervised Pilot Clinical Investigators & Study Coordinators  

---

## 1. Participant Enrollment & Consent Protocol

1. Verify participant eligibility according to clinical trial inclusion criteria.
2. Present Informed Consent document (Mode B Research data retention).
3. Access `http://localhost:8000/` on the study smartphone or tablet.
4. Tap **"Begin Research Protocol"** and click **"I Agree & Enroll Pseudonymously"**.
5. System automatically generates a pseudonymous participant ID (`PILOT-XXXXXX-hash`) and session ID (`SESSION-XXXXXX`).

---

## 2. Task Administration & Quality Check Workflow

### Voice Acquisition Task
- Position smartphone 10 cm from participant mouth in a quiet room.
- Instruct participant to take a deep breath and say **"Ahhhhh"** continuously for 3 seconds.
- Press **"Grant Microphone & Record (3s)"**.
- System extracts Oxford 22 acoustic features and verifies RMS $\ge 0.01$ and clipping $\le 1\%$.
- In-memory raw audio is zeroed and deleted immediately post-extraction (`raw_audio_retained=False`).
- If quality fails $\rightarrow$ System displays `UNABLE TO ASSESS`. Repeat recording cleanly.

### Handwriting Acquisition Task
- Place smartphone flat on desk.
- Instruct participant to trace the Archimedean spiral from center outward using their index finger.
- System captures strictly touchscreen $x, y, t$ coordinates (smart-pen pressure/azimuth/altitude stripped).
- Quality check verifies minimum touchpoints $\ge 15$ and monotonic timestamps.
- Tap **"Complete & Process Tasks"**.

---

## 3. Clinician Assessment & Server-Side Blinding Protocol

1. Clinical investigator accesses Clinician Portal at `http://localhost:8000/clinician`.
2. Input Session ID and Participant Pseudonym ID.
3. Conduct independent neurological motor evaluation (MDS-UPDRS Part III, Hoehn & Yahr Stage, Diagnostic Category).
4. Enter clinical findings into form. Note: ML predictions are server-side hidden until locked.
5. Tap **"Save & Lock Clinical Assessment"**.
6. System locks assessment (`assessment_locked = TRUE`), transitions stage to `CLINICAL_ASSESSMENT_LOCKED`, and releases ML screening indications.

---

## 4. Participant Withdrawal Procedure

- If a participant requests withdrawal, access `/api/supervised/withdraw/{study_id}`.
- System updates status to `WITHDRAWN`, sets consent withdrawal to `True`, blocks all future session creations for that participant, and isolates data linkages from analytical exports.
