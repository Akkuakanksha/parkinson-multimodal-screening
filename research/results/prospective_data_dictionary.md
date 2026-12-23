# PROSPECTIVE DATA DICTIONARY

**Protocol Version:** `v2.0-frozen`  
**Database Schema:** `research_clinical.db`  

---

## 1. Primary Entity Tables & Fields

### Table: `participants`
* `study_participant_id` (String, PK): Format `PILOT-XXXXXX-hash`. Pseudonymous participant identifier.
* `created_timestamp` (DateTime): UTC timestamp of enrollment.
* `status` (String): Enum `['ACTIVE', 'WITHDRAWN', 'DELETED']`.
* `split_group` (String): Enum `['DEV', 'TRAIN', 'VAL', 'LOCKED_TEST']`.
* `study_mode` (String): Enum `['PILOT', 'SUPERVISED_PILOT', 'RESEARCH']`.

### Table: `sessions`
* `session_id` (String, PK): Format `SESSION-XXXXXX`. Unique session identifier.
* `study_participant_id` (String, FK): Linked participant identifier.
* `session_timestamp` (DateTime): UTC session start timestamp.
* `device_id_hash` (String): Cryptographic hash of device identifier.
* `app_version` (String): Application software version (`2.0.0`).
* `status` (String): Enum `['COMPLETE', 'PARTIAL', 'INVALID', 'WITHDRAWN']`.
* `session_stage` (String): Enum `['COLLECTING', 'QUALITY_CHECKED', 'CLINICAL_ASSESSMENT_PENDING', 'CLINICAL_ASSESSMENT_LOCKED', 'VALIDATION_READY', 'LOCKED_TEST']`.

### Table: `voice_recordings`
* `recording_id` (String, PK): Unique recording identifier.
* `session_id` (String, FK): Linked session identifier.
* `study_participant_id` (String, FK): Linked participant identifier.
* `rms_energy` (Float): Root mean square acoustic energy.
* `clipping_ratio` (Float): Fraction of clipped audio samples.
* `safety_state` (String): Enum `['VALID_RESULT', 'UNABLE_TO_ASSESS']`.
* `feature_json` (Text): Oxford 22 feature vector JSON.

### Table: `handwriting_recordings`
* `recording_id` (String, PK): Unique recording identifier.
* `session_id` (String, FK): Linked session identifier.
* `study_participant_id` (String, FK): Linked participant identifier.
* `points_count` (Integer): Number of dynamic touch points recorded.
* `safety_state` (String): Enum `['VALID_RESULT', 'UNABLE_TO_ASSESS']`.
* `feature_json` (Text): 9 kinematic features JSON ($x,y,t$ only).

### Table: `clinical_assessments`
* `assessment_id` (String, PK): Format `ASSESS-{session_id}`.
* `session_id` (String, FK): Linked session identifier.
* `study_participant_id` (String, FK): Linked participant identifier.
* `assessor_id` (String): Pseudonymous clinician ID (`DOC-001`).
* `diagnostic_category` (String): Enum `['PD', 'HEALTHY_CONTROL', 'OTHER_PARKINSONISM']`.
* `updrs_iii_motor_score` (Integer): MDS-UPDRS Part III score (0-108).
* `hoehn_yahr_stage` (Float): Hoehn & Yahr clinical stage (0.0-5.0).
* `blinded_to_ml_prediction` (Boolean): Default `TRUE`.
* `assessment_locked` (Boolean): Default `TRUE`.

### Table: `protocol_deviations`
* `deviation_id` (String, PK): Format `DEV-XXXXXX`.
* `study_participant_id` (String, FK): Linked participant ID.
* `session_id` (String, FK): Linked session ID.
* `timestamp` (DateTime): UTC deviation timestamp.
* `deviation_type` (String): Protocol deviation category.
* `severity` (String): Enum `['MINOR', 'MODERATE', 'CRITICAL']`.
* `description` (Text): Detailed deviation description.
* `corrective_action` (Text): Corrective action taken.
* `operator_id` (String): Pseudonymous operator ID.
