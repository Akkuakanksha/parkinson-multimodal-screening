# CLINICAL GROUND TRUTH COLLECTION PROTOCOL REPORT

**Protocol Version:** `v2.0-frozen`  
**Security & Blinding Status:** `SERVER-SIDE CLINICIAN BLINDING ACTIVE`  
**Assessment Locking:** `ENFORCED (assessment_locked = TRUE)`  

---

## 1. Clinician Blinding Architecture

To prevent clinician bias during prospective ground-truth acquisition, the server enforces strict server-side blinding:

```text
Clinician Assessment Form Submitted (UPDRS-III, H&Y Stage, Diagnostic Category)
                        ↓
Database Storage (`clinical_assessments` table, `blinded_to_ml_prediction = TRUE`)
                        ↓
Lock Release Barrier (`assessment_locked = TRUE`)
                        ↓
Multimodal ML Prediction Released to Clinician Dashboard
```

The clinician is **STRICTLY BLINDED** to:
1. Voice model probability
2. Handwriting model probability
3. Fused Monte Carlo calibrated probability
4. Risk category (`LOWER`, `INTERMEDIATE`, `ELEVATED`)
5. Model confidence interval & uncertainty metrics

---

## 2. Standardized Clinical Data Schema

Every clinical evaluation records:

| Field Name | Type | Protocol Constraint / Acceptable Values |
| :--- | :--- | :--- |
| `assessment_id` | String | Format: `ASSESS-{session_id}` |
| `session_id` | String | Foreign key to `sessions.session_id` |
| `study_participant_id` | String | Format: `PILOT-XXXXXX-hash` |
| `assessor_id` | String | Pseudonymous clinician identifier (e.g., `DOC-001`) |
| `assessor_role` | String | Default: `'NEUROLOGIST'` |
| `diagnostic_category` | String | Enum: `['PD', 'HEALTHY_CONTROL', 'OTHER_PARKINSONISM']` |
| `updrs_iii_motor_score` | Integer | Range: `0` to `108` (MDS-UPDRS Part III) |
| `hoehn_yahr_stage` | Float | Enum: `[0.0, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0]` |
| `medication_state` | String | Enum: `['ON_MEDICATION', 'OFF_MEDICATION', 'NA_CONTROL']` |
| `blinded_to_ml_prediction` | Boolean | Default: `TRUE` |
| `assessment_locked` | Boolean | Default: `TRUE` (Set immediately upon form submission) |

---

## 3. Modification Lock & Audit Logging

Once submitted, clinical assessments are immutably locked (`assessment_locked = TRUE`). Modifications require an auditable administrative protocol log (`INSERT INTO audit_logs`).
