# Real Pilot Data Dictionary

**Document Version:** 1.0.0  
**Date:** August 28, 2026  
**Database Reference:** `research_clinical.db` (`study_mode = 'SUPERVISED_PILOT'`)

---

## 1. Primary Entity Schemas

### 1.1 `participants` Table
- `study_participant_id` (VARCHAR(64), PK): Pseudonymous identifier (`PILOT-XXXXXX-hash`).
- `created_timestamp` (DATETIME): UTC timestamp of participant enrollment.
- `status` (VARCHAR(32)): `ACTIVE`, `WITHDRAWN`, `DELETED`.
- `split_group` (VARCHAR(32)): `DEV`, `TRAIN`, `VAL`, `LOCKED_TEST`.
- `study_mode` (VARCHAR(32)): `SUPERVISED_PILOT`.

### 1.2 `sessions` Table
- `session_id` (VARCHAR(64), PK): Pseudonymous session identifier (`SESSION-XXXXXX`).
- `study_participant_id` (VARCHAR(64), FK): Associated participant ID.
- `session_timestamp` (DATETIME): UTC session creation timestamp.
- `device_id_hash` (VARCHAR(128)): Anonymized hardware device hash.
- `app_version` (VARCHAR(32)): Software version tag (`2.0.0`).
- `status` (VARCHAR(32)): `COMPLETE`, `PARTIAL`, `INVALID`, `WITHDRAWN`.
- `session_stage` (VARCHAR(32)): State machine stage (`COLLECTING`, `QUALITY_CHECKED`, `CLINICAL_ASSESSMENT_LOCKED`, `VALIDATION_READY`, `LOCKED_TEST`).

### 1.3 `voice_recordings` Table
- `recording_id` (VARCHAR(64), PK): Recording identifier.
- `session_id` (VARCHAR(64), FK): Associated session ID.
- `study_participant_id` (VARCHAR(64), FK): Participant ID.
- `capture_timestamp` (DATETIME): Recording timestamp.
- `rms_energy` (REAL): Audio RMS energy.
- `clipping_ratio` (REAL): Audio clipping fraction.
- `safety_state` (VARCHAR(32)): `VALID_RESULT` or `UNABLE_TO_ASSESS`.
- `feature_json` (TEXT): Oxford 22 acoustic features JSON.
- `raw_prob` (REAL): Raw RF prediction.
- `calibrated_prob` (REAL): Platt-calibrated probability score.

### 1.4 `handwriting_recordings` Table
- `recording_id` (VARCHAR(64), PK): Recording identifier.
- `session_id` (VARCHAR(64), FK): Associated session ID.
- `study_participant_id` (VARCHAR(64), FK): Participant ID.
- `capture_timestamp` (DATETIME): Recording timestamp.
- `points_count` (INTEGER): Count of TouchPoints ($x, y, t$).
- `safety_state` (VARCHAR(32)): `VALID_RESULT` or `UNABLE_TO_ASSESS`.
- `feature_json` (TEXT): 9 dynamic kinematic features JSON.
- `raw_prob` (REAL): Raw RF prediction.
- `calibrated_prob` (REAL): Platt-calibrated probability score.

### 1.5 `clinical_assessments` Table
- `assessment_id` (VARCHAR(64), PK): Assessment identifier (`ASSESS-SESSION-XXXXXX`).
- `session_id` (VARCHAR(64), FK): Session ID.
- `study_participant_id` (VARCHAR(64), FK): Participant ID.
- `assessment_timestamp` (DATETIME): Assessment timestamp.
- `assessor_id` (VARCHAR(64)): Assessor ID (`DOC-XXX`).
- `diagnostic_category` (VARCHAR(32)): `CONTROL`, `PD`, `PRODROMAL`, `OTHER_NEUROLOGICAL`, `UNCERTAIN`.
- `updrs_iii_motor_score` (INTEGER): UPDRS-III motor subscore.
- `hoehn_yahr_stage` (REAL): Hoehn & Yahr clinical stage.
- `blinded_to_ml_prediction` (BOOLEAN): Defaults to `TRUE`.
- `assessment_locked` (BOOLEAN): Defaults to `TRUE`.

### 1.6 `audit_logs` Table
- `log_id` (INTEGER, PK): Auto-increment audit log ID.
- `timestamp` (DATETIME): Action timestamp.
- `user_id` (VARCHAR(64)): System or user identifier.
- `role` (VARCHAR(32)): `ADMINISTRATOR`, `RESEARCHER`, `CLINICIAN`, `PARTICIPANT`.
- `action_type` (VARCHAR(64)): Audited action string.
- `target_participant_id` (VARCHAR(64)): Associated participant ID.
