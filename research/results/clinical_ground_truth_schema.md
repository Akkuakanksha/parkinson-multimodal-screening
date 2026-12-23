# Clinical Ground Truth Schema Specification

**Date:** August 28, 2026  
**Protocol Phase:** Independent Clinical Assessment & Ground Truth Architecture  
**Key Requirement:** Clinical labels MUST originate independently from qualified clinical evaluations without clinician exposure to ML outputs.

---

## 1. Clinical Ground Truth Database Schema

```sql
CREATE TABLE clinical_assessments (
    assessment_id VARCHAR(64) PRIMARY KEY,
    study_participant_id VARCHAR(64) NOT NULL,
    session_id VARCHAR(64) NOT NULL,
    assessment_timestamp DATETIME NOT NULL,
    assessor_id VARCHAR(64) NOT NULL,
    assessor_role VARCHAR(32) CHECK(assessor_role IN ('NEUROLOGIST', 'CLINICAL_RESEARCHER', 'STUDY_COORDINATOR')),
    
    -- Primary Diagnostic Category
    diagnostic_category VARCHAR(32) CHECK(diagnostic_category IN ('CONTROL', 'PD', 'PRODROMAL', 'OTHER_NEUROLOGICAL', 'UNCERTAIN')),
    
    -- Clinical Motor Rating Scales
    updrs_iii_motor_score INTEGER CHECK(updrs_iii_motor_score BETWEEN 0 AND 108),
    hoehn_yahr_stage REAL CHECK(hoehn_yahr_stage IN (0.0, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0)),
    medication_state VARCHAR(32) CHECK(medication_state IN ('ON_MEDICATION', 'OFF_MEDICATION', 'NA_CONTROL')),
    disease_duration_years REAL,
    
    -- Blinded Protocol Controls
    blinded_to_ml_prediction BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (study_participant_id) REFERENCES participants(study_participant_id)
);
```

---

## 2. Blinded Assessment Protocol

1. **Separation of Interfaces**: The participant screening UI (`PARTICIPANT_APP`) and the clinician portal (`CLINICAL_ASSESSMENT_PORTAL`) operate as separate software modules.
2. **Zero ML Label Influence**: Clinicians log into the Clinical Assessment Portal using unique clinician credentials, locate the `session_id`, and record UPDRS scores and diagnostic labels. The portal **never renders ML screening scores** to the clinician during assessment entry.
