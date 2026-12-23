# PHYSICAL ANDROID DEVICE TESTING PROTOCOL

**Server Host IP:** `10.208.115.181:8000`  
**Network Requirements:** Smartphone and Server Host PC on identical local Wi-Fi subnet.  

---

## Testing Protocol Steps

1. **Pre-Requisite Check:** Launch backend server using `.\venv\Scripts\python.exe -m uvicorn mobile_app.main:app --host 0.0.0.0 --port 8000`.
2. **Permission Check:** Verify `RECORD_AUDIO` prompt appears on first launch of Voice Screen.
3. **Enrollment Check:** Confirm `POST /api/supervised/enroll` issues valid `PILOT-XXXXXX-hash` and `SESSION-XXXXXX` IDs.
4. **Voice Acquisition Check:** Record 3-sec sustained vowel `/a/`. Confirm live RMS & clipping check. Confirm temporary PCM file is zeroed.
5. **Handwriting Touchscreen Check:** Draw spiral on touchscreen canvas. Confirm $\ge 15$ points and monotonic timestamps.
6. **Blinding Barrier Check:** Confirm app displays Waiting Screen until clinician logs into `http://10.208.115.181:8000/clinician` and locks the assessment.
7. **Result Display Check:** Confirm screening indication (`LOWER`, `INTERMEDIATE`, `ELEVATED`) displays non-diagnostic disclaimer.
