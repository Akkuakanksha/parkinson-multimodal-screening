# REAL PARTICIPANT DAILY QUALITY CONTROL CHECKLIST

**Protocol Version:** `v2.0-frozen`  
**Frequency:** Daily (Beginning & End of Shift)  

---

## Daily QC Verification Steps

- [ ] **1. Server Integrity Check:** Verify `uvicorn` backend is active on port 8000 and frozen model SHA-256 hashes match manifest.
- [ ] **2. Database Status Check:** Run `python research/analysis/prospective_collection_quality_audit.py` to confirm zero orphan sessions and zero unblinded assessments.
- [ ] **3. Equipment & Smartphone Check:** Inspect smartphone touchscreen calibration, clean screen surface, and verify microphone gain settings.
- [ ] **4. Participant Enrollment Verification:** Confirm pseudonymous ID generation (`PILOT-XXXXXX-hash`) and consent logging.
- [ ] **5. Modality Pairing Assertion Check:** Verify all completed sessions have matching `voice_pid == hw_pid` and `voice_sid == hw_sid`.
- [ ] **6. Clinician Blinding Barrier Check:** Verify clinician forms remain blinded (`blinded_to_ml_prediction = TRUE`) prior to form locking.
- [ ] **7. Protocol Deviation Check:** Ensure all session interruptions or re-takes are logged via `POST /api/supervised/deviation`.
- [ ] **8. End-of-Day Backup & Logging:** Execute `export_prospective_dataset()` to archive daily session metadata.
