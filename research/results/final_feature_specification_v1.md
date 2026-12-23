# Final Feature Specification v1 (Frozen)

**Version:** v1.0-frozen  
**Date:** August 28, 2026  

This document serves as the authoritative, frozen specification for all digital features evaluated and deployed in the Parkinson's research screening pipeline.

## 1. Touchscreen Kinematic Features (x,y,t Only)
- `mean_velocity`: Average stroke speed across valid touch events ($x, y, t$). Classified: **DEPLOYABLE**.
- `std_velocity`: Standard deviation of velocity profile. Classified: **DEPLOYABLE**.
- `max_velocity`: Maximum instantaneous velocity. Classified: **DEPLOYABLE**.
- `mean_acceleration`: Average magnitude of stroke acceleration. Classified: **DEPLOYABLE**.
- `std_acceleration`: Standard deviation of stroke acceleration. Classified: **DEPLOYABLE**.
- `normalized_jerk`: Dimensionless normalized jerk metric measuring stroke smoothness. Classified: **DEPLOYABLE**.
- `hesitation_pause_ratio`: Proportion of total task duration spent in low-velocity hesitation pauses ($v < 0.1 \mu_v$). Classified: **DEPLOYABLE**.
- `peak_tremor_freq_hz`: Dominant frequency peak in the 3–10 Hz tremor band. Classified: **DEPLOYABLE**.
- `tremor_band_power`: Integrated power spectrum density within the 3–10 Hz range. Classified: **DEPLOYABLE**.

## 2. Acoustic Voice Features (Oxford 22 Baseline)
- Fundamental Frequency: `MDVP:Fo(Hz)`, `MDVP:Fhi(Hz)`, `MDVP:Flo(Hz)`. Classified: **DEPLOYABLE**.
- Jitter Metrics: `MDVP:Jitter(%)`, `MDVP:Jitter(Abs)`, `MDVP:RAP`, `MDVP:PPQ`, `Jitter:DDP`. Classified: **DEPLOYABLE**.
- Shimmer Metrics: `MDVP:Shimmer`, `MDVP:Shimmer(dB)`, `Shimmer:APQ3`, `Shimmer:APQ5`, `MDVP:APQ`, `Shimmer:DDA`. Classified: **DEPLOYABLE**.
- Noise & Non-Linear Metrics: `NHR`, `HNR`, `RPDE`, `DFA`, `spread1`, `spread2`, `D2`, `PPE`. Classified: **DEPLOYABLE**.

## 3. Excluded Hardware Metrics
- `pressure`, `pen_azimuth`, `pen_altitude`, `smart-pen measurements`: Excluded due to hardware non-reproducibility on standard consumer smartphones. Classified: **EXCLUDED**.
