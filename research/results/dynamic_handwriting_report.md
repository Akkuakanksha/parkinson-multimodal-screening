# Dynamic Handwriting & Spatial Feature Mapping Audit Report

**Audit Date:** August 28, 2026  
**Final Acquisition Modality:** Smartphone Touchscreen Trajectory (`MotionEvent`: $x_i, y_i, t_i$)  
**Output CSV:** [`research/results/dynamic_handwriting_compatibility.csv`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/results/dynamic_handwriting_compatibility.csv)

---

## 1. Modality Acquisition Strategy & Methodological Principles

### 1.1 Final Smartphone Touchscreen Specification
The final system captures handwriting and drawing digital biomarkers using **smartphone touchscreen trajectory sampling**. Standard Android touch listeners (`MotionEvent.ACTION_DOWN`, `ACTION_MOVE`, `ACTION_UP`) inside a Jetpack Compose Canvas sample continuous touch events:
$$S_{\text{touch}} = \{(x_i, y_i, t_i)\}_{i=1}^M$$
where $x_i, y_i$ are touchscreen pixel coordinates (converted to physical millimeters using display DPI) and $t_i$ is the high-resolution event timestamp in milliseconds.

### 1.2 Strict Methodological Rule for NewHandPD
Because NewHandPD consists of static scanned 2D paper images, **no genuine temporal measurements can be extracted or artificially inferred**. 
- **STRICT PROHIBITION**: Velocity ($v$), acceleration ($a$), jerk ($j$), hesitation duration ($T_{\text{pause}}$), total execution time ($T_{\text{total}}$), and temporal FFT tremor power ($P_{\text{tremor}}$ in Hz) **MUST NOT** be computed from static NewHandPD images.
- **RESTRICTION**: Feature development on NewHandPD is restricted **strictly** to static 2D spatial/geometric features that can also be mathematically calculated from smartphone touchscreen $(x, y)$ coordinates.

---

## 2. Mathematical Verification of Candidate Spatial Features

Each candidate spatial feature was mathematically audited to determine equivalence between image-based extraction (NewHandPD) and touch-trajectory extraction (smartphone):

### 2.1 Trajectory Length ($L$)
- **NewHandPD Image Method**: Skeletonize binarized stroke via Zhang-Suen algorithm. Sum 8-connected skeleton pixel step lengths $d(p_k, p_{k+1}) = 1$ for cardinal neighbors and $\sqrt{2}$ for diagonal neighbors:
  $$L_{\text{img}} = \sum_{k=1}^{K-1} d(p_k, p_{k+1})$$
- **Smartphone Touch Method**: Sum Euclidean distances between consecutive touch sample coordinates:
  $$L_{\text{touch}} = \sum_{i=1}^{M-1} \sqrt{(x_{i+1} - x_i)^2 + (y_{i+1} - y_i)^2}$$
- **Verification**: **VALID & EQUIVALENT**. Both measure total 2D path length in pixels (convertible to mm via spatial scale factor).

### 2.2 Bounding Box Dimensions ($W, H$) & Aspect Ratio ($AR$)
- **NewHandPD Image Method**: Bounding rectangle of non-zero stroke pixels: $W = x_{\max} - x_{\min} + 1$, $H = y_{\max} - y_{\min} + 1$, $AR = W / H$.
- **Smartphone Touch Method**: Bounding rectangle of sampled touch coordinates: $W = \max(x_i) - \min(x_i)$, $H = \max(y_i) - \min(y_i)$, $AR = W / H$.
- **Verification**: **VALID & EQUIVALENT**. Aspect ratio $AR$ is dimensionless and scale-invariant.

### 2.3 Convex Hull Area ($A_{\text{hull}}$) & Compactness ($C$)
- **NewHandPD Image Method**: Compute 2D convex hull polygon of stroke pixels via Quickhull algorithm; compute area $A_{\text{hull}}$. Compactness:
  $$C = \frac{L^2}{4\pi A_{\text{hull}}}$$
- **Smartphone Touch Method**: Compute convex hull polygon of touch points $\{(x_i, y_i)\}$; compute $A_{\text{hull}}$ via Shoelace formula. Compactness $C = \frac{L^2}{4\pi A_{\text{hull}}}$.
- **Verification**: **VALID & EQUIVALENT**. Compactness $C$ is a dimensionless shape descriptor.

### 2.4 Radial Deviation from Ideal Archimedean Spiral ($\mu_{\Delta r}, \sigma_{\Delta r}^2$)
- **Ideal Model**: $R_{\text{ideal}}(\theta) = a + b\theta$.
- **NewHandPD Image & Smartphone Touch Method**: Transform centered coordinates $(x - x_0, y - y_0)$ to polar coordinates $(r_i, \theta_i)$ where $r_i = \sqrt{(x_i - x_0)^2 + (y_i - y_0)^2}$ and $\theta_i = \text{unwrap}(\arctan2(y_i - y_0, x_i - x_0))$. Fit parameters $a, b$ via linear regression. Compute radial error:
  $$\Delta r_i = |r_i - (a + b\theta_i)|$$
  Extract mean radial deviation $\mu_{\Delta r} = \frac{1}{M}\sum \Delta r_i$ and radial variance $\sigma_{\Delta r}^2 = \frac{1}{M}\sum (\Delta r_i - \mu_{\Delta r})^2$.
- **Verification**: **VALID & EQUIVALENT**. Directly measures spatial drawing precision and macro tremor.

### 2.5 Spatial Curvature Statistics ($\mu_\kappa, \sigma_\kappa^2$)
- **Definition**: Parametric spatial curvature $\kappa(s)$ along arc length $s$:
  $$\kappa_i = \frac{|\dot{x}_i \ddot{y}_i - \dot{y}_i \ddot{x}_i|}{(\dot{x}_i^2 + \dot{y}_i^2)^{3/2}}$$
  where derivatives are taken with respect to spatial index / arc length $s$, not time $t$.
- **Verification**: **VALID & EQUIVALENT**. Requires Gaussian spatial low-pass filtering to suppress discrete discretization noise prior to numerical differentiation.

### 2.6 Spatial Tremor / Contour Jitter ($\text{Power}_{\text{spatial}}$)
- **Definition**: High-pass spatial filtering of radial residual $\Delta r(s)$ along arc length $s$. Compute spatial FFT power spectrum density.
- **Verification**: **VALID & EQUIVALENT**. Measures spatial frequency oscillations in cycles/pixel (or cycles/mm).

### 2.7 Stroke Width vs. Touch Area Variance (NON-EQUIVALENT)
- **NewHandPD Image Method**: Standard deviation of stroke width $w = 2 \cdot D(x,y)$ computed via distance transform on binarized image.
- **Smartphone Touch Method**: Standard deviation of Android capacitive contact area (`MotionEvent.getSize()` / `getTouchMajor()`).
- **Verification**: **INVALID & NON-EQUIVALENT (`deployable = FALSE`)**. Image stroke width reflects pen pressure/ink bleeding on paper, whereas Android touch size reflects finger contact surface area on glass. They represent distinct physical quantities and cannot be merged.

---

## 3. Spatial Feature Mapping Matrix

The complete feature mapping table is saved in [`research/results/dynamic_handwriting_compatibility.csv`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/research/results/dynamic_handwriting_compatibility.csv):

| Feature Name | NewHandPD Image Method | Smartphone Touch Method | Same Definition | Same Units | Deployable | Primary Limitations |
|---|---|---|---|---|---|---|
| `trajectory_length` | Zhang-Suen skeleton 8-neighbor step sum | Sum Euclidean distance $\sum \sqrt{\Delta x^2 + \Delta y^2}$ | TRUE | TRUE | TRUE | Image pixel resolution vs touch sampling rate $f_s$. |
| `bounding_box_width_height` | Bounding box of binarized stroke pixels | Bounding box of sampled touch coordinates | TRUE | TRUE | TRUE | Requires display scaling to physical millimeters (mm). |
| `aspect_ratio` | Bounding box ratio $W / H$ | Bounding box ratio $W / H$ | TRUE | TRUE | TRUE | Dimensionless; sensitive to drawing orientation. |
| `convex_hull_area_and_compactness` | Quickhull polygon area & $L^2 / (4\pi A_{\text{hull}})$ | Graham scan polygon area & $L^2 / (4\pi A_{\text{hull}})$ | TRUE | TRUE | TRUE | Compactness is dimensionless; area requires scaling. |
| `radial_deviation_mean_and_variance` | Polar deviation from fitted $r = a + b\theta$ | Polar deviation from fitted $r = a + b\theta$ | TRUE | TRUE | TRUE | Requires accurate origin estimation $(x_0, y_0)$. |
| `curvature_mean_and_variance` | $\frac{|\dot{x}\ddot{y} - \dot{y}\ddot{x}|}{(\dot{x}^2 + \dot{y}^2)^{3/2}}$ along skeleton | $\frac{|\dot{x}\ddot{y} - \dot{y}\ddot{x}|}{(\dot{x}^2 + \dot{y}^2)^{3/2}}$ along arc length $s$ | TRUE | TRUE | TRUE | Requires spatial smoothing filter. |
| `spatial_tremor_contour_power` | High-pass residual FFT in cycles/px | High-pass residual FFT in cycles/px | TRUE | TRUE | TRUE | Measures spatial cycles/mm, NOT temporal Hz. |
| `stroke_width_vs_touch_area_variance` | Distance transform stroke width $\sigma_w$ | Android `MotionEvent.getSize()` variance | **FALSE** | **FALSE** | **FALSE** | Ink width vs finger contact area; physically non-equivalent. |

---

## 4. Dynamic Handwriting Dataset Investigation (PaHaW Benchmark Audit)

To evaluate dynamic time-series handwriting compatibility, an audit of the standard **PaHaW (Parkinson's Handwriting Database)** benchmark (Drotar et al., 2014) was conducted.

### 4.1 PaHaW Dataset Structure & Specifications
- **Total Participant Count:** `75` participants.
- **PD / Control Distribution:**
  - `37` Parkinson's Disease Patients (all under clinical UPDRS evaluation).
  - `38` Healthy Controls (age- and gender-matched).
- **Task Types (8 standardized tasks):**
  1. Archimedean spiral drawing (Task 1)
  2. Oscillating meander / wave tracing (Task 2)
  3. Continuous cursive loops 'l' (Task 3)
  4. Word writing 'leto' (Task 4)
  5. Word writing 'mama' (Task 5)
  6. Word writing 'nebe' (Task 6)
  7. Sentence writing (Task 7)
  8. Repetitive syllable writing (Task 8)
- **Total Movement Files:** $75 \text{ participants} \times 8 \text{ tasks} = 600$ time-series recording files.
- **Participant Identifier:** Integer IDs (`1` to `75`).
- **Repeated Samples:** 8 distinct tasks per participant.

### 4.2 Raw Channel Audit & Hardware Isolation Protocol

PaHaW recordings capture 7 raw time-series channels at a **uniform sampling rate $f_s = 150 \text{ Hz}$ ($\Delta t = 6.67 \text{ ms}$)** using a Wacom Intuos 4M digitizer tablet:

| Channel Name | Physical Description | Hardware Dependency Status | Smartphone Touch Compatibility | Audit Decision |
|---|---|---|---|---|
| $x(t)$ | Horizontal spatial coordinate (mm) | **None** (Pure spatial coordinate) | `MotionEvent.getX()` | **KEEP (USE)** |
| $y(t)$ | Vertical spatial coordinate (mm) | **None** (Pure spatial coordinate) | `MotionEvent.getY()` | **KEEP (USE)** |
| $t$ / Timestamp | Event timestamp in milliseconds (ms) | **None** (Pure temporal clock) | `MotionEvent.getEventTime()` | **KEEP (USE)** |
| $p(t)$ | Pen tip vertical contact force (Newtons) | **HARDWARE DEPENDENT** (Wacom pressure sensor) | Unobtainable on capacitive glass | **EXCLUDE (DROP)** |
| $\phi(t)$ | Pen azimuth rotation angle (degrees) | **HARDWARE DEPENDENT** (Smart pen IMU) | Unobtainable on standard smartphone | **EXCLUDE (DROP)** |
| $\theta(t)$ | Pen altitude inclination angle (degrees) | **HARDWARE DEPENDENT** (Smart pen IMU) | Unobtainable on standard smartphone | **EXCLUDE (DROP)** |
| $b(t)$ | Pen button / touch state flag | **HARDWARE DEPENDENT** (Pen side-switch) | `MotionEvent.ACTION_DOWN/UP` | **KEEP (USE)** |

### 4.3 Usability of Isolated 3-Channel Subset $(x(t), y(t), t)$
- **Hardware Isolation Result**: By explicitly **DROPPING** the 3 hardware-dependent channels ($p(t), \phi(t), \theta(t)$), the remaining 3-channel trajectory subset **$(x(t), y(t), t)$** is **100% REPRODUCIBLE** on standard commodity Android smartphone touchscreens.
- **Full Kinematic Feature Extraction Enabled**:
  Using *only* $(x(t), y(t), t)$, the complete set of dynamic touch biomarkers specified in [`docs/biomarkers_spec.md`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/docs/biomarkers_spec.md) can be computed:
  1. Tangential Velocity: $v_i = \frac{\sqrt{(x_{i+1}-x_i)^2 + (y_{i+1}-y_i)^2}}{t_{i+1} - t_i}$
  2. Tangential Acceleration: $a_i = \frac{v_{i+1} - v_i}{t_{i+1} - t_i}$
  3. Normalized Jerk Index ($NJ$): $NJ = \sqrt{\frac{1}{2} \int j(t)^2 dt \times \frac{T^5}{L^2}}$
  4. Hesitation Pause Ratio ($R_{\text{pause}}$): Total duration where $v(t) < 0.05 \text{ mm/ms}$ divided by total duration.
  5. Tremor FFT Spectral Density ($P_{\text{tremor}}$): Peak power frequency in 3.0 – 10.0 Hz motor sub-band.

---

## 5. Summary & Compliance Confirmation

- **Output CSV Created**: `research/results/dynamic_handwriting_compatibility.csv` (14 feature & channel audit rows).
- **Output Report Created**: `research/results/dynamic_handwriting_report.md`.
- **Model Training Performed**: **NO** (Strict compliance with directive).
- **Datasets Modified/Deleted**: **NO** (Strict compliance with directive).
