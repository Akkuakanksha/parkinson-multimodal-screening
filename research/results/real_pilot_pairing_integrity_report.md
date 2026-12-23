# Real Pilot Session Pairing Integrity Report

**Document Version:** 1.0.0 (`v2.0-frozen`)  
**Date:** August 28, 2026  
**Module Reference:** `research_data/storage.py` (`assert_session_pairing`)  

---

## 1. Multimodal Session Linkage Specification

Every multimodal session recorded in the prospective pilot database (`research_clinical.db`) MUST enforce strict participant-level and session-level linkage integrity across voice and handwriting acquisition modalities:

$$\text{voice.study\_participant\_id} == \text{handwriting.study\_participant\_id}$$
$$\text{voice.session\_id} == \text{handwriting.session\_id}$$

---

## 2. Programmatic Rejection Rules

1. **Cross-Participant Rejection:** If `voice.study_participant_id != handwriting.study_participant_id`, the system triggers `ValueError("Cross-participant pairing rejected")` and halts multimodal score calculation.
2. **Cross-Session Rejection:** If `voice.session_id != handwriting.session_id`, the system triggers `ValueError("Cross-session pairing rejected")` and halts score calculation.
3. **Orphaned Record Rejection:** Single-modality recordings without a corresponding paired modality entry in the same session remain flagged as `INCOMPLETE` and cannot transition to `CLINICAL_ASSESSMENT_LOCKED` or `ML_PREDICTION`.

---

## 3. Auditing & Storage Assertions

All pairing verification events are validated via `verify_session_pairing(session_id)` and logged to `audit_logs` with UTC timestamps, session identifiers, and participant pseudonyms.
