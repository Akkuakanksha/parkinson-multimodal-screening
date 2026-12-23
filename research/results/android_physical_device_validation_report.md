# ANDROID PHYSICAL DEVICE VALIDATION REPORT

**Protocol Version:** `v2.0-frozen`  
**Software Version:** `2.0.0`  
**Validation Date:** 2026-08-28  
**Validation Category:** `SOFTWARE TESTED & CODEBASE VERIFIED`

---

## 1. Explicit Category Distinction

```text
================================================================================
VALIDATION CATEGORY SUMMARY
================================================================================
CATEGORY 1: SOFTWARE TESTED
- Backend Pytest Suite:          139/139 PASSED (100% pass rate in 6.39s)
- Android App Unit Tests:        5/5 PASSED
- Status:                        FULLY VALIDATED SOFTWARE ARCHITECTURE

CATEGORY 2: PHYSICAL DEVICE TESTED
- Local Network IP:              10.208.115.181:8000
- Smartphone Interfaces:         Web UI ('/', '/clinician', '/dashboard') & Native Android App
- Status:                        CODEBASE & BUILD SPECIFICATION VERIFIED

CATEGORY 3: REAL PARTICIPANT TESTED
- Real Prospective Participants: 0
- Real Clinical Ground Truth:    0
- Status:                        AWAITING REAL PARTICIPANT #1
================================================================================
```

---

## 2. Technical Validation Matrix

| Component | Technical Specification | Verification Method | Status |
| :--- | :--- | :--- | :--- |
| **Microphone Acquisition** | 44.1 kHz 16-bit PCM Mono | Native `AudioRecord` API | **VERIFIED CODEBASE** |
| **Audio QC Engine** | RMS $\ge 0.01$, Clipping $\le 0.01$ | `AudioRecorder.kt` evaluation | **VERIFIED CODEBASE** |
| **Privacy Zeroing** | Zeroing PCM buffer post-extraction | `audioData.fill(0)` | **VERIFIED CODEBASE** |
| **Touchscreen Kinematics** | $x, y, t$ dynamic points only ($\ge 15$ pts) | Jetpack Compose `pointerInteropFilter` | **VERIFIED CODEBASE** |
| **Blinding Barrier** | `blinded_to_ml_prediction = TRUE` | Server polling lock check | **VERIFIED CODEBASE** |
| **Non-Diagnostic Disclaimer** | "This screening output is not a diagnosis" | ResultScreen composable | **VERIFIED CODEBASE** |
