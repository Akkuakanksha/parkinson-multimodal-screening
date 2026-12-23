# REAL PARTICIPANT DATA DICTIONARY

**Protocol Version:** `v2.0-frozen`  
**Database File:** `research_data/research_clinical.db`  

---

## Field Specifications

### 1. Participant Entity (`participants`)
* `study_participant_id`: String (PK). Pseudonymous identifier (`PILOT-XXXXXX-hash`).
* `created_timestamp`: ISO 8601 UTC timestamp.
* `status`: String (`ACTIVE`, `WITHDRAWN`, `DELETED`).
* `split_group`: String (`DEV`, `TRAIN`, `VAL`, `LOCKED_TEST`).
* `study_mode`: String (`PILOT`, `SUPERVISED_PILOT`, `RESEARCH`).

### 2. Session Entity (`sessions`)
* `session_id`: String (PK). Format `SESSION-XXXXXX`.
* `study_participant_id`: String (FK).
* `session_timestamp`: ISO 8601 UTC timestamp.
* `device_id_hash`: SHA-256 hash of device hardware identifier.
* `session_stage`: Enum (`COLLECTING`, `QUALITY_CHECKED`, `CLINICAL_ASSESSMENT_PENDING`, `CLINICAL_ASSESSMENT_LOCKED`, `VALIDATION_READY`, `LOCKED_TEST`).

### 3. Modality Recordings (`voice_recordings`, `handwriting_recordings`)
* `rms_energy`: Float. Voice RMS acoustic energy.
* `clipping_ratio`: Float. Fraction of clipped samples.
* `points_count`: Integer. Number of dynamic touch points ($x,y,t$).
* `safety_state`: Enum (`VALID_RESULT`, `UNABLE_TO_ASSESS`).

### 4. Clinical Ground Truth (`clinical_assessments`)
* `assessment_id`: String (PK). `ASSESS-{session_id}`.
* `diagnostic_category`: Enum (`PD`, `CONTROL`, `PRODROMAL`, `OTHER_NEUROLOGICAL`).
* `updrs_iii_motor_score`: Integer (0-108). MDS-UPDRS Part III score.
* `hoehn_yahr_stage`: Float (0.0-5.0). Hoehn & Yahr clinical stage.
* `blinded_to_ml_prediction`: Boolean (`TRUE`).
* `assessment_locked`: Boolean (`TRUE`).
