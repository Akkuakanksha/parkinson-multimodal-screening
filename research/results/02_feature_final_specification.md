# 02 Feature Final Specification & Classification Report

**Document Version:** 1.0.0 (`v1.0-frozen`)  
**Date:** August 28, 2026  
**Reference File:** `research/results/final_feature_specification_v1.md`

---

## 1. Feature Classification Matrix

Every digital feature in the system is explicitly categorized into one of three classifications:
1. **DEPLOYABLE**: Fully reproducible on standard smartphone hardware (iOS/Android) using $x,y,t$ touchscreen or smartphone microphone input.
2. **VALIDATION_ONLY**: Used for secondary off-line validation or benchmark comparison.
3. **EXCLUDED**: Stripped due to hardware dependency (smart-pen pressure/azimuth/altitude), metadata contamination, or non-reproducibility.

---

## 2. Dynamic Handwriting Features (Touchscreen $x,y,t$ Only)

| Feature Name | Modality | Input Variables | Units | Smartphone Reproducibility | Dataset Source | Reason for Classification | Status |
|---|---|---|---|---|---|---|---|
| `mean_velocity` | Dynamic Handwriting | $x, y, t$ | mm/s | 100% High | PaHaW | Fundamental kinematic speed indicator | **DEPLOYABLE** |
| `std_velocity` | Dynamic Handwriting | $x, y, t$ | mm/s | 100% High | PaHaW | Velocity variability measure | **DEPLOYABLE** |
| `max_velocity` | Dynamic Handwriting | $x, y, t$ | mm/s | 100% High | PaHaW | Peak movement velocity | **DEPLOYABLE** |
| `mean_acceleration` | Dynamic Handwriting | $x, y, t$ | mm/s$^2$ | 100% High | PaHaW | Motor force change indicator | **DEPLOYABLE** |
| `std_acceleration` | Dynamic Handwriting | $x, y, t$ | mm/s$^2$ | 100% High | PaHaW | Acceleration fluctuation | **DEPLOYABLE** |
| `normalized_jerk` | Dynamic Handwriting | $x, y, t$ | dimensionless | 100% High | PaHaW | Movement smoothness metric | **DEPLOYABLE** |
| `hesitation_pause_ratio` | Dynamic Handwriting | $x, y, t$ | ratio [0-1] | 100% High | PaHaW | Hesitation & arrest duration | **DEPLOYABLE** |
| `peak_tremor_freq_hz` | Dynamic Handwriting | $x, y, t$ | Hz | 100% High | PaHaW | Micro-tremor spectral peak (3-10 Hz) | **DEPLOYABLE** |
| `tremor_band_power` | Dynamic Handwriting | $x, y, t$ | power | 100% High | PaHaW | Micro-tremor spectral density | **DEPLOYABLE** |
| `pressure` | Smart-Pen | pressure sensor | N / levels | 0% Non-reproducible | Smart-Pen | Requires specialized digitizer | **EXCLUDED** |
| `pen_azimuth` | Smart-Pen | tilt sensor | deg | 0% Non-reproducible | Smart-Pen | Smart-pen hardware dependent | **EXCLUDED** |
| `pen_altitude` | Smart-Pen | tilt sensor | deg | 0% Non-reproducible | Smart-Pen | Smart-pen hardware dependent | **EXCLUDED** |

---

## 3. Acoustic Voice Features (Oxford 22 Baseline)

| Feature Name | Modality | Input Variables | Units | Smartphone Reproducibility | Dataset Source | Status |
|---|---|---|---|---|---|---|
| `MDVP:Fo(Hz)` | Acoustic Voice | Audio Buffer | Hz | High | Oxford Voice | **DEPLOYABLE** |
| `MDVP:Jitter(%)` | Acoustic Voice | Audio Buffer | % | High | Oxford Voice | **DEPLOYABLE** |
| `MDVP:Shimmer` | Acoustic Voice | Audio Buffer | ratio | High | Oxford Voice | **DEPLOYABLE** |
| `NHR` / `HNR` | Acoustic Voice | Audio Buffer | dB / ratio | High | Oxford Voice | **DEPLOYABLE** |
| `RPDE` | Acoustic Voice | Audio Buffer | ratio | High | Oxford Voice | **DEPLOYABLE** |
| `DFA` | Acoustic Voice | Audio Buffer | ratio | High | Oxford Voice | **DEPLOYABLE** |
| `spread1` / `spread2` / `PPE` | Acoustic Voice | Audio Buffer | ratio | High | Oxford Voice | **DEPLOYABLE** |

---

## 4. Freeze Declaration

> [!IMPORTANT]
> The above feature list is frozen for the real supervised pilot execution. No feature column will be added or modified based on pilot data outcomes.
