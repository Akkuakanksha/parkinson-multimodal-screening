# Real Pilot User Flow Specification

**Document Version:** 1.0.0  
**Date:** August 28, 2026  

---

## 1. User & Clinician Journey Map

```
1. PARTICIPANT ENROLLMENT & CONSENT
   - Informed consent presentation (Mode B Research)
   - Consent acknowledgement & pseudonymous ID assignment (PILOT-XXXXXX-hash)
   - Session creation (study_mode = SUPERVISED_PILOT, stage = COLLECTING)

2. VOICE ACQUISITION TASK
   - Microphone permission check
   - Instruction presentation
   - Audio capture via smartphone microphone
   - Feature extraction (Oxford 22 features)
   - Immediate raw audio buffer zeroing / deletion
   - Quality check evaluation (RMS >= 0.01, clipping <= 1%)
   - If quality fails -> Return UNABLE TO ASSESS, halt numerical scoring

3. HANDWRITING ACQUISITION TASK
   - Touchscreen spiral tracing task
   - Capture strictly x, y, t coordinates (pressure/azimuth/altitude stripped)
   - Kinematic feature extraction (9 dynamic features)
   - Quality check evaluation (points >= 15, monotonic timestamps)
   - If quality fails -> Return UNABLE TO ASSESS, halt numerical scoring

4. CLINICIAN ASSESSMENT & SERVER-SIDE LOCKING
   - Independent clinical evaluation by neurologist (UPDRS-III, Hoehn & Yahr)
   - Assessment saved & locked (assessment_locked = TRUE, blinded_to_ml_prediction = TRUE)
   - Session stage transitions to CLINICAL_ASSESSMENT_LOCKED

5. MULTIMODAL ML PREDICTION & SCREENING INDICATION
   - Server releases ML prediction post-lock
   - Execute mc_fusion_v1.0 (Monte Carlo Uncertainty Fusion, seed=42)
   - Calculate probability distribution stats (mean, median, std, 2.5%, 97.5%)
   - Assign non-diagnostic category (LOWER / INTERMEDIATE / ELEVATED SCREENING INDICATION)
   - Present non-diagnostic medical disclaimer

6. SESSION COMPLETION & PARTICIPANT LOCK
   - Session stage transitions to LOCKED_TEST
   - Audit log entry recorded
```
