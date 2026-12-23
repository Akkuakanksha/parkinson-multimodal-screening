# PROTOCOL DEVIATION AUDIT REPORT

**Protocol Version:** `v2.0-frozen`  
**Deviation Database Table:** `protocol_deviations`  
**API Endpoint:** `POST /api/supervised/deviation`  

---

## 1. Deviation Logging Architecture

To ensure total scientific transparency during prospective pilot data collection, all operational, acquisition, hardware, or procedural deviations are recorded in an immutable database table (`protocol_deviations`) via `record_protocol_deviation()` or REST API endpoint `/api/supervised/deviation`.

```text
Operator / System Identifies Deviation
               ↓
`POST /api/supervised/deviation` (study_id, type, severity, description, action)
               ↓
`protocol_deviations` Table Insertion & Audit Log Entry (`PROTOCOL_DEVIATION_LOGGED`)
```

---

## 2. Deviation Classification Schema

| Severity Level | Definition | Mandatory Corrective Action |
| :--- | :--- | :--- |
| **MINOR** | Non-disruptive task attempt error (e.g., initial background noise spike, participant restarted sustained vowel task). | Re-record task; log deviation. |
| **MODERATE** | Device touch latency spike or partial recording failure. | Invalidate partial recording; re-acquire session. |
| **CRITICAL** | System error, unblinded clinical access attempt, or participant withdrawal during active session. | Lock session as `INVALID` or `WITHDRAWN`; notify Principal Investigator. |

---

## 3. Logged Deviations Summary

```text
Total Logged Protocol Deviations: 0
Minor Deviations:                0
Moderate Deviations:             0
Critical Deviations:             0
Unresolved Deviations:           0
```
