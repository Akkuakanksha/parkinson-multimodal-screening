# Mobile ML Interface Specification

**Date:** August 28, 2026  
**Protocol Phase:** Feature Parity & Mobile ML API Interface Specification  
**Target Engine:** On-Device / REST API Python-Mobile Feature Extraction Pipeline

---

## 1. Dynamic Handwriting Feature Specification (9 Frozen Features)

| Feature Name | Mathematical Formula | Mobile API Implementation | Native Units | Sampling Assumptions | Preprocessing | Tolerance |
|---|---|---|---|---|---|---|
| `mean_velocity` | $\mu_v = \frac{1}{N-1} \sum \frac{\sqrt{\Delta x^2 + \Delta y^2}}{\Delta t}$ | `np.mean(velocities)` | pixels / ms | Touch event $t_{\text{ms}}$ strictly increasing | Remove $\Delta t \le 0$ duplicates | $10^{-5}$ |
| `std_velocity` | $\sigma_v = \text{std}(v_i)$ | `np.std(velocities)` | pixels / ms | Non-uniform time steps allowed | Standard Bessel correction | $10^{-5}$ |
| `max_velocity` | $v_{\max} = \max(v_i)$ | `np.max(velocities)` | pixels / ms | Min 10 valid trajectory points | Clip extreme outliers $> 10 \mu_v$ | $10^{-5}$ |
| `mean_acceleration` | $\mu_a = \frac{1}{N-2} \sum \frac{\Delta v}{\Delta t}$ | `np.mean(accelerations)` | pixels / $\text{ms}^2$ | Central finite difference | Smooth $v(t)$ via Gaussian filter | $10^{-5}$ |
| `std_acceleration` | $\sigma_a = \text{std}(a_i)$ | `np.std(accelerations)` | pixels / $\text{ms}^2$ | Min 10 valid points | Standard Bessel correction | $10^{-5}$ |
| `normalized_jerk` | $\text{NJ} = \sqrt{\frac{1}{2} \int j(t)^2 dt \frac{T^5}{L^2}}$ | `np.sqrt(jerk_sq_integral * T**5 / L**2)` | Dimensionless | Total duration $T > 0$, path length $L > 0$ | Epsilon padding $10^{-6}$ for $L$ | $10^{-4}$ |
| `hesitation_pause_ratio` | $R_{\text{pause}} = \frac{\sum \Delta t (v_i < 0.1 \mu_v)}{T}$ | `np.sum(pause_dt) / T` | Ratio ($0.0 \dots 1.0$) | Stationary touch detection | Threshold $0.1 \times \mu_v$ | $10^{-5}$ |
| `peak_tremor_freq_hz` | $f_{\text{tremor}} = \arg\max_{f \in [3, 10]} P(f)$ | `fftfreq[np.argmax(psd_band)]` | Hz | Resampled to 100 Hz uniform grid | Scipy Welch / FFT PSD | $10^{-3}$ |
| `tremor_band_power` | $P_{\text{tremor}} = \int_{3}^{10} P(f) df$ | `np.trapz(psd_band, freq_band)` | $\text{power} / \text{Hz}$ | Bandwidth 3.0 Hz to 10.0 Hz | Simpson / Trapezoidal integration | $10^{-4}$ |

---

## 2. Acoustic Voice Feature Specification (22 Approved Features)

| Feature Category | Features | Mobile Capture API | Target Audio Sampling | Preprocessing |
|---|---|---|---|---|
| **Fundamental Frequency** | `MDVP:Fo(Hz)`, `MDVP:Fhi(Hz)`, `MDVP:Flo(Hz)` | Native Android `AudioRecord` / Web Audio | 16 kHz Mono 16-bit PCM WAV | Pitch tracking via autocorrelation / Praat algorithm |
| **Frequency Jitter** | `MDVP:Jitter(%)`, `MDVP:Jitter(Abs)`, `MDVP:RAP`, `MDVP:PPQ`, `Jitter:DDP` | 3-second sustained /a/ phonation | 16 kHz Mono | Cycle-to-cycle pitch period difference extraction |
| **Amplitude Shimmer** | `MDVP:Shimmer`, `MDVP:Shimmer(dB)`, `Shimmer:APQ3`, `Shimmer:APQ5`, `MDVP:APQ`, `Shimmer:DDA` | 3-second sustained /a/ phonation | 16 kHz Mono | Peak amplitude variations across pitch periods |
| **Harmonicity & Noise** | `NHR`, `HNR`, `RPDE`, `DFA`, `spread1`, `spread2`, `D2`, `PPE` | 3-second sustained /a/ phonation | 16 kHz Mono | Harmonic-to-noise power ratio & recurrence entropy |

---

## 3. Platt Calibration & Multimodal Risk Score Implementation

### 3.1 Platt Sigmoid Probability Calibration Formula
$$\text{logit}(P_{\text{raw}}) = \log\left(\frac{\max(P_{\text{raw}}, 10^{-6})}{1 - \max(P_{\text{raw}}, 10^{-6})}\right)$$
$$P_{\text{calibrated}} = \frac{1}{1 + \exp(-(\alpha + \beta \cdot \text{logit}(P_{\text{raw}})))}$$

### 3.2 Multimodal Bayesian Risk Score Aggregation
$$\text{logit}(P_{\text{fused}}) = 0.5 \cdot \text{logit}(P_{\text{voice, cal}}) + 0.5 \cdot \text{logit}(P_{\text{hw, cal}})$$
$$P_{\text{fused}} = \frac{1}{1 + \exp(-\text{logit}(P_{\text{fused}}))}$$
$$\text{Risk Score Percentage} = \text{round}(P_{\text{fused}} \times 100, 1)$$

### 3.3 Screening Risk Categories
- **LOWER SCREENING SCORE**: $P_{\text{fused}} < 0.35$
- **INTERMEDIATE SCREENING SCORE**: $0.35 \le P_{\text{fused}} < 0.65$
- **ELEVATED SCREENING SCORE**: $P_{\text{fused}} \ge 0.65$
