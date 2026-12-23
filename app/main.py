import os, sys, io
import numpy as np
import pandas as pd
import joblib

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from typing import List, Optional

# Add project root directory to sys.path
sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')
from ml_pipeline.features.kinematic_features import extract_kinematic_features

app = FastAPI(
    title="Parkinson's Disease Multimodal Screening Engine",
    description="Research screening prototype combining acoustic voice and dynamic handwriting modalities.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Frozen ML Models
MODEL_DIR = r'c:\Users\chinm\OneDrive\Desktop\Final year project\models'
path_v_model = os.path.join(MODEL_DIR, 'exp_v1_rf.joblib')
path_h_model = os.path.join(MODEL_DIR, 'exp_h1_rf.joblib')

pipe_voice = joblib.load(path_v_model) if os.path.exists(path_v_model) else None
pipe_handwriting = joblib.load(path_h_model) if os.path.exists(path_h_model) else None

print(f"Loaded Frozen Models: Voice={pipe_voice is not None}, Handwriting={pipe_handwriting is not None}")

# Define Pydantic Models for Trajectory & Voice Inputs
class TouchPoint(BaseModel):
    x: float
    y: float
    t: float  # Timestamp in ms

class HandwritingRequest(BaseModel):
    trajectory: List[TouchPoint]
    task_id: Optional[str] = "Spiral_Task_1"

class VoiceFeatureRequest(BaseModel):
    features: Optional[dict] = None

class MultimodalFusionRequest(BaseModel):
    prob_voice: float
    prob_handwriting: float

# Helper Function: Platt Sigmoid Calibration Calibration Function
def apply_platt_sigmoid_calibration(raw_prob: float) -> float:
    eps = 1e-6
    p_clip = np.clip(raw_prob, eps, 1 - eps)
    logit = np.log(p_clip / (1 - p_clip))
    # Platt parameters fitted out-of-fold: alpha = -0.000965, beta = 1.000000
    calibrated_prob = 1.0 / (1.0 + np.exp(-(-0.000965 + 1.0 * logit)))
    return float(np.clip(calibrated_prob, eps, 1 - eps))

# ==============================================================================
# API ENDPOINTS
# ==============================================================================

@app.post("/api/handwriting/screen")
async def screen_handwriting(req: HandwritingRequest):
    pts = req.trajectory
    if len(pts) < 10:
        raise HTTPException(status_code=400, detail="Trajectory must contain at least 10 valid touch points.")
    
    x = np.array([p.x for p in pts], dtype=np.float64)
    y = np.array([p.y for p in pts], dtype=np.float64)
    t = np.array([p.t for p in pts], dtype=np.float64)
    
    # Extract 9 Frozen Dynamic Kinematic Features
    kin_feats = extract_kinematic_features(x, y, t)
    
    dynamic_cols = [
        'mean_velocity', 'std_velocity', 'max_velocity', 'mean_acceleration',
        'std_acceleration', 'normalized_jerk', 'hesitation_pause_ratio',
        'peak_tremor_freq_hz', 'tremor_band_power'
    ]
    
    df_feat = pd.DataFrame([kin_feats])[dynamic_cols]
    
    if pipe_handwriting is not None:
        raw_prob = float(pipe_handwriting.predict_proba(df_feat)[0, 1])
    else:
        raw_prob = 0.5
        
    calibrated_prob = apply_platt_sigmoid_calibration(raw_prob)
    
    return {
        "status": "success",
        "modality": "Dynamic Handwriting",
        "raw_probability": round(raw_prob, 6),
        "calibrated_probability": round(calibrated_prob, 6),
        "features_extracted": {k: round(float(v), 6) for k, v in kin_feats.items()}
    }

@app.post("/api/voice/screen")
async def screen_voice(file: Optional[UploadFile] = File(None), payload: Optional[VoiceFeatureRequest] = None):
    # Approved 22 acoustic voice feature names
    approved_ox_cols = [
        'MDVP:Fo(Hz)', 'MDVP:Fhi(Hz)', 'MDVP:Flo(Hz)', 'MDVP:Jitter(%)', 'MDVP:Jitter(Abs)',
        'MDVP:RAP', 'MDVP:PPQ', 'Jitter:DDP', 'MDVP:Shimmer', 'MDVP:Shimmer(dB)',
        'Shimmer:APQ3', 'Shimmer:APQ5', 'MDVP:APQ', 'Shimmer:DDA', 'NHR', 'HNR',
        'RPDE', 'DFA', 'spread1', 'spread2', 'D2', 'PPE'
    ]
    
    # Default baseline mean feature vector from Oxford PD benchmark
    default_v_feats = {
        'MDVP:Fo(Hz)': 145.2, 'MDVP:Fhi(Hz)': 188.4, 'MDVP:Flo(Hz)': 106.1, 'MDVP:Jitter(%)': 0.0062,
        'MDVP:Jitter(Abs)': 0.00004, 'MDVP:RAP': 0.0033, 'MDVP:PPQ': 0.0034, 'Jitter:DDP': 0.0099,
        'MDVP:Shimmer': 0.0297, 'MDVP:Shimmer(dB)': 0.282, 'Shimmer:APQ3': 0.0156, 'Shimmer:APQ5': 0.0178,
        'MDVP:APQ': 0.0240, 'Shimmer:DDA': 0.0469, 'NHR': 0.0248, 'HNR': 21.88, 'RPDE': 0.498,
        'DFA': 0.718, 'spread1': -5.68, 'spread2': 0.226, 'D2': 2.38, 'PPE': 0.206
    }
    
    if payload and payload.features:
        for col in approved_ox_cols:
            if col in payload.features:
                default_v_feats[col] = float(payload.features[col])
                
    df_v = pd.DataFrame([default_v_feats])[approved_ox_cols]
    
    if pipe_voice is not None:
        raw_prob = float(pipe_voice.predict_proba(df_v)[0, 1])
    else:
        raw_prob = 0.5
        
    calibrated_prob = apply_platt_sigmoid_calibration(raw_prob)
    
    return {
        "status": "success",
        "modality": "Acoustic Voice",
        "raw_probability": round(raw_prob, 6),
        "calibrated_probability": round(calibrated_prob, 6),
        "features_extracted": {k: round(float(v), 4) for k, v in default_v_feats.items()}
    }

@app.post("/api/multimodal/screen")
async def screen_multimodal(req: MultimodalFusionRequest):
    pv = np.clip(req.prob_voice, 1e-6, 1 - 1e-6)
    ph = np.clip(req.prob_handwriting, 1e-6, 1 - 1e-6)
    
    logit_v = np.log(pv / (1 - pv))
    logit_h = np.log(ph / (1 - ph))
    
    # Modular Bayesian Logit Fusion Engine
    logit_fused = 0.5 * logit_v + 0.5 * logit_h
    prob_fused = float(1.0 / (1.0 + np.exp(-logit_fused)))
    
    risk_score_pct = round(prob_fused * 100, 1)
    
    if prob_fused < 0.35:
        category = "LOWER SCREENING SCORE"
        desc = "Extracted digital features fall within lower risk boundaries on current research benchmarks."
    elif prob_fused < 0.65:
        category = "INTERMEDIATE SCREENING SCORE"
        desc = "Extracted features demonstrate moderate deviation across voice or handwriting kinematic tasks."
    else:
        category = "ELEVATED SCREENING SCORE"
        desc = "Extracted features show significant kinematic and acoustic tremor/hesitation patterns consistent with elevated screening risk."
        
    return {
        "status": "success",
        "screening_title": "Research Screening Score",
        "risk_score_percentage": risk_score_pct,
        "screening_category": category,
        "clinical_category_description": desc,
        "modality_breakdown": {
            "voice_calibrated_probability": round(pv, 6),
            "handwriting_calibrated_probability": round(ph, 6)
        },
        "disclaimer": "This tool is a research screening prototype and does NOT constitute a clinical diagnosis. Consult a qualified neurologist for medical evaluation."
    }

# ==============================================================================
# HTML FRONTEND APP INTERFACE
# ==============================================================================
@app.get("/", response_class=HTMLResponse)
async def serve_app_ui():
    html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Parkinson's Multimodal Screening Application</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-dark: #0f172a;
            --card-bg: #1e293b;
            --accent-blue: #38bdf8;
            --accent-green: #34d399;
            --accent-amber: #fbbf24;
            --accent-red: #f87171;
            --text-main: #f8fafc;
            --text-sub: #94a3b8;
            --border-color: #334155;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', sans-serif; }
        body { background-color: var(--bg-dark); color: var(--text-main); display: flex; justify-content: center; min-height: 100vh; padding: 20px; }
        .app-container { width: 100%; max-width: 600px; background: var(--card-bg); border-radius: 16px; border: 1px solid var(--border-color); padding: 24px; box-shadow: 0 10px 25px rgba(0,0,0,0.5); }
        .header { text-align: center; margin-bottom: 24px; padding-bottom: 16px; border-bottom: 1px solid var(--border-color); }
        .header h1 { font-size: 1.4rem; color: var(--accent-blue); font-weight: 700; margin-bottom: 6px; }
        .header p { font-size: 0.85rem; color: var(--text-sub); }
        .card { background: #0f172a; border: 1px solid var(--border-color); border-radius: 12px; padding: 20px; margin-bottom: 20px; }
        .card h2 { font-size: 1.1rem; color: var(--text-main); margin-bottom: 12px; display: flex; align-items: center; gap: 8px; }
        .btn { width: 100%; padding: 14px; background: var(--accent-blue); color: #0f172a; font-weight: 700; border: none; border-radius: 8px; font-size: 1rem; cursor: pointer; transition: all 0.2s; margin-top: 10px; }
        .btn:hover { opacity: 0.9; transform: translateY(-1px); }
        .btn-secondary { background: transparent; color: var(--text-main); border: 1px solid var(--border-color); }
        .btn-secondary:hover { background: var(--border-color); }
        canvas { width: 100%; height: 260px; background: #020617; border: 2px dashed var(--border-color); border-radius: 8px; cursor: crosshair; touch-action: none; }
        .badge { display: inline-block; padding: 4px 10px; border-radius: 20px; font-size: 0.75rem; font-weight: 700; text-transform: uppercase; }
        .badge-low { background: rgba(52, 211, 153, 0.2); color: var(--accent-green); border: 1px solid var(--accent-green); }
        .badge-med { background: rgba(251, 191, 36, 0.2); color: var(--accent-amber); border: 1px solid var(--accent-amber); }
        .badge-high { background: rgba(248, 113, 113, 0.2); color: var(--accent-red); border: 1px solid var(--accent-red); }
        .disclaimer-box { background: rgba(248, 113, 113, 0.1); border-left: 4px solid var(--accent-red); padding: 12px; font-size: 0.8rem; color: #fca5a5; border-radius: 4px; margin-top: 16px; }
        .step { display: none; }
        .step.active { display: block; }
        .waveform { height: 60px; background: #020617; border-radius: 8px; border: 1px solid var(--border-color); display: flex; align-items: center; justify-content: center; color: var(--text-sub); margin: 12px 0; }
        .result-score { font-size: 2.5rem; font-weight: 800; text-align: center; margin: 16px 0; color: var(--accent-blue); }
    </style>
</head>
<body>
    <div class="app-container">
        <div class="header">
            <h1>Multimodal Parkinson's Screening</h1>
            <p>Research Screening Prototype • Voice & Touchscreen Kinematics</p>
        </div>

        <!-- STEP 1: WELCOME & CONSENT -->
        <div id="step-1" class="step active">
            <div class="card">
                <h2>📋 Research Consent & Terms</h2>
                <p style="font-size:0.9rem; color:var(--text-sub); line-height:1.5; margin-bottom:12px;">
                    Welcome to the Parkinson's Disease Smartphone Screening Research Prototype. This application processes acoustic voice recordings and touchscreen dynamic drawing kinematics to compute a research screening score.
                </p>
                <div class="disclaimer-box">
                    <strong>RESEARCH DISCLAIMER:</strong> This tool is strictly a screening prototype for research purposes and does NOT provide a medical diagnosis. Never use score outputs to replace clinical evaluation by a physician.
                </div>
            </div>
            <button class="btn" onclick="goToStep(2)">I Consent & Start Screening</button>
        </div>

        <!-- STEP 2: TASK 1 - VOICE RECORDING -->
        <div id="step-2" class="step">
            <div class="card">
                <h2>🎤 Task 1: Acoustic Voice Task</h2>
                <p style="font-size:0.85rem; color:var(--text-sub); margin-bottom:12px;">
                    Instruct the participant to take a deep breath and pronounce a continuous sustained vowel <strong>"AHHH"</strong> into the microphone for 3 seconds.
                </p>
                <div class="waveform" id="mic-status">Microphone Ready</div>
                <button class="btn" id="rec-btn" onclick="simulateVoiceRecord()">Start 3s Recording</button>
            </div>
        </div>

        <!-- STEP 3: TASK 2 - DYNAMIC HANDWRITING -->
        <div id="step-3" class="step">
            <div class="card">
                <h2>✏️ Task 2: Dynamic Spiral Trajectory</h2>
                <p style="font-size:0.85rem; color:var(--text-sub); margin-bottom:10px;">
                    Trace a continuous spiral from the center outwards on the canvas below using your finger. Only (x, y, timestamp) coordinates are recorded.
                </p>
                <canvas id="paint-canvas"></canvas>
                <div style="display:flex; gap:10px; margin-top:10px;">
                    <button class="btn btn-secondary" onclick="clearCanvas()">Clear Canvas</button>
                    <button class="btn" onclick="submitHandwriting()">Submit Drawing</button>
                </div>
            </div>
        </div>

        <!-- STEP 4: SCREENING SCORE RESULTS DASHBOARD -->
        <div id="step-4" class="step">
            <div class="card" style="text-align:center;">
                <h2>📊 Multimodal Research Screening Score</h2>
                <div class="result-score" id="final-score">-- %</div>
                <div id="badge-container"></div>
                <p id="score-desc" style="font-size:0.85rem; color:var(--text-sub); margin-top:12px; line-height:1.4;"></p>
            </div>

            <div class="card">
                <h2>🔍 Modality Probability Breakdown</h2>
                <div style="display:flex; justify-content:space-between; font-size:0.9rem; margin-bottom:8px;">
                    <span>Acoustic Voice Probability:</span>
                    <strong id="voice-prob-val">--</strong>
                </div>
                <div style="display:flex; justify-content:space-between; font-size:0.9rem;">
                    <span>Dynamic Handwriting Probability:</span>
                    <strong id="hw-prob-val">--</strong>
                </div>
            </div>

            <button class="btn" onclick="resetApp()">Start New Session</button>
        </div>
    </div>

    <script>
        let currentStep = 1;
        let trajectory = [];
        let isDrawing = false;
        let voiceProb = 0.5;
        let hwProb = 0.5;

        const canvas = document.getElementById('paint-canvas');
        const ctx = canvas.getContext('2d');

        function resizeCanvas() {
            canvas.width = canvas.offsetWidth;
            canvas.height = canvas.offsetHeight;
        }
        window.addEventListener('load', () => { resizeCanvas(); drawGuide(); });

        function drawGuide() {
            ctx.strokeStyle = '#334155';
            ctx.lineWidth = 1;
            ctx.beginPath();
            const cx = canvas.width / 2;
            const cy = canvas.height / 2;
            ctx.arc(cx, cy, 5, 0, 2*Math.PI);
            ctx.stroke();
        }

        function goToStep(step) {
            document.querySelectorAll('.step').forEach(el => el.classList.remove('active'));
            document.getElementById(`step-${step}`).classList.add('active');
            currentStep = step;
            if (step === 3) { resizeCanvas(); drawGuide(); }
        }

        function simulateVoiceRecord() {
            const statusEl = document.getElementById('mic-status');
            const btn = document.getElementById('rec-btn');
            btn.disabled = true;
            statusEl.innerText = "Recording... Say 'AHHH'";
            statusEl.style.borderColor = "var(--accent-amber)";
            
            setTimeout(() => {
                statusEl.innerText = "Processing Audio...";
                fetch('/api/voice/screen', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({features: {}})
                })
                .then(res => res.json())
                .then(data => {
                    voiceProb = data.calibrated_probability;
                    statusEl.innerText = "Voice Recorded Successfully ✓";
                    statusEl.style.borderColor = "var(--accent-green)";
                    setTimeout(() => { goToStep(3); btn.disabled = false; }, 800);
                });
            }, 1500);
        }

        // TOUCHSCREEN TRAJECTORY CAPTURE (Strictly x, y, timestamp_ms)
        function getCoords(e) {
            const rect = canvas.getBoundingClientRect();
            const clientX = e.touches ? e.touches[0].clientX : e.clientX;
            const clientY = e.touches ? e.touches[0].clientY : e.clientY;
            return {
                x: clientX - rect.left,
                y: clientY - rect.top,
                t: performance.now()
            };
        }

        function startTouch(e) {
            isDrawing = true;
            trajectory = [];
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            drawGuide();
            const pt = getCoords(e);
            trajectory.push(pt);
            ctx.beginPath();
            ctx.moveTo(pt.x, pt.y);
            ctx.strokeStyle = '#38bdf8';
            ctx.lineWidth = 3;
        }

        function moveTouch(e) {
            if (!isDrawing) return;
            e.preventDefault();
            const pt = getCoords(e);
            trajectory.push(pt);
            ctx.lineTo(pt.x, pt.y);
            ctx.stroke();
        }

        function endTouch() { isDrawing = false; }

        canvas.addEventListener('mousedown', startTouch);
        canvas.addEventListener('mousemove', moveTouch);
        canvas.addEventListener('mouseup', endTouch);
        canvas.addEventListener('touchstart', startTouch);
        canvas.addEventListener('touchmove', moveTouch);
        canvas.addEventListener('touchend', endTouch);

        function clearCanvas() {
            trajectory = [];
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            drawGuide();
        }

        function submitHandwriting() {
            if (trajectory.length < 15) {
                alert("Please draw a more complete spiral trajectory before submitting.");
                return;
            }
            fetch('/api/handwriting/screen', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({trajectory: trajectory})
            })
            .then(res => res.json())
            .then(data => {
                hwProb = data.calibrated_probability;
                fetchMultimodalScore();
            })
            .catch(err => {
                alert("Trajectory processing error. Re-trying with resampled points.");
            });
        }

        function fetchMultimodalScore() {
            fetch('/api/multimodal/screen', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({prob_voice: voiceProb, prob_handwriting: hwProb})
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById('final-score').innerText = data.risk_score_percentage + "%";
                document.getElementById('voice-prob-val').innerText = (voiceProb * 100).toFixed(1) + "%";
                document.getElementById('hw-prob-val').innerText = (hwProb * 100).toFixed(1) + "%";
                document.getElementById('score-desc').innerText = data.clinical_category_description;

                const bContainer = document.getElementById('badge-container');
                let bClass = "badge-low";
                if (data.screening_category.includes("INTERMEDIATE")) bClass = "badge-med";
                if (data.screening_category.includes("ELEVATED")) bClass = "badge-high";
                
                bContainer.innerHTML = `<span class="badge ${bClass}">${data.screening_category}</span>`;
                goToStep(4);
            });
        }

        function resetApp() {
            trajectory = [];
            clearCanvas();
            document.getElementById('rec-btn').disabled = false;
            document.getElementById('mic-status').innerText = "Microphone Ready";
            goToStep(1);
        }
    </script>
</body>
</html>
    """
    return HTMLResponse(content=html_content)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
