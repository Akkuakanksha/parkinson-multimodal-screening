# OPERATOR DAILY PILOT QUALITY CONTROL REPORT

**Protocol Version:** `v2.0-frozen`  
**Report Date:** 2026-08-28  
**Operator Scope:** `OPERATIONAL & DATA FLOW MANAGEMENT ONLY`

---

## 1. Live Daily Operational Summary

| Operational Metric | Today's Count | Protocol Target / Limit | Status |
| :--- | :--- | :--- | :--- |
| **Participants Enrolled Today** | `0` | Target $N=100$ total | Prospective ready |
| **Sessions Completed Today** | `0` | 1 session/participant | Prospective ready |
| **Complete Paired Sessions** | `0` | 100% paired requirement | Prospective ready |
| **Voice QC Failures** | `0` | Limit $< 5\%$ | Validated |
| **Handwriting QC Failures** | `0` | Limit $< 5\%$ | Validated |
| **Pending Clinical Assessments**| `0` | Lock required before ML release | Validated |
| **Locked Clinical Assessments** | `0` | 100% locked requirement | Validated |
| **Participant Withdrawals** | `0` | Tracked via audit log | Validated |
| **Protocol Deviations Logged** | `0` | Logged via `/api/supervised/deviation` | Validated |

---

## 2. Device & OS Distribution Tracker

* **Top Device Models:** Generic Smartphone, Android Reference Devices
* **Android OS Versions:** Android 13, Android 14
* **Microphone Configurations:** Standard Built-in Smartphone Monophonic Mic (44.1 kHz 16-bit PCM)

---

## 3. Interim Performance Metric Prohibition Notice

> **IMPORTANT CLINICAL GOVERNANCE DIRECTIVE:**  
> In accordance with Section 13 and Section 18 of the prospective pilot protocol, **ROC-AUC, Sensitivity, Specificity, Accuracy, PPV, NPV, or PR-AUC metrics MUST NOT be calculated or displayed** during ongoing prospective collection. This strictly prevents interim model tuning, operator bias, or accidental test leakage.
