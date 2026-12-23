# Pilot Data Dictionary

**Date:** August 28, 2026  
**Protocol Phase:** Data Dictionary Specification  

---

## 1. Master Data Dictionary

| Variable Name | Table / Entity | Data Type | Valid Range / Categories | Description |
|---|---|---|---|---|
| `study_participant_id` | `participants` | STRING | `PILOT-XXXXXX`, `STUDY-XXXXXX` | Pseudonymous participant ID |
| `session_id` | `sessions` | STRING | `SESSION-XXXXXX` | Assessment session ID |
| `study_mode` | `participants` | STRING | `PILOT`, `RESEARCH`, `CLINICAL_VALIDATION` | Protocol mode isolation flag |
| `split_group` | `participants` | STRING | `DEV`, `TRAIN`, `VAL`, `LOCKED_TEST` | Participant-level split group |
| `diagnostic_category` | `clinical_assessments` | STRING | `CONTROL`, `PD`, `PRODROMAL`, `UNCERTAIN` | Blinded clinician ground truth |
| `updrs_iii_motor_score` | `clinical_assessments` | INTEGER | $0 \dots 108$ | MDS-UPDRS Part III motor score |
| `hoehn_yahr_stage` | `clinical_assessments` | REAL | $0.0 \dots 5.0$ | Hoehn & Yahr severity stage |
| `safety_state` | `voice_recordings` / `handwriting_recordings` | STRING | `VALID_RESULT`, `INSUFFICIENT_DATA`, `LOW_INPUT_QUALITY` | Assessment quality gate output |
| `prob_voice_calibrated` | `voice_recordings` | REAL | $9.97 \times 10^{-7} \dots 0.999999$ | Platt-calibrated voice probability |
| `prob_handwriting_calibrated` | `handwriting_recordings` | REAL | $9.97 \times 10^{-7} \dots 0.999999$ | Platt-calibrated handwriting probability |
| `prob_fused_provisional` | `ml_predictions` | REAL | $9.97 \times 10^{-7} \dots 0.999999$ | Provisional equal-weight logit probability |
