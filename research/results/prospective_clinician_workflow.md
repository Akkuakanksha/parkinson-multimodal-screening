# PROSPECTIVE CLINICIAN WORKFLOW SPECIFICATION

**Protocol Version:** `v2.0-frozen`  
**Clinician Portal URL:** `http://<host>:8000/clinician`  
**Blinding Mode:** `SERVER-SIDE DOUBLE BLIND`

---

## 1. Blinding & Assessment Submission Workflow

1. Clinician selects pending participant session.
2. Clinician records clinical ground-truth evaluation:
   - Diagnostic Category (`PD`, `CONTROL`, `PRODROMAL`, `OTHER_NEUROLOGICAL`)
   - MDS-UPDRS Part III Motor Score (Range 0-108)
   - Hoehn & Yahr Clinical Stage (Range 0.0-5.0)
3. Clinician submits form. Server sets `blinded_to_ml_prediction = TRUE` and `assessment_locked = TRUE`.
4. Server releases calibrated multimodal prediction and non-diagnostic risk category (`LOWER`, `INTERMEDIATE`, `ELEVATED`).
5. Post-submission edits are blocked by server-side database locking.
