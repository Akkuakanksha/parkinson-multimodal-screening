# Smartphone-Based Multimodal Parkinson's Disease Screening System

> **Project Title:** Smartphone-Based Multimodal Parkinson's Disease Screening Using Acoustic Voice and Touchscreen Dynamic Handwriting Biomarkers with Random Forest Classifiers and Monte Carlo Uncertainty-Aware Fusion  
> **Classification:** Engineering Research & Screening Prototype (Non-Diagnostic)  
> **Protocol Version:** `v2.0-frozen`  

---

## ⚠️ Important Medical & Non-Diagnostic Disclaimer

**THIS SYSTEM IS AN EXPERIMENTAL RESEARCH SCREENING PROTOTYPE ONLY. IT IS NOT A MEDICAL DIAGNOSTIC DEVICE AND DOES NOT PROVIDE A CLINICAL MEDICAL DIAGNOSIS FOR PARKINSON'S DISEASE OR ANY OTHER NEUROLOGICAL CONDITION.**

1. **Research Screening vs. Diagnosis:** This application computes statistical model-based risk indications derived from acoustic voice phonation and dynamic touchscreen drawing trajectories. It does NOT diagnose Parkinson's disease.
2. **Clinical Evaluation Required:** Any individual exhibiting symptoms or concerned about neurological health MUST consult a qualified medical professional or neurologist for formal clinical diagnostic evaluation.
3. **No Diagnostic Claims:** Screening outputs are non-diagnostic statistical estimations subject to smartphone hardware sampling variations, background ambient acoustic noise, and algorithmic uncertainty.

---

## 📌 Project Overview

Parkinson's Disease (PD) is a progressive neurodegenerative motor disorder traditionally evaluated through clinical rating scales (e.g., UPDRS) administered by movement disorder specialists.

This project implements an end-to-end multimodal screening framework capturing two independent motor biomarker streams:
1. **🎙️ Acoustic Voice Biomarkers:** Sustained phonation (/a/ vowel sound) captured via standard smartphone microphone and evaluated across **22 Oxford acoustic features**.
2. **✍️ Dynamic Handwriting Biomarkers:** Guided drawing tasks (Archimedean spiral tracing) captured via touchscreen `MotionEvent` coordinates $(x_i, y_i, t_i)$ and evaluated across **9 kinematic features**.

---

## 🏗 System Architecture

```mermaid
flowchart TD
    subgraph SENSOR_INPUT["Participant Sensor Input"]
        V_IN["🎙️ Microphone Audio<br>(16kHz PCM WAV)"]
        H_IN["✍️ Touchscreen Trajectory<br>(x, y, timestamp)"]
    end

    subgraph QUALITY_CONTROL["Quality Control & Signal Processing"]
        V_QC["Audio Quality Control<br>(RMS ≥ 0.005)"]
        H_QC["Trajectory Quality Control<br>(Points ≥ 15)"]
        V_FEAT["22 Oxford Acoustic Features<br>(Fo, Fhi, Flo, Jitter %, Shimmer, HNR, PPE, RPDE, DFA)"]
        H_FEAT["9 Dynamic Kinematic Features<br>(Velocity, Acceleration, Jerk, Hesitation Ratio, Tremor FFT)"]
    end

    subgraph FROZEN_MODELS["Frozen Random Forest Estimators"]
        V_MODEL["Voice Model<br>exp_v1_rf.joblib"]
        H_MODEL["Handwriting Model<br>exp_h1_rf.joblib"]
        V_CAL["Platt Sigmoid Calibration<br>p_voice ∈ [0, 1]"]
        H_CAL["Platt Sigmoid Calibration<br>p_hw ∈ [0, 1]"]
    end

    subgraph FUSION_ENGINE["30/70 Logit Monte Carlo Fusion Engine"]
        LOGIT["Logit Space Transformation<br>z = ln(p / (1-p))"]
        WEIGHT["Modality Weighting<br>z_fused = 0.30·z_voice + 0.70·z_hw"]
        MC["Monte Carlo Uncertainty Sampling<br>N=10,000 samples, σ=0.08, Seed 42"]
        INV["Inverse-Logit Probability Density<br>p = 1 / (1 + e^-z)"]
    end

    subgraph OUTPUT["Multimodal Research Estimate"]
        EST["Fused Mean Probability<br>+ 95% Confidence Interval [P2.5, P97.5]<br>+ Non-Diagnostic Disclaimer"]
    end

    V_IN --> V_QC --> V_FEAT --> V_MODEL --> V_CAL --> LOGIT
    H_IN --> H_QC --> H_FEAT --> H_MODEL --> H_CAL --> LOGIT
    LOGIT --> WEIGHT --> MC --> INV --> EST
```

---

## 🧮 Mathematical Methods & Fusion Pipeline

### 1. Logit Space Transformation
Model posterior probabilities $p_{\text{voice}}$ and $p_{\text{hw}}$ are transformed into unbounded log-odds logit space:

$$z = \text{logit}(p) = \ln\left(\frac{p}{1-p}\right)$$

### 2. Modality Weighting (30% Voice / 70% Handwriting)
Weighted logit combination is calculated using predefined modality contribution weights:

$$z_{\text{fused}} = 0.30 \cdot z_{\text{voice}} + 0.70 \cdot z_{\text{handwriting}}$$

### 3. Inverse-Logit Sigmoid Function
Fused logit estimates are converted back to calibrated probability space using the logistic sigmoid function:

$$\sigma(z) = \frac{1}{1 + e^{-z}}$$

### 4. Monte Carlo Uncertainty Sampling Procedure
To quantify parameter uncertainty, Gaussian perturbation noise $\epsilon \sim \mathcal{N}(0, \sigma^2)$ is sampled over $N = 10,000$ Monte Carlo iterations:

$$z_{\text{voice}}^{(i)} \sim \mathcal{N}\left(z_{\text{voice}}, 0.08^2\right), \quad z_{\text{hw}}^{(i)} \sim \mathcal{N}\left(z_{\text{hw}}, 0.08^2\right)$$

$$z_{\text{fused}}^{(i)} = 0.30 \cdot z_{\text{voice}}^{(i)} + 0.70 \cdot z_{\text{hw}}^{(i)}$$

$$p_{\text{fused}}^{(i)} = \frac{1}{1 + \exp\left(-z_{\text{fused}}^{(i)}\right)}$$

The fusion engine outputs empirical summary statistics:
- **Mean Fused Probability:** $\mu_{p} = \frac{1}{N} \sum_{i=1}^N p_{\text{fused}}^{(i)}$
- **95% Confidence Interval:** $[P_{2.5}, P_{97.5}]$ (2.5th and 97.5th percentiles)

---

## 📦 Frozen Machine Learning Models & SHA-256 Hashes

The production inference pipeline utilizes frozen scikit-learn Random Forest models trained on clinical benchmark datasets (UCI Oxford Voice Dataset and PaHaW Touchscreen Handwriting Dataset):

| Model File | Modality | Feature Vector | Cryptographic SHA-256 Checksum |
| :--- | :--- | :--- | :--- |
| `models/exp_v1_rf.joblib` | Acoustic Voice | 22 Oxford Features | `aee8c8f28a0231e1c1be02ed16a87d200b1f3eb4107250cb9702b13ea3f06ccb` |
| `models/exp_h1_rf.joblib` | Touch Handwriting | 9 Dynamic Kinematic Features | `d3568c34ad6020f793af85913f251a32119754d9e7c3b77cade9f91f1abd22ef` |
| `research/results/frozen_pilot_model_manifest.json` | Manifest | Config & Specs | `01e2272b4725947cc5bc3427479b688b2bdf599c65dfde4e91659c3b33bed620` |

---

## 🛠 Technology Stack

- **Backend:** Python 3.11+, FastAPI, Uvicorn, Pydantic v2, NumPy, SciPy, pandas, scikit-learn, joblib
- **Frontend:** Vanilla HTML5, CSS3 (Mobile-First Responsive Design), JavaScript (ES6+), Chart.js, HTML5 Audio API, Canvas API
- **Android App:** Kotlin, Jetpack Compose, Retrofit2, OkHttp3, Android AudioRecord API
- **Testing:** Pytest (179 tests), Gradle Android Unit Tests (5 tests)

---

## 🌐 Production Cloud Deployment & Local Setup

### Running Locally

```bash
# 1. Clone repository
git clone https://github.com/your-username/parkinson-screen.git
cd parkinson-screen

# 2. Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1   # On Windows
source venv/bin/activate      # On Linux/macOS

# 3. Install production requirements
pip install -r requirements.txt

# 4. Start production FastAPI server
uvicorn mobile_app.main:app --host 0.0.0.0 --port 8000
```

Access the Web Application Interface at: [http://127.0.0.1:8000/web_test_interface](http://127.0.0.1:8000/web_test_interface)  
Access Swagger API Documentation at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Cloud Deployment (Render, Heroku, Railway, Koyeb)

The application includes a production `Procfile` binding to cloud-provided `$PORT`:

```text
web: uvicorn mobile_app.main:app --host 0.0.0.0 --port $PORT
```

---

## 📊 Automated Test Suite & Verification

Run the full automated test suite:

```bash
# Run 179 backend pytest unit tests
python -m pytest -v --tb=short

# Run 5 Android unit tests
cd android_app
./gradlew testDebugUnitTest
```

Verification Results:
- **Pytest Test Suite:** 179 / 179 PASSED
- **Android Unit Tests:** 5 / 5 PASSED
- **SHA-256 Hashes:** 100% UNCHANGED
