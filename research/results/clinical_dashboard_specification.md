# Clinician-Facing Blinded Portal Specification

**Date:** August 28, 2026  
**Protocol Phase:** Clinician Portal UI & Blinded Ground Truth Interface  
**Key Requirement:** Maintain clinician blinding to ML prediction outputs during assessment entry.

---

## 1. Clinician Portal User Interface Workflow

```
+-----------------------------------------------------------------------+
| CLINICAL ASSESSMENT PORTAL — BLINDED GROUND TRUTH ENTRY              |
+-----------------------------------------------------------------------+
| Participant Session Lookup: [ STUDY-000001 / SESSION-0001         ]  |
| Assessment Date: 2026-09-01                                           |
+-----------------------------------------------------------------------+
| 1. CLINICAL DIAGNOSTIC CATEGORY                                      |
|    ( ) Healthy Control   (X) Parkinson's Disease (PD)  ( ) Prodromal  |
|                                                                       |
| 2. MOTOR RATING SCALES                                                |
|    MDS-UPDRS Part III Motor Score (0-108): [ 28 ]                     |
|    Hoehn & Yahr Disease Stage:          [ 2.0 ]                   |
|    Levodopa Medication Status:          (X) ON-State  ( ) OFF-State   |
|                                                                       |
| 3. BLINDING STATUS                                                    |
|    [STATUS: ML Screening Scores HIDDEN — Blinded Protocol Active]    |
|                                                                       |
|                     [ SAVE CLINICAL GROUND TRUTH ]                    |
+-----------------------------------------------------------------------+
```

---

## 2. Unblinding Safeguards

1. The Clinical Assessment Portal API (`/api/clinical/assessment`) submits ground-truth data directly to the `clinical_assessments` table.
2. The ML probability fields are excluded from clinician GET endpoints prior to form submission.
