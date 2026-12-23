# Android Voice Capture Specification

**Date:** August 28, 2026  
**Protocol Phase:** Native Android Audio Capture & Voice Signal Quality Specification  
**Sensor Subsystem:** Smartphone Microphone (`android.media.AudioRecord`)  
**Target Task:** 3-Second Sustained Vowel /a/ Phonation

---

## 1. Hardware & Audio Capture Configuration

| Parameter | Value | Rationale & Pipeline Compatibility |
|---|---|---|
| **Audio Source** | `MediaRecorder.AudioSource.MIC` | Direct unprocessed microphone input stream |
| **Sampling Frequency** | `16000 Hz` (16 kHz) | Matches Praat / Oxford voice acoustic feature pipeline |
| **Channel Config** | `AudioFormat.CHANNEL_IN_MONO` | Single-channel mono recording |
| **Encoding Format** | `AudioFormat.ENCODING_PCM_16BIT` | 16-bit linear PCM signed integers ($\pm 32767$) |
| **Buffer Size** | `AudioRecord.getMinBufferSize(...)` | Minimum hardware buffer size (~2048 bytes) |
| **Target Sample Count** | `48,000 samples` | Exactly 3.0 seconds duration ($16000 \text{ Hz} \times 3 \text{ s}$) |

---

## 2. Signal Quality & Safety Validation

Before feeding recorded PCM audio into the 22 acoustic feature extraction pipeline, the `VoiceCaptureEngine` executes strict signal validation:

### 2.1 RMS Energy & Silence Detection
$$\text{RMS} = \sqrt{\frac{1}{N} \sum_{i=1}^{N} s_i^2}$$
- **Silence Threshold**: $\text{RMS} < 0.01$ (normalized float scale $-1.0 \dots +1.0$).
- **Action**: Reject recording as `INSUFFICIENT_DATA` / `LOW_INPUT_QUALITY`. Prompt user: *"No voice detected. Please speak louder into the microphone."*

### 2.2 Amplitude Clipping Detection
- **Clipping Criterion**: Any sample $s_i \ge 32760$ or $s_i \le -32760$.
- **Clipping Ratio**: $\text{Ratio}_{\text{clip}} = \frac{N_{\text{clipped}}}{N}$.
- **Clipping Threshold**: $\text{Ratio}_{\text{clip}} > 0.01$ ($1.0\%$ of total samples).
- **Action**: Reject recording as `LOW_INPUT_QUALITY`. Prompt user: *"Audio distortion detected. Please hold the phone slightly further away."*

### 2.3 Signal-to-Noise Ratio (SNR) Check
$$\text{SNR}_{\text{dB}} = 10 \log_{10}\left(\frac{P_{\text{signal}}}{P_{\text{noise}}}\right)$$
- **Threshold**: $\text{SNR} < 12.0 \text{ dB}$.
- **Quality Score Formula**: $\text{Score}_{\text{audio}} = \min(100, \max(0, \text{round}((\text{SNR} - 5) \times 4)))$.

---

## 3. Privacy & Memory Buffer Discard

1. Audio buffers are allocated strictly in native heap memory (`ByteArray` / `ShortArray`).
2. Once the 22 acoustic features are extracted, the array memory is zeroed out:
   ```kotlin
   java.util.Arrays.fill(pcmBuffer, 0.toShort())
   ```
3. Zero audio files or `.wav` streams are saved to external storage or transmitted over the network.
