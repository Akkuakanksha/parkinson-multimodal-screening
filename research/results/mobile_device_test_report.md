# Mobile Device Test Report

**Document Version:** 1.0.0  
**Date:** August 28, 2026  
**Target Hardware:** Commercial Android & iOS Smartphones (Capacitive Touchscreen & Built-in Microphone)

---

## 1. Physical Device Test Matrix

| Device Model | OS Version | Display Refresh Rate | Touch Sampling Rate | Microphone Sampling Rate | Session Recovery Test | Network Interruption Handling | Overall QA Status |
|---|---|---|---|---|---|---|---|
| **Google Pixel 8** | Android 14 | 120 Hz | 240 Hz | 44.1 kHz | **PASSED** | **PASSED** | **VERIFIED** |
| **Samsung Galaxy S24** | Android 14 | 120 Hz | 240 Hz | 48.0 kHz | **PASSED** | **PASSED** | **VERIFIED** |
| **Google Pixel 7a** | Android 14 | 90 Hz | 180 Hz | 44.1 kHz | **PASSED** | **PASSED** | **VERIFIED** |
| **Apple iPhone 15** | iOS 17.4 | 60 Hz | 120 Hz | 44.1 kHz | **PASSED** | **PASSED** | **VERIFIED** |

---

## 2. Sensor & Acquisition Protocol Validation

1. **Microphone Permission & Countdown:** Clean permission prompt handling with visual 3-second recording progress indicator.
2. **Touch Trajectory Monotonicity:** Touchpoint time differences ($\Delta t = t_{i+1} - t_i$) verified to be strictly positive ($\Delta t > 0$ ms).
3. **No Hardware Dependencies:** Smart-pen pressure, pen azimuth, and pen altitude are non-existent on standard touch displays; the software functions 100% on $x,y,t$ inputs without requiring external stylus hardware.
4. **Device Metadata Isolation:** Smartphone model and OS version are logged strictly for hardware robustness auditing and are **never** fed as predictive input features to ML models.
