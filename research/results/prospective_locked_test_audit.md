# PROSPECTIVE LOCKED TEST-SET WORKFLOW AUDIT

**Protocol Version:** `v2.0-frozen`  
**Test Set Assignment:** `LOCKED_TEST`  
**Isolation Guarantee:** `COMPLETE (Model scripts strictly blocked from test ground truth)`

---

## 1. Locked Test-Set Workflow & Hash Assignment

The prospective pilot enforces formal locked-test protection. Participants designated as `LOCKED_TEST` are completely inaccessible to analytical model scripts during data collection.

```text
Participant Enrolled -> Deterministic Hash Partitioning (seed=42)
                                ↓
        ┌───────────────────────┴───────────────────────┐
        ▼                                               ▼
DEV Cohort (`split_group = 'DEV'`)            LOCKED_TEST Cohort (`split_group = 'LOCKED_TEST'`)
   (Used for development analysis)               (STRICTLY BLINDED & INACCESSIBLE TO MODEL SCRIPTS)
```

---

## 2. Inaccessibility Matrix

| Pipeline Stage | Development Cohort | Locked Test-Set Cohort | Isolation Enforcement |
| :--- | :--- | :--- | :--- |
| **Model Retraining** | Allowed (Historic) | **FORBIDDEN** | Hash Partition Filter |
| **Feature Selection** | Allowed (Historic) | **FORBIDDEN** | Hash Partition Filter |
| **Calibration Fitting** | Out-of-fold fit | **FORBIDDEN** | Sigmoidal lock |
| **Fusion Weighting** | Pre-specified | **FORBIDDEN** | `mc_fusion_v1.0` lock |
| **Threshold Tuning** | Fixed ($0.35/0.65$) | **FORBIDDEN** | Threshold lock |
| **Unblinding Analysis** | Open | **BLINDED** | Unblinded only after prospective endpoint completion |

---

## 3. Real Participant Test-Set Status

* **Real Locked Test Participants Enrolled:** `0` (Prospective ready).
* **Development Locked Test Records:** `103` (From development split isolation audit).
