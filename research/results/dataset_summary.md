# Rigorous Parkinson's Disease Screening Dataset Audit Summary

**Audit Date:** August 28, 2026  
**Source of Truth Directory:** `research/datasets/`  
**Output Audit Table:** `research/results/dataset_audit.csv`

---

## Executive Audit Overview

A comprehensive, rigorous dataset audit was conducted across all datasets currently available in `research/datasets/`. The objective is to evaluate each dataset's structure, feature validity, participant identifier availability, data integrity, data leakage risks, hardware dependencies, and reproducibility on standard commodity Android smartphones (mic & touchscreen).

### Summary Table of Audited Datasets

| Dataset Key | Dataset Name | Domain | Rows | Participants | Target Column | Target Encoding | Hardware Dependency | Usability Decision |
|---|---|---|---|---|---|---|---|---|
| `oxford_parkinsons` | Oxford Parkinson's Voice Dataset | Voice | 195 | 31 (23 PD, 8 Control) | `status` | 1 = PD, 0 = Healthy | Condenser Mic + USBPre (44.1kHz) | **USE** (22 Features) |
| `telemonitoring_parkinsons` | Parkinson's Telemonitoring Dataset | Voice | 5,875 | 42 (42 PD, 0 Control) | `motor_UPDRS`, `total_UPDRS` | Continuous UPDRS (No Controls) | Intel Telemonitoring at-home device | **VALIDATION_ONLY** (Progression/UPDRS) |
| `replicated_acoustic_features` | Replicated Acoustic Features Dataset | Voice | 240 | 80 (40 PD, 40 Control) | `Status` | 1 = PD, 0 = Control | Acoustic Mic Setup (44.1kHz) | **USE** (44 Features) |
| `handwriting_newhandpd` | NewHandPD Handwriting Image Dataset | Handwriting | 528 (images) | 66 (31 PD, 35 Control) | Path/filename (`P` vs `H`) | 1 = Patient (PD), 0 = Healthy | Biometrics Tablet & Paper Scanner | **EXCLUDE** (Static Paper Scans) |

---

## Exhaustive Dataset Audits

---

### 1. Oxford Parkinson's Voice Dataset (`oxford_parkinsons`)
* **File Location:** `research/datasets/voice/parkinsons (2)/parkinsons.data` (`parkinsons.names`)
* **Original Study:** Little et al. (2007/2008), University of Oxford & NCVS Denver.

#### Audit Checklist (Items 1–16)
1. **Number of Rows:** `195` recording instances.
2. **Number of Unique Participants:** `31` unique participants (`23` PD patients, `8` healthy controls).
3. **Participant Identifier:** Available in the `name` column (string format: `phon_R01_S<ID>_<trial>`, e.g., `phon_R01_S01_1` -> Subject ID `S01`).
4. **Target/Label Column:** `status`.
5. **PD/Control Label Encoding:** `1` = Parkinson's Disease (PD), `0` = Healthy Control.
6. **Feature Listing:** 24 total columns (`name`, `status`, plus 22 acoustic features):
   - Fundamental Frequency: `MDVP:Fo(Hz)`, `MDVP:Fhi(Hz)`, `MDVP:Flo(Hz)`
   - Jitter: `MDVP:Jitter(%)`, `MDVP:Jitter(Abs)`, `MDVP:RAP`, `MDVP:PPQ`, `Jitter:DDP`
   - Shimmer: `MDVP:Shimmer`, `MDVP:Shimmer(dB)`, `Shimmer:APQ3`, `Shimmer:APQ5`, `MDVP:APQ`, `Shimmer:DDA`
   - Noise Ratios: `NHR`, `HNR`
   - Non-linear Dynamical Measures: `RPDE`, `DFA`, `spread1`, `spread2`, `D2`, `PPE`
7. **Feature Meanings:**
   - `MDVP:Fo(Hz)`, `Fhi(Hz)`, `Flo(Flo)`: Mean, max, min vocal fundamental frequency during sustained vowel /a/.
   - `MDVP:Jitter(%)`, `Jitter(Abs)`, `RAP`, `PPQ`, `Jitter:DDP`: Frequency cycle-to-cycle perturbation ratios and absolute time variations.
   - `MDVP:Shimmer`, `Shimmer(dB)`, `APQ3`, `APQ5`, `APQ`, `Shimmer:DDA`: Amplitude peak perturbation ratios and decibel variations.
   - `NHR`, `HNR`: Ratios of noise-to-harmonic energy and harmonic-to-noise energy.
   - `RPDE`: Recurrence Period Density Entropy (vocal fold period variation non-linear entropy).
   - `DFA`: Detrended Fluctuation Analysis (fractal scaling exponent of turbulent acoustic noise).
   - `spread1`, `spread2`, `D2`: Pitch period distribution spread and correlation dimension.
   - `PPE`: Pitch Period Entropy (logarithmic pitch period probability distribution entropy).
8. **Units:** `Hz` for frequencies, `%` for relative jitter, `s` for absolute jitter, `dB` for shimmer(dB) & HNR, `ratio` for perturbation quotients, `unitless` for RPDE, DFA, spread1, spread2, D2, PPE.
9. **Feature Category (A/B/C/D):**
   - **Category B (Derivable from Smartphone Raw Data):** All 22 acoustic features (`MDVP:Fo`, `Jitter`, `Shimmer`, `NHR`, `HNR`, `RPDE`, `DFA`, `spread1/2`, `D2`, `PPE`) are mathematically derivable from 44.1 kHz PCM raw audio captured via smartphone `AudioRecord`.
   - **Category D (Metadata/Target):** `name` (ID string), `status` (Target).
10. **Missing Values:** `0` missing values across all columns.
11. **Duplicated Records:** `0` exact duplicate rows.
12. **Repeated Measurements:** Yes, approximately 6–7 sustained vowel recordings per participant.
13. **Data Leakage Risks:** **HIGH** if split randomly at the row level! A random train/test split would place recordings from the same participant in both training and test sets. **Enforce Subject-Level Grouped Splitting (`GroupKFold` on `subject_id`)**.
14. **Demographic/Clinical Variables:** None present in the feature matrix (only binary `status`).
15. **Original Acquisition Hardware:** Head-mounted condenser microphone (AKG C420) placed 8 cm from lips, recorded via Sound Devices USBPre audio interface in a sound-treated booth at NCVS, Denver, CO (sampled at 44.1 kHz, 16-bit).
16. **Features Unreproducible by Smartphone App:** **None**. All 22 acoustic features can be computed from raw 44.1 kHz PCM audio captured by smartphone microphones.

---

### 2. Parkinson's Telemonitoring Dataset (`telemonitoring_parkinsons`)
* **File Location:** `research/datasets/voice/parkinsons (2)/telemonitoring/parkinsons_updrs.data` (`parkinsons_updrs.names`)
* **Original Study:** Tsanas et al. (2009/2010), University of Oxford & Intel Corporation.

#### Audit Checklist (Items 1–16)
1. **Number of Rows:** `5,875` longitudinal recording instances.
2. **Number of Unique Participants:** `42` unique participants (all early-stage PD patients).
3. **Participant Identifier:** Available in the `subject#` column (integers `1` to `42`).
4. **Target/Label Column:** `motor_UPDRS` and `total_UPDRS` (continuous clinician rating scores).
5. **PD/Control Label Encoding:** **NO HEALTHY CONTROL PARTICIPANTS PRESENT**. 100% of participants (`42/42`) have early-stage Parkinson's disease.
6. **Feature Listing:** 22 total columns:
   - Metadata & Demographics: `subject#`, `age`, `sex`, `test_time`
   - Clinical Targets: `motor_UPDRS`, `total_UPDRS`
   - Acoustic Features: `Jitter(%)`, `Jitter(Abs)`, `Jitter:RAP`, `Jitter:PPQ5`, `Jitter:DDP`, `Shimmer`, `Shimmer(dB)`, `Shimmer:APQ3`, `Shimmer:APQ5`, `Shimmer:APQ11`, `Shimmer:DDA`, `NHR`, `HNR`, `RPDE`, `DFA`, `PPE`
7. **Feature Meanings:**
   - `age`: Subject age in years.
   - `sex`: Gender (`0` = male, `1` = female).
   - `test_time`: Time since baseline recruitment in fractional days.
   - `motor_UPDRS`, `total_UPDRS`: Continuous clinical motor and total UPDRS ratings (linearly interpolated).
   - Acoustic features match standard definitions (Jitter, Shimmer, NHR, HNR, RPDE, DFA, PPE).
8. **Units:** `years` (age), `days` (test_time), `UPDRS points` (motor & total UPDRS), `%` (Jitter%), `s` (Jitter Abs), `dB` (Shimmer dB & HNR), `unitless/ratios` for others.
9. **Feature Category (A/B/C/D):**
   - **Category B (Derivable from Smartphone):** 16 acoustic voice features.
   - **Category D (Metadata/Clinical):** `subject#`, `age`, `sex`, `test_time`, `motor_UPDRS`, `total_UPDRS`.
10. **Missing Values:** `0` missing values.
11. **Duplicated Records:** `0` exact duplicate rows.
12. **Repeated Measurements:** Yes, extensive longitudinal monitoring (~140 recordings per subject over 6 months).
13. **Data Leakage Risks:** **CRITICAL**. Linearly interpolated UPDRS targets and time-series recordings create massive leakage if split randomly. Furthermore, the dataset lacks healthy controls (`0` control subjects), making it completely unsuitable for binary PD vs. Control screening classifier training.
14. **Demographic/Clinical Variables:** Yes (`age`, `sex`, `test_time`, `motor_UPDRS`, `total_UPDRS`).
15. **Original Acquisition Hardware:** Intel Corporation home telemonitoring device (at-home acoustic microphone setup, 24 kHz sampling rate).
16. **Features Unreproducible by Smartphone App:** `motor_UPDRS` and `total_UPDRS` are clinician ratings requiring neurological evaluation. Acoustic features are reproducible on smartphone.

---

### 3. Replicated Acoustic Features Dataset (`replicated_acoustic_features`)
* **File Location:** `research/datasets/voice/parkinson+dataset+with+replicated+acoustic+features/ReplicatedAcousticFeatures-ParkinsonDatabase.csv`
* **Original Study:** Naranjo et al. (2016).

#### Audit Checklist (Items 1–16)
1. **Number of Rows:** `240` recording instances.
2. **Number of Unique Participants:** `80` unique participants (`40` PD patients, `40` healthy controls).
3. **Participant Identifier:** Available in the `ID` column (`CONT-01`..`CONT-40`, `PARK-01`..`PARK-40`).
4. **Target/Label Column:** `Status`.
5. **PD/Control Label Encoding:** `1` = Parkinson's Disease (`PARK`), `0` = Healthy Control (`CONT`).
6. **Feature Listing:** 48 total columns:
   - Identifiers & Target: `ID`, `Recording`, `Status`, `Gender`
   - Pitch & Jitter: `Jitter_rel`, `Jitter_abs`, `Jitter_RAP`, `Jitter_PPQ`
   - Amplitude & Shimmer: `Shim_loc`, `Shim_dB`, `Shim_APQ3`, `Shim_APQ5`, `Shi_APQ11`
   - Band-Filtered Harmonics Ratios: `HNR05`, `HNR15`, `HNR25`, `HNR35`, `HNR38` (at 0.5, 1.5, 2.5, 3.5, 3.8 kHz cutoffs)
   - Non-linear & Glottal Noise: `RPDE`, `DFA`, `PPE`, `GNE`
   - Spectral Envelope: `MFCC0` through `MFCC12` (13 Mel-Frequency Cepstral Coefficients)
   - Spectral Velocity: `Delta0` through `Delta12` (13 First Derivatives of MFCCs)
7. **Feature Meanings:**
   - `GNE`: Glottal Noise Excitation ratio (measures friction noise caused by incomplete vocal fold closure).
   - `HNR05`..`HNR38`: Multi-band Harmonics-to-Noise Ratios at frequency cutoff thresholds.
   - `MFCC0`..`MFCC12`: Mel-frequency scale spectral energy distribution coefficients.
   - `Delta0`..`Delta12`: Temporal frame-to-frame change rate of MFCCs.
8. **Units:** `%` for Jitter_rel, `s` for Jitter_abs, `dB` for Shim_dB & HNR05..HNR38, `unitless` for RPDE, DFA, PPE, GNE, MFCCs, Deltas.
9. **Feature Category (A/B/C/D):**
   - **Category B (Derivable from Smartphone Raw Data):** All 44 acoustic features (Jitter, Shimmer, Multi-band HNRs, RPDE, DFA, PPE, GNE, MFCCs, Deltas) are derivable from 44.1 kHz PCM audio.
   - **Category D (Metadata/Target):** `ID`, `Recording`, `Status`, `Gender`.
10. **Missing Values:** `0` missing values across all 48 columns.
11. **Duplicated Records:** `0` exact duplicate rows.
12. **Repeated Measurements:** Yes, exactly 3 recordings per participant (`Recording` = 1, 2, 3).
13. **Data Leakage Risks:** **HIGH** if split randomly across rows. **Enforce Subject-Level Grouped Splitting (`GroupKFold` on `ID`)**.
14. **Demographic/Clinical Variables:** Yes (`Gender`).
15. **Original Acquisition Hardware:** Standard acoustic microphone recording setup, sampled at 44.1 kHz, 16-bit.
16. **Features Unreproducible by Smartphone App:** **None**. All 44 acoustic features are reproducible via smartphone audio processing.

---

### 4. NewHandPD Handwriting Image Dataset (`handwriting_newhandpd`)
* **File Location:** `research/datasets/handwriting/newhandpd/` (`HealthyMeander`, `HealthySpiral`, `PatientMeander`, `PatientSpiral`)
* **Original Study:** Pereira et al. (2016).

#### Audit Checklist (Items 1–16)
1. **Number of Rows:** `528` scanned image files (140 Healthy Meander, 140 Healthy Spiral, 124 Patient Meander, 124 Patient Spiral).
2. **Number of Unique Participants:** `66` unique participants (`35` Healthy Controls: `H1`..`H38`, `31` PD Patients: `P1`..`P32`).
3. **Participant Identifier:** Embedded in filenames (e.g., `mea1-H1.jpg` -> Subject `H1`, `sp2-P23.jpg` -> Subject `P23`).
4. **Target/Label Column:** Path folder / filename code (`H` = Healthy, `P` = Patient/PD).
5. **PD/Control Label Encoding:** `1` = Patient (PD), `0` = Healthy Control (`H`).
6. **Feature Listing:** Scanned 2D JPEG image files (`.jpg`). No tabular scalar features present.
7. **Feature Meanings:** Static 2D spatial pixel intensity distribution of pen drawings on paper templates.
8. **Units:** `RGB / Grayscale pixel intensity values` [0–255].
9. **Feature Category (A/B/C/D):**
   - **Category C (Hardware-Dependent / Non-Smartphone Compatible):** Scanned static paper images require external hardware (paper templates, ballpoint pen, digitizer tablet, image scanner).
10. **Missing Values:** 0 corrupted image files.
11. **Duplicated Records:** 0 duplicate image files.
12. **Repeated Measurements:** Yes, 4 meanders and 4 spirals per participant.
13. **Data Leakage Risks:** **HIGH** if images from the same participant are split across folds.
14. **Demographic/Clinical Variables:** None included in filename metadata.
15. **Original Acquisition Hardware:** Biometrics digitizing tablet, paper templates, and flatbed image scanner.
16. **Features Unreproducible by Smartphone App:** **ALL**. The smartphone application captures dynamic temporal touch events `(x(t), y(t), timestamp, action)` via Android `MotionEvent` API on touchscreen canvas. It does not scan static paper drawings with a camera or digitizer tablet.

---

## Final Recommended Datasets & Features

### 1. Recommended Voice Training Datasets (`USE`)
1. **Oxford Parkinson's Voice Dataset (`oxford_parkinsons` / `parkinsons.data`)**:
   - **Status:** **APPROVED FOR MODEL TRAINING**.
   - **Role:** Primary acoustic voice screening dataset.
   - **Usable Biomarker Features (22):** `MDVP:Fo(Hz)`, `MDVP:Fhi(Hz)`, `MDVP:Flo(Hz)`, `MDVP:Jitter(%)`, `MDVP:Jitter(Abs)`, `MDVP:RAP`, `MDVP:PPQ`, `Jitter:DDP`, `MDVP:Shimmer`, `MDVP:Shimmer(dB)`, `Shimmer:APQ3`, `Shimmer:APQ5`, `MDVP:APQ`, `Shimmer:DDA`, `NHR`, `HNR`, `RPDE`, `DFA`, `spread1`, `spread2`, `D2`, `PPE`.
   - **Partitioning Rule:** Grouped 5-Fold Cross-Validation on `subject_id` (extracted from `name`).

2. **Replicated Acoustic Features Dataset (`replicated_acoustic_features`)**:
   - **Status:** **APPROVED FOR MODEL TRAINING & BENCHMARKING**.
   - **Role:** Secondary acoustic voice screening dataset (40 PD, 40 Control).
   - **Usable Biomarker Features (44):** `Jitter_rel`, `Jitter_abs`, `Jitter_RAP`, `Jitter_PPQ`, `Shim_loc`, `Shim_dB`, `Shim_APQ3`, `Shim_APQ5`, `Shi_APQ11`, `HNR05`–`HNR38`, `RPDE`, `DFA`, `PPE`, `GNE`, `MFCC0`–`MFCC12`, `Delta0`–`Delta12`.
   - **Partitioning Rule:** Grouped 5-Fold Cross-Validation on `ID`.

### 2. Validation-Only Voice Dataset (`VALIDATION_ONLY`)
1. **Parkinson's Telemonitoring Dataset (`telemonitoring_parkinsons` / `parkinsons_updrs.data`)**:
   - **Status:** **RESERVED FOR UPDRS SEVERITY REGRESSION VALIDATION ONLY**.
   - **Role:** Evaluation of voice feature correlation with continuous clinical motor/total UPDRS progression.
   - **Exclusion from Primary Binary Classification:** Contains 0 healthy control subjects.

### 3. Excluded Datasets (`EXCLUDE`)
1. **NewHandPD Handwriting Dataset (`handwriting_newhandpd`)**:
   - **Status:** **EXCLUDED**.
   - **Reason:** Static scanned paper images lack temporal touch kinematics `(x(t), y(t), t)` captured by Android touchscreen `MotionEvent`. Touch kinematic features for handwriting screening are extracted directly from native smartphone touch interactions (`biomarkers_spec.md`).

---

## Verification & Compliance Confirmation

- **Audit Artifact Created:** `research/results/dataset_audit.csv` (95 feature rows, 13 required columns).
- **Audit Summary Created:** `research/results/dataset_summary.md` (Complete 16-point audit for every dataset).
- **Model Training Performed:** **NO** (Strict compliance with directive).
- **Dataset Merging Performed:** **NO** (Strict compliance with directive).
