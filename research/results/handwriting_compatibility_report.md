# Handwriting & Image Modality Second-Stage Compatibility Audit Report

**Audit Date:** August 28, 2026  
**Dataset Examined:** NewHandPD (`research/datasets/handwriting/newhandpd/`)  
**Output CSVs:**  
- `research/results/handwriting_compatibility_audit.csv`
- `research/results/participant_structure.csv`

---

## 1. Visual & Image Analysis of NewHandPD

An in-depth empirical computer vision audit was performed on all 528 image files in NewHandPD across `HealthyMeander`, `HealthySpiral`, `PatientMeander`, and `PatientSpiral`.

### 1.1 Task Image Characteristics
- **Spiral Images (`sp1`..`sp4`)**: Scanned 2D images of Archimedean spiral drawings traced over pre-printed template guidelines on paper.
- **Meander Images (`mea1`..`mea4`)**: Scanned 2D images of oscillating meander/wave drawings traced over pre-printed template guidelines on paper.
- **Image Dimensions & Aspect Ratios**:
  - Width Range: `540` px to `822` px (Mean: `633.7` px).
  - Height Range: `512` px to `756` px (Mean: `620.0` px).
  - Aspect Ratio Range: `0.906` to `1.375` (Variable spatial cropping per scan).
- **Image Format**: 24-bit RGB JPEG (`.jpg`).
- **Background Characteristics**: High-reflectance clean white paper background (mean pixel brightness `239.4 / 255`, standard deviation `8.7`). Features orthogonal flatbed scanner illumination with zero shadows. Includes faint red/gray template guide lines.
- **Foreground / Pen Stroke Characteristics**: Dark ink strokes from ballpoint pen / marker (mean pixel brightness `88.7 / 255`, standard deviation `22.3`). High contrast relative to background (mean contrast `150.7`). Pen stroke pixels occupy approximately `11.2%` of total image area.

### 1.2 Image Segmentation & Feature Extraction Feasibility
- **Segmentation Feasibility**: **HIGH**. The strong contrast delta (`150.7`) enables clean binarization using Otsu's thresholding or adaptive Gaussian thresholding. Faint pre-printed template lines can be isolated and filtered using morphological closing/opening.
- **Extractable Visual Features**:
  1. *Spatial Contour Jitter / Tremor*: High-frequency stroke edge boundary oscillations.
  2. *Radial Deviation from Ideal Spiral*: Mean squared error between extracted stroke pixels and fitted Archimedean spiral ($r = a + b\theta$).
  3. *Curvature Variance ($\text{Var}(\kappa)$)*: Rate of change of tangent direction along spatial contour.
  4. *Stroke Width Variability*: Standard deviation of local stroke width (serving as a 2D proxy for pen pressure).
  5. *Bounding Box Distortion / Aspect Ratio*: Overall macro spatial deformation of drawing.

### 1.3 Smartphone Photograph Reproducibility & Domain Mismatch
- **Obtainability via Smartphone Photograph**: The 2D visual spatial features (contour jitter, radial deviation, curvature variance, stroke width variability) **can** be extracted from a high-resolution smartphone camera photograph taken of an equivalent paper drawing.
- **Scanner vs. Camera Domain Mismatch**:
  - *Flatbed Scanner*: Fixed platen, orthogonal 2D top-down view, 1:1 scale (uniform DPI), uniform shadowless CIS/CCD internal lighting, zero perspective skew.
  - *Smartphone Camera Photograph*: Non-orthogonal perspective projection (tilt angle keystoning), variable camera-to-paper distance, ambient shadows cast by phone or hand, lens radial distortion, non-uniform room lighting.
- **Normalization Mitigation**:
  - *Perspective Correction*: Standardized paper templates with ArUco / AprilTag corner fiducial markers enable 4-point homography transformation $H$ to warp smartphone photos back to a 1:1 orthogonal platen view.
  - *Illumination & Contrast Normalization*: Local adaptive binarization, division by morphological background opening, and CLAHE reduce ambient shadow impacts.

---

## 2. Participant Structure Analysis

A rigorous parsing of all 528 image files was executed to reconstruct the participant sampling matrix in `research/results/participant_structure.csv`.

### 2.1 Summary Metrics
- **Total Unique Participants:** `66` participants.
- **PD / Healthy Distribution:**
  - `35` Healthy Controls (`H1`..`H38`, with `H6`, `H15`, `H25` omitted in raw collection).
  - `31` Parkinson's Disease Patients (`P1`..`P32`, with `P5` omitted in raw collection).
- **Samples per Participant:** Exactly `8` samples per participant:
  - `4` Meander drawings (`mea1` to `mea4`).
  - `4` Spiral drawings (`sp1` to `sp4`).
- **Total Image File Count:** $35 \times 8 + 31 \times 8 = 280 + 248 = 528$ image files.

### 2.2 Participant Matching Across Tasks
- **ID Recovery from Filenames/Paths:** **100% RECOVERABLE**. Filename convention (e.g., `mea1-H1.jpg` vs. `sp3-H1.jpg`) uniquely embeds the task (`mea`/`sp`), trial (`1`..`4`), and participant ID (`H1`).
- **Cross-Task Participant Match:** **EXACT 1-TO-1 MATCH**. The meander and spiral images belong to the exact same 66 participants (`H1`..`H38` and `P1`..`P32`).
- **Grouped Partitioning Requirement:** Multiple images from the same participant (`H1`, `P1`, etc.) must **never** be split across train and test sets. **GroupKFold on `participant_id` is mandatory**.

---

## 3. Feature Classification Audit

As documented in `research/results/handwriting_compatibility_audit.csv`, candidate features were evaluated against the 5 specified classification categories:

| Feature Name | Feature Domain | Classification | Feasibility / Reason |
|---|---|---|---|
| `spatial_tremor_contour_jitter` | Spatial Geometry | `DERIVABLE FROM SMARTPHONE IMAGE` | Extractable from 2D contour edge after perspective normalization. |
| `radial_deviation_from_ideal_spiral` | Spatial Geometry | `DERIVABLE FROM SMARTPHONE IMAGE` | Extractable from 2D pixel coordinates after homography warping. |
| `curvature_variance` | Spatial Geometry | `DERIVABLE FROM SMARTPHONE IMAGE` | Computable from differential geometry along smoothed 2D contour. |
| `stroke_width_variability` | Spatial Geometry (Pressure Proxy) | `DERIVABLE FROM SMARTPHONE IMAGE` | Computable via distance transform of binarized stroke as pressure proxy. |
| `bounding_box_aspect_ratio_distortion` | Spatial Geometry | `DERIVABLE FROM SMARTPHONE IMAGE` | Computable macro deformation metric. |
| `realtime_stroke_velocity` | Kinematic Temporal | `UNSUITABLE` | Requires time $t_i$. Static photos contain **zero temporal information**. |
| `realtime_stroke_acceleration` | Kinematic Temporal | `UNSUITABLE` | Requires $\frac{dv}{dt}$. Absent in static 2D images. |
| `realtime_stroke_jerk` | Kinematic Temporal | `UNSUITABLE` | Requires $\frac{da}{dt}$. Absent in static 2D images. |
| `hesitation_pause_duration` | Kinematic Temporal | `UNSUITABLE` | Requires real-time touch timestamps ($v < \epsilon$). Absent in static images. |
| `total_task_execution_time` | Kinematic Temporal | `UNSUITABLE` | Total duration in seconds is unobservable from static photos. |
| `pen_tip_vertical_force_pressure` | Hardware Sensor | `PAPER/ACQUISITION-DEPENDENT` | Requires Wacom digitizer tablet pressure sensor ($F_z$). Unobtainable on phone. |
| `pen_altitude_and_azimuth_angles` | Hardware Sensor | `PAPER/ACQUISITION-DEPENDENT` | Requires smart pen 3D IMU sensors. Unobtainable on phone. |
| `flatbed_scanner_uniform_dpi_grid` | Scanner Hardware | `SCANNER-DEPENDENT` | Fixed 1:1 platen scale. Smartphone camera requires fiducial scale markers. |
| `shadowless_flatbed_illumination` | Scanner Hardware | `SCANNER-DEPENDENT` | Scanner internal lighting; phone camera photo suffers from ambient shadows. |

---

## 4. Final Recommendation & Acquisition Strategy

### Strategic Recommendation: **B. Smartphone Touchscreen Trajectory Acquisition** (Primary Native Modality)

Based on information theory, clinical sensitivity, dataset contents, and mobile usability, **Option B (smartphone touchscreen trajectory acquisition)** is strongly recommended as the primary handwriting/drawing modality for the final screening application.

#### Scientific Rationale & Comparative Justification

1. **Temporal Kinematic Information Recovery (The Critical Clinical Advantage)**:
   - *Option A (Camera Photo of Paper Drawing)*: Captures **only static 2D spatial geometry $(x, y)$**. Crucial motor control biomarkers — such as movement speed $v(t)$, micro-acceleration $a(t)$, spatial-temporal jerk $j(t)$, tremor frequency spectra in Hz ($F_{tremor}$), and hesitation pause times ($T_{pause}$) — are **permanently lost** once the pen leaves the paper.
   - *Option B (Touchscreen Trajectory)*: Native Android `MotionEvent` listener (Jetpack Compose Canvas) captures continuous time-series events $(x_i, y_i, t_i)$ at 60 Hz – 120 Hz. This yields **both** 2D spatial geometry AND exact temporal dynamics, enabling direct computation of velocity, acceleration, jerk, FFT spectral energy, and hesitation duration without specialized hardware.

2. **Elimination of Camera-Scanner Domain Mismatch**:
   - *Option A* introduces severe optical noise (perspective tilt, keystoning, ambient shadows, glare, camera distance scaling, focus blur). While homography normalization reduces tilt, it adds algorithmic complexity and residual noise.
   - *Option B* provides clean, zero-shadow, lossless digital coordinates $(x(t), y(t))$ directly in screen space.

3. **Zero-Hardware User Experience**:
   - *Option A* requires the patient to locate paper, find a pen, draw on paper, align their smartphone camera, hold it steady under proper room lighting, and photograph it without casting hand shadows.
   - *Option B* requires **zero external materials** (no paper, no pen, no camera alignment). The user simply traces the guided Archimedean spiral or meander directly on the smartphone screen using their fingertip or a standard capacitive stylus.

4. **Integration Architecture**:
   - The primary handwriting/touch kinematic pipeline will extract real-time time-series biomarkers from native touchscreen tracing as defined in [`docs/biomarkers_spec.md`](file:///c:/Users/chinm/OneDrive/Desktop/Final%20year%20project/docs/biomarkers_spec.md).
   - Static 2D visual analysis (Option A) can be retained as an optional secondary/fallback offline modality for analyzing physical paper spiral scans, using homography perspective warp normalization.

---

## 5. Compliance Checklist

- `handwriting_compatibility_audit.csv` created: **YES** (14 audited features).
- `handwriting_compatibility_report.md` created: **YES**.
- `participant_structure.csv` created: **YES** (66 participants, 528 image files mapped).
- Classifier model trained: **NO**.
- Random image-level split performed: **NO**.
- Datasets deleted or original images modified: **NO**.
