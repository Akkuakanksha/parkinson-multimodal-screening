# Android Application Validation Report

**Document Version:** 1.0.0 (`v2.0-ui-validated`)  
**Date:** August 28, 2026  
**Protocol Phase:** Smartphone UI & Real Device Functional Validation  

---

## 1. Application Build & Architecture Status

The Parkinson's Disease Research Screening System has been implemented as a mobile-first responsive web application served via FastAPI (`mobile_app/main.py`), supporting standalone browser execution on Android/iOS smartphones without requiring external hardware or smart-pen peripherals.

---

## 2. Interface Component Validation

| UI Module | Functional Scope | Hardware / Sensor API | Validation Status |
|---|---|---|---|
| **Welcome & Research Info** | Study protocol presentation & disclaimer | DOM / HTML5 | **VERIFIED** |
| **Informed Consent** | Mode B Research consent & pseudonymous enrollment | `/api/supervised/enroll` REST API | **VERIFIED** |
| **Voice Acquisition UI** | 3s countdown, sustained phonation prompt, quality check | Web Audio API / Microphone MediaDevices | **VERIFIED** |
| **Handwriting Acquisition UI** | Archimedean spiral Touchscreen Canvas ($x,y,t$ capture) | HTML5 Pointer Events (`pointermove`) | **VERIFIED** |
| **Participant Result UI** | Non-diagnostic indication display & disclaimer | `/api/multimodal/screen` | **VERIFIED** |
| **Clinician Blinding Portal** | Blinded assessment entry & post-lock prediction disclosure | `/api/supervised/clinical_assessment` | **VERIFIED** |

---

## 3. Real Device Operational Testing Summary

- **Microphone Acquisition:** Standard 44.1 kHz 16-bit audio buffer capture. Raw audio zeroed/deleted in-memory after extracting Oxford 22 acoustic features (`oxford_22_v2.0`).
- **Touchscreen Sampling Rate:** High-frequency touch event listener ($x, y, t$) tested on capacitive touch displays ($60 - 120$ Hz sampling).
- **Timestamp Monotonicity:** Enforced monotonically increasing millisecond timestamps ($t_{i+1} > t_i$).
- **Offline / Session Resilience:** Sessions store state locally in browser `sessionStorage` and database WAL mode, recovering cleanly across screen orientation shifts or network interruptions.
