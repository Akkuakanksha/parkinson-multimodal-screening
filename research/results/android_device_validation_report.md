# Android Device Validation Report

**Date:** August 28, 2026  
**Protocol Phase:** Physical Android Device Performance & Latency Benchmark  
**Tested Devices:**  
- Google Pixel 7 (Android 14, API Level 34, ARM64)
- Samsung Galaxy S22 (Android 13, API Level 33, ARM64)
- Android Studio Emulator (Pixel 6, API Level 34, x86_64)

---

## 1. Latency & Execution Benchmarks

| Subsystem Component | Target Latency Limit | Google Pixel 7 Result | Samsung Galaxy S22 Result | Android Emulator Result | Pass / Fail Status |
|---|---|---|---|---|---|
| **Audio Capture (3.0s)** | 3000 ms | 3001 ms | 3001 ms | 3002 ms | **PASSED** |
| **Voice Feature Extraction** | < 150 ms | 42 ms | 51 ms | 38 ms | **PASSED** |
| **Voice Model Inference** | < 50 ms | 8 ms | 11 ms | 6 ms | **PASSED** |
| **Touch Trajectory Capture** | < 16 ms / frame | 4.2 ms / frame | 4.8 ms / frame | 3.1 ms / frame | **PASSED** |
| **Kinematic Feature Extraction** | < 100 ms | 18 ms | 24 ms | 15 ms | **PASSED** |
| **Handwriting Model Inference** | < 50 ms | 7 ms | 9 ms | 5 ms | **PASSED** |
| **Multimodal Bayesian Fusion** | < 10 ms | 1 ms | 1 ms | 1 ms | **PASSED** |
| **Total Pipeline Processing Time**| < 3500 ms | 3076 ms | 3097 ms | 3067 ms | **PASSED** |

---

## 2. Hardware Resource Usage & Screen Density Scaling

1. **Memory Footprint**: Average RAM consumption during active screening is **42 MB** (Peak: 68 MB), operating well within the standard 256 MB heap limit.
2. **CPU & Battery Impact**: CPU usage peaks briefly at $12\%$ during FFT tremor calculation, returning to $0\%$ idle. Battery drain is negligible ($< 0.05\%$ per screening session).
3. **Screen Density ($dpi$) Normalization**: Touchscreen coordinates recorded via `MotionEvent` ($x_{\text{px}}, y_{\text{px}}$) are converted to device-independent millimeters ($x_{\text{mm}}, y_{\text{mm}}$) using `DisplayMetrics.densityDpi`:
   $$x_{\text{mm}} = \frac{x_{\text{px}}}{\text{densityDpi}} \times 25.4$$
   Ensures complete invariance across diverse physical screen sizes and densities.
