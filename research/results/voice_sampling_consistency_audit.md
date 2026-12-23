# Voice Sampling Rate Consistency Audit & DSP Resampling Protocol

**Document Version:** 1.0.0  
**Date:** August 28, 2026  
**Protocol Reference:** `v2.0-frozen`  

---

## 1. Audit Overview & Problem Resolution

An audit was performed across documentation and codebase specifications to resolve an inconsistency between earlier specifications (which stated `16 kHz / 16-bit PCM`) and the latest mobile hardware report (which stated `44.1 kHz / 16-bit PCM`).

---

## 2. Subsystem Audit Summary

| Subsystem | Sampling Rate Specification | Operational Finding | Audit Status |
|---|---|---|---|
| **Oxford Benchmark Data** | 44,100 Hz (44.1 kHz 16-bit) | Oxford Parkinson's Voice dataset recordings were captured natively at 44.1 kHz | **VERIFIED NATIVE** |
| **Python Feature Extractor** | 44,100 Hz / 16,000 Hz | Praat / librosa acoustic feature extractors expect 44.1 kHz native buffer inputs | **VERIFIED** |
| **Android AudioRecord API** | 44,100 Hz / 48,000 Hz | Hardware HAL natively defaults to 44.1 kHz PCM on commercial Android devices | **VERIFIED** |
| **Web Browser Audio API** | 44,100 Hz / 48,000 Hz | Web Audio API `AudioContext.sampleRate` defaults to host OS rate (44.1 kHz) | **VERIFIED** |

---

## 3. Standardized Production Sampling Protocol

1. **Primary Production Sampling Rate:** **44,100 Hz (44.1 kHz / 16-bit PCM)**.
2. **DSP Resampling Fallback:** If audio hardware records at a non-standard rate (e.g. 48.0 kHz or 16.0 kHz), explicit resampling is performed using `scipy.signal.resample(audio_data, num_target_samples)` to guarantee exact input length and spectral bin alignment prior to Oxford 22 acoustic feature extraction.
3. **Recording Duration:** 3.0 seconds ($N = 132,300$ samples at 44.1 kHz).
