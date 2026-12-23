# Data Governance & Role-Based Access Control Plan

**Date:** August 28, 2026  
**Protocol Phase:** Data Governance, RBAC, and System Audit Specification  
**Objective:** Define strict security roles, permission matrices, and audit logging for research data.

---

## 1. Role-Based Access Control (RBAC) Matrix

| User Role | Pseudonymous Research Data | Clinical Ground Truth Entry | PII Linkage Vault | ML Predictions Access | Audit Log Access |
|---|---|---|---|---|---|
| **PARTICIPANT** | Own Session Scores | NO | Own Profile | Own Screening Score | NO |
| **RESEARCHER** | **FULL (Read/Export)** | Read Only | **BLOCKED (Zero PII)** | FULL Access | Read Only |
| **CLINICIAN** | Read Assigned | **FULL (Write/Edit)** | Assigned PII Only | **BLOCKED during entry** | NO |
| **ADMINISTRATOR** | System Maintenance | NO | Admin Access | System Maintenance | **FULL (Read/Audit)** |

---

## 2. Audit Trail Logging

Every data action is logged to an immutable SQLite audit table (`audit_logs`):
- `timestamp`, `user_id`, `role`, `action_type` (`PARTICIPANT_CREATED`, `CONSENT_RECORDED`, `SESSION_CREATED`, `CLINICAL_ASSESSMENT_SAVED`, `DATA_EXPORTED`, `WITHDRAWAL_EXECUTED`), `target_participant_id`.
