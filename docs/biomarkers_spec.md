# Digital Biomarkers Technical Specification

## 1. Overview

This document details the mathematical definitions, signals, extraction methods, and measurement units for all digital biomarkers extracted in the project. Every biomarker specified is strictly reproducible from standard smartphone hardware.

---

## 2. Acoustic Voice Digital Biomarkers

**Input Signal:** $s(t)$, raw audio waveform sampled at 44.1 kHz, 16-bit uncompressed PCM mono, capturing 3–5 seconds of sustained vowel phonation (/a/).

### 2.1 Fundamental Frequency ($F_0$) & Pitch Dynamics
- **Mean $F_0$ (Hz):** Average fundamental vocal fold vibration frequency.
- **Std $F_0$ (Hz):** Standard deviation of pitch, measuring vocal tremor/instability.
- **Min $F_0$ / Max $F_0$ (Hz):** Pitch range boundaries during sustained phonation.

### 2.2 Micro-Instability & Micro-Perturbation Features
- **Jitter (Local, %):** Cycle-to-cycle variation of fundamental periods $T_i$:
  $$\text{Jitter}_{\text{local}} = \frac{\frac{1}{N-1}\sum_{i=1}^{N-1} |T_i - T_{i+1}|}{\frac{1}{N}\sum_{i=1}^{N} T_i} \times 100$$
- **Jitter (Absolute, $\mu s$):** Absolute cycle-to-cycle period difference in microseconds.
- **RAP (Relative Average Perturbation, %):** 3-period perturbation factor:
  $$\text{RAP} = \frac{\frac{1}{N-2}\sum_{i=2}^{N-1} \left| T_i - \frac{T_{i-1} + T_i + T_{i+1}}{3} \right|}{\frac{1}{N}\sum_{i=1}^N T_i} \times 100$$
- **PPQ5 (Five-Point Period Perturbation Quotient, %):** 5-period smoothed pitch instability index.
- **Shimmer (Local, %):** Cycle-to-cycle amplitude variation $A_i$:
  $$\text{Shimmer}_{\text{local}} = \frac{\frac{1}{N-1}\sum_{i=1}^{N-1} |A_i - A_{i+1}|}{\frac{1}{N}\sum_{i=1}^{N} A_i} \times 100$$
- **Shimmer (dB):** Logarithmic scale cycle amplitude variation:
  $$\text{Shimmer}_{\text{dB}} = \frac{1}{N-1} \sum_{i=1}^{N-1} \left| 20 \log_{10} \left( \frac{A_{i+1}}{A_i} \right) \right|$$
- **APQ3 / APQ5 (Amplitude Perturbation Quotient, %):** 3-point and 5-point amplitude perturbation quotients.

### 2.3 Noise & Spectral Energy Features
- **Harmonics-to-Noise Ratio (HNR, dB):** Ratio of harmonic acoustic energy to turbulent noise energy:
  $$\text{HNR} = 10 \log_{10} \left( \frac{E_{\text{harmonic}}}{E_{\text{noise}}} \right)$$
- **Noise-to-Harmonics Ratio (NHR):** Inverse ratio indicating breathiness and acoustic roughness.
- **MFCCs 1–13 (Mel-Frequency Cepstral Coefficients):** Spectral envelope shape descriptors extracted using a 25 ms frame size and 10 ms hop length.
- **MFCC Delta & Delta-Delta Coefficients:** Dynamic velocity and acceleration of cepstral envelope features across time.

---

## 3. Touch Kinematic Digital Biomarkers

**Input Signal:** Time-series touchscreen samples $S = \{(x_i, y_i, t_i)\}_{i=1}^M$, where $x_i, y_i$ are pixel coordinates and $t_i$ is timestamp in milliseconds.

### 3.1 Kinematic Velocity, Acceleration, and Jerk
Given continuous position vector $\mathbf{r}(t) = [x(t), y(t)]^T$:

1. **Tangential Velocity $v(t)$ (pixels/ms):**
   $$v_i = \frac{\sqrt{(x_{i+1} - x_i)^2 + (y_{i+1} - y_i)^2}}{t_{i+1} - t_i}$$
   - **Metrics Extracted:** Mean Velocity ($\mu_v$), Std Velocity ($\sigma_v$), Max Velocity ($v_{\max}$).

2. **Tangential Acceleration $a(t)$ (pixels/ms$^2$):**
   $$a_i = \frac{v_{i+1} - v_i}{t_{i+1} - t_i}$$
   - **Metrics Extracted:** Mean Acceleration ($\mu_a$), Std Acceleration ($\sigma_a$).

3. **Jerk $j(t)$ (pixels/ms$^3$):** Third derivative of position, measuring movement smoothness:
   $$j_i = \frac{a_{i+1} - a_i}{t_{i+1} - t_i}$$
   - **Normalized Jerk Index (Dimensionless):**
     $$\text{NJ} = \sqrt{\frac{1}{2} \int_{t_0}^{t_1} j(t)^2 dt \times \frac{(t_1 - t_0)^5}{L^2}}$$
     where $L$ is total path length. Higher NJ indicates dysmetria and movement arrest.

### 3.2 Spatial & Geometric Distortions (Archimedean Spiral Analysis)
Ideal Archimedean spiral equation in polar coordinates:
$$R_{\text{ideal}}(\theta) = a + b\theta$$

1. **Radial Error Variance ($\sigma_r^2$, pixels$^2$):**
   $$\Delta r_i = |r_i - (a + b \theta_i)|$$
   - **Mean Radial Deviation ($\mu_{\Delta r}$):** Average deviation from smooth spiral progression.
   - **Radial Variance ($\sigma_{\Delta r}^2$):** Measure of spatial tremor and irregular trajectory control.

2. **Velocity Modulations & Arrest Unsteadiness:**
   - **Number of Velocity Inversions (NVI):** Count of zero-crossings in acceleration $a(t) = 0$, reflecting micro-pauses and hesitations.
   - **Pause Duration Ratio ($R_{\text{pause}}$):** Total time duration where $v(t) < 0.05 \text{ pixels/ms}$ divided by total trial duration.

### 3.3 Tremor Spectral Power Analysis
Applying Discrete Fourier Transform (DFT) to velocity time series $v(t)$:
1. **Peak Tremor Frequency $f_{\text{tremor}}$ (Hz):** Frequency corresponding to maximum spectral power density within the sub-motor band (3.0 – 10.0 Hz).
2. **Relative Tremor Band Power ($P_{\text{tremor}}$):**
   $$P_{\text{tremor}} = \frac{\int_{3.0}^{10.0} S_{vv}(f) df}{\int_{0}^{f_{\text{Nyquist}}} S_{vv}(f) df}$$
