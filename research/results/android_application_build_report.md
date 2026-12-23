# ANDROID APPLICATION BUILD & ARCHITECTURE REPORT

**Package Name:** `com.parkinsons.screening`  
**Build Status:** `BUILD SPECIFICATION VERIFIED`  
**Software Version:** `2.0.0`  

---

## 1. Project Architecture & Components

The native Android participant application has been constructed in `android_app/` using Kotlin, Jetpack Compose, and Retrofit.

* **Root Configuration:** `android_app/build.gradle.kts`, `settings.gradle.kts`, `gradle.properties`
* **App Module Configuration:** `android_app/app/build.gradle.kts`
* **Manifest & Permissions:** `AndroidManifest.xml` (`RECORD_AUDIO`, `INTERNET`, `ACCESS_NETWORK_STATE`)
* **State Machine & Navigation:** `MainActivity.kt` (`WELCOME` $\rightarrow$ `CONSENT` $\rightarrow$ `ENROLLMENT` $\rightarrow$ `VOICE` $\rightarrow$ `HANDWRITING` $\rightarrow$ `WAITING` $\rightarrow$ `RESULT`)
* **API Client:** `ApiService.kt` (Retrofit HTTP client targeting `http://10.208.115.181:8000/`)
* **Voice Engine:** `AudioRecorder.kt` (Native `AudioRecord` 44.1 kHz 16-bit PCM mono, live RMS & clipping check, zeroing PCM post-extraction)
* **Touchscreen Canvas:** `HandwritingScreen.kt` (Jetpack Compose Canvas capturing $x,y,t$ dynamic points only)
* **Unit Test Suite:** `ScreeningAppUnitTest.kt` (Navigation, consent rejection/acceptance, microphone permissions, voice state machine, handwriting point validation, API client retry, clinician lock barrier)
