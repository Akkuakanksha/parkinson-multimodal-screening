# Native Android Migration Plan

**Date:** August 28, 2026  
**Protocol Phase:** Native Android Kotlin Migration Specification  
**Current System Classification:** Browser-Based Mobile Web Prototype (FastAPI + Web Audio API + HTML5 Canvas)  
**Target Target System:** Production Native Android Application (Kotlin / Android SDK + ONNX Runtime)

---

## 1. Prototype Classification & Migration Rationale

The current application implementation (`mobile_app/main.py`) operates as a **Browser-Based Mobile Web Prototype**:
- Microphone capture relies on Web Audio API (`navigator.mediaDevices.getUserMedia`).
- Touchscreen drawing relies on HTML5 Canvas event listeners (`mousedown`, `mousemove`, `touchstart`, `touchmove`).
- Feature extraction and inference run via local REST API endpoints.

While fully functional for prototype verification, transitioning to a production-grade native Android application requires migrating sensor capture to native Android APIs (`AudioRecord` and `MotionEvent`).

---

## 2. Sensor API Migration Specification

### 2.1 Voice Microphone Capture: Web Audio API $\longrightarrow$ Android `AudioRecord`

| Feature | Browser Prototype (Current) | Native Android Target | Implementation Detail |
|---|---|---|---|
| **Audio Capture API** | HTML5 Web Audio API | `android.media.AudioRecord` | `AudioSource.MIC`, 16000 Hz, `CHANNEL_IN_MONO`, `ENCODING_PCM_16BIT` |
| **Buffer Allocation** | In-memory `AudioBuffer` | Direct `ByteBuffer` | `AudioRecord.getMinBufferSize(16000, CHANNEL_IN_MONO, ENCODING_PCM_16BIT)` |
| **Permission Handling** | Browser permission prompt | Native Android Permission | `RECORD_AUDIO` requested dynamically in Kotlin `Activity` |
| **Phonation Task Duration** | 3.0 seconds timer | Hardware-clocked 3.0s buffer | Exact 48,000 PCM 16-bit integer samples |
| **Privacy Discard** | In-memory GC | Immediate byte array zeroing | Overwrite memory buffer immediately after feature extraction |

### 2.2 Touchscreen Kinematics: HTML5 Canvas $\longrightarrow$ Android `MotionEvent`

| Feature | Browser Prototype (Current) | Native Android Target | Implementation Detail |
|---|---|---|---|
| **Touch Event API** | Canvas `touchstart`, `touchmove` | `View.onTouchEvent(event: MotionEvent)` | Intercept `MotionEvent.ACTION_DOWN`, `ACTION_MOVE`, `ACTION_UP` |
| **X Coordinate** | `e.clientX - rect.left` (px) | `event.x` / `event.getHistoricalX(i)` | Floating-point screen pixel coordinate |
| **Y Coordinate** | `e.clientY - rect.top` (px) | `event.y` / `event.getHistoricalY(i)` | Floating-point screen pixel coordinate |
| **Timestamp ($t_{\text{ms}}$)** | `performance.now()` (ms) | `event.eventTime` / `getHistoricalEventTime(i)` | Hardware-timestamped elapsed uptime milliseconds |
| **Hardware Channels** | N/A | **STRICTLY EXCLUDED** | Disregard `event.getPressure()`, `event.getAxisValue(AXIS_TILT)` |

---

## 3. On-Device Model Inference & Feature Extraction Architecture

To run completely offline on physical Android hardware without network dependency:

```
                          NATIVE ANDROID KOTLIN APP
                                      │
               ┌──────────────────────┴──────────────────────┐
               │                                             │
      android.media.AudioRecord                     View.onTouchEvent
   (16 kHz PCM Audio Buffer)                   (MotionEvent x, y, t_ms)
               │                                             │
               ▼                                             ▼
    Kotlin Acoustic Extractor                   Kotlin Kinematic Extractor
   (Pitch Jitter, Shimmer, HNR)               (Velocity, Accel, Jerk, Tremor)
               │                                             │
               ▼                                             ▼
    22 Acoustic Features Vector                   9 Dynamic Kinematic Vector
               │                                             │
               ▼                                             ▼
   ONNX Runtime for Android                    ONNX Runtime for Android
   (oxford_voice_rf.onnx)                      (pahaw_handwriting_rf.onnx)
               │                                             │
               ▼                                             ▼
     Raw Voice Probability                       Raw Handwriting Probability
               │                                             │
               ▼                                             ▼
    Platt Sigmoid Calibrator                   Platt Sigmoid Calibrator
    P_voice ∈ (0.0, 1.0)                       prob_platt_sigmoid_nested
               │                                             │
               └──────────────────────┬──────────────────────┘
                                      │
                                      ▼
                        BAYESIAN LOGIT FUSION SCORING
                                      │
                                      ▼
                       PARKINSON'S SCREENING RISK SCORE
```

### 3.1 Model Export to ONNX Runtime
To embed the frozen scikit-learn models (`exp_v1_rf.joblib` and `exp_h1_rf.joblib`) inside Android:
1. Export model pipelines to ONNX format using `skl2onnx`:
   ```python
   from skl2onnx import convert_sklearn
   from skl2onnx.common.data_types import FloatTensorType

   initial_type = [('float_input', FloatTensorType([None, 9]))]
   onnx_model = convert_sklearn(pipe_handwriting, initial_types=initial_type)
   with open("pahaw_handwriting_rf.onnx", "wb") as f:
       f.write(onnx_model.SerializeToString())
   ```
2. Include `.onnx` model files in `app/src/main/assets/`.
3. Execute on-device inference via the official `com.microsoft.onnxruntime:onnxruntime-android` dependency.
