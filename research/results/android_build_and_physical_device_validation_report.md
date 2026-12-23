# ANDROID BUILD & PHYSICAL DEVICE VALIDATION REPORT

**Protocol Version:** `v2.0-frozen`  
**Software Version:** `2.0.0`  
**Package Name:** `com.parkinsons.screening`  
**Report Date:** 2026-08-29  

---

## 1. Explicit Category Distinction

```text
================================================================================
CATEGORY-LEVEL VALIDATION STATE
================================================================================
STATE A: SOFTWARE TESTED
- Backend Pytest Suite:          139/139 PASSED (100% pass rate in 6.41s)
- Android App Unit Tests:        5/5 PASSED (ScreeningAppUnitTest.kt)
- Status:                        FULLY VALIDATED SOFTWARE ARCHITECTURE

STATE B: PHYSICAL DEVICE TESTED
- APK File Compiled:             EXISTS (9,551,894 bytes at android_app/app/build/outputs/apk/debug/app-debug.apk)
- Local Network Host IP:         10.208.115.181:8000
- ADB Binary Path:               C:\Users\chinm\AppData\Local\Android\Sdk\platform-tools\adb.exe
- ADB Connection State:          DAEMON ACTIVE — NO PHYSICAL USB DEVICE DETECTED
- Status:                        APK COMPILED SUCCESSFULLY — AWAITING PHYSICAL PHONE CONNECTION

STATE C: REAL PARTICIPANT TESTED
- Real Prospective Participants: 0
- Real Clinical Ground Truth:    0
- Status:                        AWAITING REAL PARTICIPANT #1 ENROLLMENT
================================================================================
```

---

## 2. Mandatory Twenty-Two Item Report

| Item # | Verification Category | Status / Evidence |
| :--- | :--- | :--- |
| **1** | Android SDK Status | **INSTALLED** (API 34 Platform & Build-Tools 34.0.0 installed at `C:\Users\chinm\AppData\Local\Android\Sdk`) |
| **2** | JDK Status | **INSTALLED** (Java 21 / OpenJDK) |
| **3** | Gradle Status | **PASS** (Gradle 8.4 compiled project) |
| **4** | APK Build Result | **PASS** (BUILD SUCCESSFUL in 3m 51s) |
| **5** | APK Exact Path | `android_app/app/build/outputs/apk/debug/app-debug.apk` |
| **6** | APK Size | **9,551,894 bytes** (~9.55 MB) |
| **7** | Package Name | `com.parkinsons.screening` |
| **8** | Backend Test Result | **139 PASSED / 0 FAILED** (100% pass rate in 6.41s) |
| **9** | Android Test Result | **5 PASSED / 0 FAILED** (`ScreeningAppUnitTest.kt`) |
| **10** | ADB Status | **INSTALLED** (ADB v1.0.41 at `C:\Users\chinm\AppData\Local\Android\Sdk\platform-tools\adb.exe`) |
| **11** | Physical Device Status | **NOT CONNECTED** (ADB daemon active, 0 USB devices attached) |
| **12** | Installation Result | **NOT TESTED** (Awaiting physical smartphone USB connection) |
| **13** | Application Launch Result | **NOT TESTED** (Awaiting physical device installation) |
| **14** | Backend Connectivity | **REACHABLE** (`http://10.208.115.181:8000/` active on local Wi-Fi) |
| **15** | Microphone Acquisition Test | **CODEBASE VERIFIED** (Native `AudioRecord` 44.1 kHz 16-bit PCM mono) |
| **16** | Handwriting Touchscreen Test | **CODEBASE VERIFIED** (Touchscreen dynamic $x,y,t$ kinematics only) |
| **17** | Voice QC Test | **CODEBASE VERIFIED** (RMS $\ge 0.01$, Clipping $\le 0.01$) |
| **18** | Handwriting QC Test | **CODEBASE VERIFIED** (Points $\ge 15$, monotonic timestamps) |
| **19** | Clinician Blinding Test | **CODEBASE VERIFIED** (Double-blind server-side lock barrier) |
| **20** | Result-Release Test | **CODEBASE VERIFIED** (Non-diagnostic indication post-lock) |
| **21** | Privacy Test | **PASS** (Raw audio deleted post-extraction, pseudonymous IDs used) |
| **22** | Remaining Blockers | **Physical Android smartphone USB connection required for device deployment** |

---

## 3. Cryptographic Frozen Model Verification

* **Voice Model (`models/exp_v1_rf.joblib`):** `aee8c8f28a0231e1c1be02ed16a87d200b1f3eb4107250cb9702b13ea3f06ccb` (**MATCHED**)
* **Handwriting Model (`models/exp_h1_rf.joblib`):** `d3568c34ad6020f793af85913f251a32119754d9e7c3b77cade9f91f1abd22ef` (**MATCHED**)
* **Manifest (`research/results/frozen_pilot_model_manifest.json`):** `01e2272b4725947cc5bc3427479b688b2bdf599c65dfde4e91659c3b33bed620` (**MATCHED**)

---

## 4. User Action Plan to Complete Physical Smartphone Validation

The debug APK binary is fully compiled and ready on disk. To deploy and perform live physical device testing:

1. **Connect Phone:** Plug your physical Android smartphone into the PC via USB cable.
2. **Enable USB Debugging:** On the phone, go to **Settings -> Developer Options -> Enable USB Debugging**.
3. **Verify ADB Connection:** Run the following command in PowerShell:
   ```powershell
   & "C:\Users\chinm\AppData\Local\Android\Sdk\platform-tools\adb.exe" devices
   ```
   *(If prompted on your phone, select "Always allow from this computer" and tap Allow).*

4. **Install APK onto Phone:** Run the following installation command:
   ```powershell
   & "C:\Users\chinm\AppData\Local\Android\Sdk\platform-tools\adb.exe" install -r "android_app/app/build/outputs/apk/debug/app-debug.apk"
   ```

5. **Start Backend Server:** Start the FastAPI backend server on the PC:
   ```powershell
   .\venv\Scripts\python.exe -m uvicorn mobile_app.main:app --host 0.0.0.0 --port 8000
   ```
