# Participant Identity & Pseudonymization Architecture

**Date:** August 28, 2026  
**Protocol Phase:** Pseudonymization, Linkage Isolation, and Withdrawal Architecture  
**Key Goal:** Guarantee complete isolation of Personal Identifiable Information (PII) from ML research datasets.

---

## 1. Pseudonymous ID Generation & Linkage Separation

1. **Pseudonym Format**: Study identifiers are generated sequentially using cryptographically secure random padding: `STUDY-000001`, `STUDY-000002`, `STUDY-000003`.
2. **Strict PII Isolation**: Personal details (name, hospital ID, contact number) are stored in an isolated, AES-256 encrypted `PII_Linkage_Vault` accessible ONLY to authorized clinical study coordinators.
3. **ML Dataset Schema**: ML feature tables, model predictions, and CSV exports contain strictly `study_participant_id` and zero PII.

---

## 2. Participant Withdrawal & Anonymization Workflow

Upon receiving a formal participant withdrawal request (`withdraw_participant(study_participant_id)`):
1. **Status Update**: Participant record is flagged as `WITHDRAWN`.
2. **Future Collection Block**: System blocks any future session creation for the ID.
3. **Data Anonymization / Deletion**:
   - PII vault mapping is permanently destroyed.
   - Any raw biometric audio/touch buffers retained under Mode B consent are permanently erased.
   - Anonymized scalar features remain marked as `WITHDRAWN` in audit logs without identity linkage.
