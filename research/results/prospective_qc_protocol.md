# PROSPECTIVE QUALITY CONTROL PROTOCOL

**Protocol Version:** `v2.0-frozen`  
**Quality Control Engine:** `AssessmentSafetyLayer`  

---

## 1. Quality Control Rules & Thresholds

```text
                                Acquisition Input
                                        ↓
               ┌────────────────────────┴────────────────────────┐
               ▼                                                 ▼
        Voice Stream                                     Handwriting Stream
 (44.1 kHz 16-bit PCM)                           (Touchscreen x,y,t points)
               ↓                                                 ↓
      RMS >= 0.01 Check                                Touch Points >= 15 Check
 Clipping Ratio <= 0.01 Check                     Monotonic Timestamp Check
               ↓                                                 ↓
   ┌───────────┴───────────┐                         ┌───────────┴───────────┐
   ▼                       ▼                         ▼                       ▼
PASS                     FAIL                       PASS                   FAIL
↓                         ↓                         ↓                       ↓
VALID_RESULT     UNABLE_TO_ASSESS                  VALID_RESULT    UNABLE_TO_ASSESS
                 (Prob = None)                                     (Prob = None)
```

---

## 2. Invalid Input Output Enforcement
If any quality control rule fails:
* Safety state is set to `'UNABLE_TO_ASSESS'`
* Calibrated probability is returned as `None` (null)
* Screening risk category is suppressed
* Operator is instructed to re-acquire recording
