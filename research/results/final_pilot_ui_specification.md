# Final Pilot UI Specification & Workflow Report

**Document Version:** 1.0.0 (`v2.0-frozen-ui`)  
**Date:** August 28, 2026  
**Endpoints:** `/` (Participant UI), `/clinician` (Clinician Portal UI)

---

## 1. Participant UI Specifications (`GET /`)

- **Screen 1: Welcome & Research Info** — Displays protocol title, non-diagnostic notice, and large touch controls (`Begin Research Protocol`).
- **Screen 2: Consent Acknowledgement** — Presents Mode B Research consent terms. Button: `I Agree & Enroll Pseudonymously`.
- **Screen 3: Enrollment Status** — Calls `/api/supervised/enroll`, displays pseudonymous IDs (`PILOT-XXXXXX-hash`, `SESSION-XXXXXX`).
- **Screen 4: Voice Acquisition** — Instructs sustained phonation ("Ahhhhh" for 3s), microphone permission prompt, 3s countdown, visual recording indicator, QA check.
- **Screen 5: Handwriting Acquisition** — Interactive HTML5 Canvas Archimedean spiral tracing. Captures strictly $x, y, t$ touch coordinates. Buttons: `Clear Canvas`, `Complete & Process Tasks`.
- **Screen 6: Screening Indication Result** — Displays non-diagnostic indication category (`LOWER`, `INTERMEDIATE`, or `ELEVATED SCREENING INDICATION`). Excludes raw technical probabilities from participant view while displaying the mandatory non-diagnostic medical disclaimer.

---

## 2. Clinician Portal Specifications (`GET /clinician`)

- **Session Lookup** — Input fields for Session ID and Participant ID.
- **Clinical Assessment Form** — Neurologist inputs for UPDRS-III Motor Subscore (0-108), Hoehn & Yahr Stage (0.0-5.0), Diagnostic Category (`CONTROL`, `PD`, `PRODROMAL`, etc.).
- **Server-Side Blinding Notice** — Alerts clinician that ML predictions are blocked server-side until assessment is saved and locked.
- **Save & Lock Button** — Calls `/api/supervised/clinical_assessment`, sets `assessment_locked = TRUE`, `blinded_to_ml_prediction = TRUE`.
- **Post-Lock ML Release Card** — Unblinds ML predictions post-lock, displaying Voice calibrated probability, Handwriting calibrated probability, Multimodal Monte Carlo statistics (`mean_probability`, `median_probability`, `std_probability`, `percentile_2_5`, `percentile_97_5`), version tags (`platt_v1.0`, `mc_fusion_v1.0`), and non-diagnostic indication.
