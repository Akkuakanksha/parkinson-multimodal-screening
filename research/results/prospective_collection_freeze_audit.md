# PROSPECTIVE COLLECTION FREEZE PROTECTION AUDIT

**Protocol Version:** `v2.0-frozen`  
**Software Version:** `2.0.0`  
**Freeze Execution Date:** 2026-08-28  
**Audit Decision:** `FROZEN SYSTEM INTEGRITY VERIFIED`

---

## 1. Frozen Model Cryptographic Hashes

To ensure absolute scientific reproducibility during prospective data collection, all machine learning weights, calibration parameters, feature extraction algorithms, and fusion weights have been cryptographically hashed and verified against `research/results/frozen_pilot_model_manifest.json`:

| Module | Version | Cryptographic SHA-256 Hash | Verification Status |
| :--- | :--- | :--- | :--- |
| **Voice Model** | `exp_v1_rf_v2.0` | `aee8c8f28a0231e1c1be02ed16a87d200b1f3eb4107250cb9702b13ea3f06ccb` | **MATCH (FROZEN)** |
| **Handwriting Model** | `exp_h1_rf_v2.0` | `d3568c34ad6020f793af85913f251a32119754d9e7c3b77cade9f91f1abd22ef` | **MATCH (FROZEN)** |
| **System Manifest** | `v2.0-frozen` | `01e2272b4725947cc5bc3427479b688b2bdf599c65dfde4e91659c3b33bed620` | **MATCH (FROZEN)** |

---

## 2. Frozen Configuration Parameters

* **Voice Feature Set:** Oxford 22 smartphone-reproducible features (`oxford_22_v2.0`), 44.1 kHz 16-bit PCM.
* **Handwriting Feature Set:** Touchscreen $x(t), y(t), timestamp$ dynamic kinematic features (9 features). Pressure, pen azimuth, altitude strictly excluded.
* **Platt Sigmoid Calibration:** Logit transformation fit exclusively on out-of-fold cross-validation development set.
* **Monte Carlo Uncertainty Fusion:** Logit-normal sampling (`seed=42`, `num_samples=10000`, `sigma_voice=0.08`, `sigma_handwriting=0.08`).
* **Screening Thresholds:** Lower indication = `0.35`, Elevated indication = `0.65`.

---

## 3. Automated Refusal & Modification Protection

The system includes automated guards (`verify_frozen_manifest_integrity()`) that raise a `RuntimeError` if model weights or manifest configurations are altered during prospective data collection.
