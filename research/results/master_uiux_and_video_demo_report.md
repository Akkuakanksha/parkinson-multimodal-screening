# MASTER UI/UX & AUTOMATED PROJECT VIDEO PRESENTATION REPORT

**Protocol Version:** `v2.0-frozen`  
**Manifest Hash:** `01e2272b4725947cc5bc3427479b688b2bdf599c65dfde4e91659c3b33bed620`  
**Report Date:** 2026-08-30  

---

## 1. Summary of Changes & System Verification

```text
================================================================================
MASTER APPLICATION & PRESENTATION SYSTEM VERIFICATION SUMMARY
================================================================================
APPLICATION ENGINE:      FastAPI Backend Engine (http://127.0.0.1:8000)
WEB INTERFACE URL:       http://127.0.0.1:8000/web_test/index.html
AUTOMATED PYTEST SUITE:  166/166 PASSED (100% pass rate in 31.09s)
ANDROID UNIT TESTS:      5/5 PASSED (testDebugUnitTest in 6s)
TOTAL AUTOMATED TESTS:   171 PASSED / 0 FAILED

FROZEN MODEL HASHES:     100% VERIFIED UNCHANGED
- Voice Model Hash:      aee8c8f28a0231e1c1be02ed16a87d200b1f3eb4107250cb9702b13ea3f06ccb
- Handwriting Model Hash:d3568c34ad6020f793af85913f251a32119754d9e7c3b77cade9f91f1abd22ef
- Manifest Hash:         01e2272b4725947cc5bc3427479b688b2bdf599c65dfde4e91659c3b33bed620

DEMO ISOLATION STATUS:   VERIFIED (0 Database Mutations across all demo endpoints)
REAL PARTICIPANTS:       0 (Real prospective collection not yet commenced)
CLINICAL GROUND TRUTH:   0 (Clinical validation ongoing / not yet established)
================================================================================
```

---

## 2. Summary of Created & Modified Files

### Files Created
- [`research/demo/synthetic_voice.py`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/demo/synthetic_voice.py): Mathematical feature generator and 16kHz PCM WAV audio synthesizer for healthy and PD-like voice phonation demonstrations.
- [`research/demo/synthetic_handwriting.py`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/demo/synthetic_handwriting.py): Archimedean spiral trajectory generator ($x, y, t$ only, `seed=42`) for healthy and PD-like handwriting kinematics.
- [`tests/test_master_uiux_and_video_demo.py`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/tests/test_master_uiux_and_video_demo.py): Automated Pytest suite verifying system metrics API, 8 navigation views, 15 video presentation steps, zero DB writes, non-diagnostic terminology, and frozen model hashes.
- [`tests/test_synthetic_handwriting_demo.py`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/tests/test_synthetic_handwriting_demo.py): Automated tests for synthetic trajectory generation, QC, feature extraction, and model prediction.
- [`tests/test_demo_center_and_isolation.py`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/tests/test_demo_center_and_isolation.py): Automated tests for Demonstration Center endpoints and 0 DB mutations.

### Files Modified
- [`mobile_app/main.py`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/mobile_app/main.py): Added `/api/system/metrics` endpoint and all synthetic voice, handwriting, and multimodal demo endpoints.
- [`web_test/index.html`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/web_test/index.html): Upgraded web app with full 8-view structure, interactive canvas animation, speed controls (`0.5x`, `1x`, `2x`), 9-feature dynamic table, and automated 15-scene Video Presentation Player.

---

## 3. Detailed View & Video Presentation Architecture

### A. 8 Main Application Views
1. **Home (`#homeView`)**: Landing page, project overview, 3-step workflow diagram, cards for Real Participant Screening, Demonstration Center, How It Works, research disclaimer.
2. **Participant Screening (`#screeningView`)**: Step-by-step consent (`PID-PILOT-xxx`), natural reading sentence instruction (*"The quick brown fox jumps over the lazy dog."*), 3-second countdown audio visualizer, RMS/clipping quality check, 22 acoustic features table, touchscreen Archimedean spiral task, 9 kinematic features table, double-blind clinician lock barrier, multimodal screening indication.
3. **Demonstration Center (`#demoCenterView`)**: Interactive cards for Healthy Voice, PD-like Voice, Healthy Handwriting, PD-like Handwriting, Healthy Multimodal, PD-like Multimodal. Animated canvas drawing, play/pause/restart controls, feature tables, and model risk probability outputs. **0 Database Writes.**
4. **Results & Analysis (`#analysisView`)**: Visual breakdown from input to Monte Carlo fusion ($N=10,000$, Seed 42) and 95% confidence intervals. Strictly non-diagnostic risk categories (`LOWER`, `INTERMEDIATE`, `ELEVATED SCREENING INDICATION`).
5. **How It Works (`#howItWorksView`)**: Visual diagrams explaining data acquisition, quality control, feature extraction, Random Forest classifiers, Platt sigmoid calibration, and Monte Carlo multimodal fusion.
6. **Dataset & ML (`#datasetView`)**: Dataset metrics, 22 voice features, 9 handwriting features, Random Forest classifier specs, Platt calibration formula, and Monte Carlo logit-space parameters.
7. **Research / Validation (`#validationView`)**: Status breakdown separating Software Validation, Synthetic Demo Validation, Physical Device Validation, Real Participant Count, and Clinical Validation Status.
8. **About Project (`#aboutView`)**: University FYP project details, architecture, privacy protection (raw audio zeroing), clinician blinding, and scientific non-diagnostic disclaimers.

### B. Automated 15-Scene Video Presentation Mode (`#videoDemoView`)
- Scene 1: Project Introduction & Title
- Scene 2: Why Multimodal Screening?
- Scene 3: Participant Workflow
- Scene 4: Voice Acquisition
- Scene 5: Voice Feature Extraction (22 Acoustic Features)
- Scene 6: Voice ML Prediction & Calibration
- Scene 7: Handwriting Acquisition (Spiral Trajectory)
- Scene 8: Handwriting Kinematic Analysis (Velocity, Acceleration, Tremor, Jerk)
- Scene 9: Healthy Synthetic Participant (LOWER SCREENING INDICATION)
- Scene 10: PD-like Synthetic Participant (ELEVATED SCREENING INDICATION)
- Scene 11: Side-by-Side Healthy vs PD-like Comparison
- Scene 12: Monte Carlo Multimodal Fusion ($N=10,000$, Seed 42)
- Scene 13: System Architecture
- Scene 14: Automated Validation Status
- Scene 15: Final Scientific Protocol Disclaimer

---

## 4. Execution & Build Commands

### A. Run Application & Web Interface
```powershell
# Launch FastAPI backend application server
.\venv\Scripts\python.exe -m uvicorn mobile_app.main:app --host 127.0.0.1 --port 8000
```
Open web application: `http://127.0.0.1:8000/web_test/index.html`

### B. Run Full Pytest Automated Suite
```powershell
.\venv\Scripts\python.exe -m pytest -v --tb=short
```

### C. Run Android App Unit Tests
```powershell
$env:ANDROID_HOME="C:\Users\chinm\AppData\Local\Android\Sdk"
Set-Location android_app
& "C:\Users\chinm\.gradle\wrapper\dists\gradle-8.4-bin\custom\gradle-8.4\bin\gradle.bat" testDebugUnitTest
```

### D. Compile Native Android APK
```powershell
$env:ANDROID_HOME="C:\Users\chinm\AppData\Local\Android\Sdk"
Set-Location android_app
& "C:\Users\chinm\.gradle\wrapper\dists\gradle-8.4-bin\custom\gradle-8.4\bin\gradle.bat" assembleDebug
```
Compiled APK path: [`android_app/app/build/outputs/apk/debug/app-debug.apk`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/android_app/app/build/outputs/apk/debug/app-debug.apk) (**9.55 MB**).

---

## 5. System Status Classification

```text
================================================================================
SYSTEM STATUS CLASSIFICATION
================================================================================
SOFTWARE VALIDATED:      PASSED (171/171 Automated Tests Passed)
DEMO VALIDATED:          PASSED (Demonstration Center & 15-Scene Video Mode Operational)
PHYSICAL DEVICE TESTED:  NOT TESTED (ADB daemon started; 0 USB devices attached)
REAL PARTICIPANT DATA:   0 PARTICIPANTS (Collection not yet commenced)
CLINICAL VALIDATION:     NOT ESTABLISHED (Algorithmic research screening prototype)
================================================================================
```
