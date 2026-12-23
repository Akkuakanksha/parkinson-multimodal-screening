# PROSPECTIVE PROTOCOL DEVIATION MANAGEMENT PLAN

**Protocol Version:** `v2.0-frozen`  
**Logging Mechanism:** REST API (`POST /api/supervised/deviation`) & Python Helper (`record_protocol_deviation`)

---

## 1. Deviation Handling & Corrective Action Workflow

1. Operator identifies procedural anomaly (vowel task interruption, acoustic noise spike, touch latency latency, partial recording).
2. Operator submits deviation log via API or portal.
3. System assigns unique identifier (`DEV-XXXXXX`), timestamps event, records severity (`MINOR`, `MODERATE`, `CRITICAL`), and logs audit entry.
4. Corrective action is executed (re-acquire session, invalidate session, or escalate to Principal Investigator).
5. All deviation records are preserved in `protocol_deviations` table for final validation reporting.
