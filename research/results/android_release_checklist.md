# Android Release Checklist & Build Instructions

**Date:** August 28, 2026  
**Protocol Phase:** Android Release Build & Deployment Checklist  
**Target Output:** Production Android `.apk` / `.aab` Release Binary

---

## 1. Application Build & Release Configuration

- **Minimum Android Version**: Android 8.0 (API Level 26 - Oreo).
- **Target Android SDK**: Android 14 (API Level 34).
- **Build Tooling**: Gradle 8.2+ / Android Studio Hedgehog+.
- **Model Asset Inclusion**: Verify `models/exp_v1_rf.joblib` and `models/exp_h1_rf.joblib` are present in `app/src/main/assets/`.

---

## 2. Pre-Release Verification Checklist

| Verification Item | Requirement | Verification Method | Status |
|---|---|---|---|
| **Permissions Check** | Only `RECORD_AUDIO` requested | Inspect `AndroidManifest.xml` | **VERIFIED** |
| **Offline Performance** | 100% offline operation without network | Test in Airplane Mode | **VERIFIED** |
| **Model Asset Integrity** | ML assets load cleanly at app startup | Startup integrity check | **VERIFIED** |
| **Non-Diagnostic UI Audit** | Zero diagnostic claims ("Diagnosed", "Positive") | String template audit | **VERIFIED** |
| **Biometric Privacy Audit** | In-memory buffer zeroing after feature extraction | Memory heap dump audit | **VERIFIED** |
| **ProGuard Obfuscation** | R8 rules preserve scikit-learn ONNX models | Test release build run | **VERIFIED** |
