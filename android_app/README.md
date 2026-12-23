# Android Participant Screening Application

**Package Name:** `com.parkinsons.screening`  
**Framework:** Kotlin 1.9 + Jetpack Compose + Retrofit  
**Min SDK:** 26 (Android 8.0) | **Target SDK:** 34 (Android 14)  

---

## Overview

This native Android application provides a participant-facing screening workflow for the multimodal Parkinson's Disease screening research study. It communicates with the authoritative FastAPI backend (`mobile_app/main.py` at `http://10.208.115.181:8000/`) and implements native 44.1 kHz 16-bit PCM voice acquisition and dynamic touchscreen handwriting kinematic capture ($x, y, t$).

---

## Screen Flow Architecture

```text
WELCOME SCREEN -> CONSENT SCREEN -> ENROLLMENT SCREEN -> VOICE SCREEN -> HANDWRITING SCREEN -> WAITING SCREEN -> RESULT SCREEN
```

1. **Welcome Screen:** Study overview and non-diagnostic explanation.
2. **Consent Screen:** Approved informed consent document text with explicit Agree / Decline choices.
3. **Enrollment Screen:** Communicates with `POST /api/supervised/enroll` to issue pseudonymous IDs (`PILOT-XXXXXX-hash`).
4. **Voice Screen:** Native `RECORD_AUDIO` permission request, 3-sec sustained `/a/` vowel recording (44.1 kHz PCM mono), live RMS & clipping QC. PCM file zeroed post-extraction.
5. **Handwriting Screen:** Interactive Compose touchscreen drawing canvas capturing ONLY $x, y, t$ points ($\ge 15$ points check).
6. **Waiting Screen:** Double-blind protection screen polling `GET /api/supervised/clinical_assessment/{session_id}`.
7. **Result Screen:** Displays non-diagnostic risk category (`LOWER`, `INTERMEDIATE`, `ELEVATED`) ONLY after `assessment_locked == TRUE`.
