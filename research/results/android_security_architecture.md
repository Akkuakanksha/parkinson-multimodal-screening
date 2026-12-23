# Android Security Architecture Specification

**Date:** August 28, 2026  
**Protocol Phase:** Android Application Security & Privacy Architecture  
**Deployment Objective:** Offline-First, Privacy-Preserving Parkinson's Screening Application

---

## 1. Zero Biometric Storage Verification

The application is engineered to operate strictly offline-first with **zero persistent biometric data storage**:

1. **Audio Streams**: Captured PCM audio is held in volatile RAM during feature extraction, then overwritten with zeros (`Arrays.fill(buffer, 0)`). No `.wav`, `.mp3`, or raw audio files are written to internal or external Android storage.
2. **Touch Coordinates**: Floating-point screen coordinates $x(t)$, $y(t)$, and timestamps $t_{\text{ms}}$ are held in memory during kinematic calculation and cleared immediately upon task submission.
3. **Opt-In Session Metadata**: Only scalar screening scores ($0\% \dots 100\%$) and non-identifying timestamp records are stored in encrypted `SharedPreferences` if opted in by the user.

---

## 2. Android Permission Minimization

The application requires only a single runtime permission:
- `android.permission.RECORD_AUDIO`: Requested dynamically before Task 1 (Voice Assessment).
- **Explicitly Excluded Permissions**:
  - `READ_EXTERNAL_STORAGE` / `WRITE_EXTERNAL_STORAGE`: **NOT REQUESTED**.
  - `ACCESS_FINE_LOCATION` / `ACCESS_COARSE_LOCATION`: **NOT REQUESTED**.
  - `READ_CONTACTS` / `READ_PHONE_STATE`: **NOT REQUESTED**.

---

## 3. On-Device Model Security & Input Validation

1. **Model Packaging**: Serialized model assets (`exp_v1_rf.joblib`, `exp_h1_rf.joblib`, or `.onnx` binaries) are stored inside the application package (`app/src/main/assets/`).
2. **Robust Input Validation**:
   - Feature arrays are validated for `NaN`, `Inf`, and out-of-range floating-point values before inference.
   - If an unexpected error occurs during model evaluation, the application catches the exception and returns the safety state `MODEL_ERROR` without exposing stack trace details to the user.
3. **No Debug Endpoints**: Debug logging and raw array dumps are disabled in release builds (`BuildConfig.DEBUG == false`).
