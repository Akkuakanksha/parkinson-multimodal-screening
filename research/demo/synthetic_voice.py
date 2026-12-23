"""
Synthetic Acoustic Voice Feature & Signal Generator for Demo & Simulation
========================================================================
Generates mathematically reproducible (seed=42) acoustic voice feature sets
and synthetic PCM audio waveforms for healthy and PD-like voice demonstrations.

Guarantees 0 database persistence and complete isolation from production pilot data.
"""

import numpy as np
import io, wave
from typing import Dict, Any, Tuple

DEFAULT_SEED = 42

APPROVED_OXFORD_COLS = [
    'MDVP:Fo(Hz)', 'MDVP:Fhi(Hz)', 'MDVP:Flo(Hz)', 'MDVP:Jitter(%)', 'MDVP:Jitter(Abs)',
    'MDVP:RAP', 'MDVP:PPQ', 'Jitter:DDP', 'MDVP:Shimmer', 'MDVP:Shimmer(dB)',
    'Shimmer:APQ3', 'Shimmer:APQ5', 'MDVP:APQ', 'Shimmer:DDA', 'NHR', 'HNR',
    'RPDE', 'DFA', 'spread1', 'spread2', 'D2', 'PPE'
]

def generate_healthy_voice_features(seed: int = DEFAULT_SEED) -> Dict[str, float]:
    """
    Generates synthetic healthy sustained /a/ phonation acoustic features.
    Characteristics:
    - Normal mean pitch (F0 = 148 Hz)
    - Low jitter (0.0032 = 0.32%)
    - Low shimmer (0.0195 = 1.95%)
    - High Noise-to-Harmonics Ratio (HNR = 24.5 dB)
    - Low Recurrence Period Density Entropy (RPDE = 0.412)
    - Low Pitch Period Entropy (PPE = 0.142)
    """
    rng = np.random.default_rng(seed)
    
    feats = {
        'MDVP:Fo(Hz)': round(148.5 + rng.normal(0, 0.5), 2),
        'MDVP:Fhi(Hz)': round(165.2 + rng.normal(0, 0.5), 2),
        'MDVP:Flo(Hz)': round(135.0 + rng.normal(0, 0.5), 2),
        'MDVP:Jitter(%)': 0.0032,
        'MDVP:Jitter(Abs)': 0.000021,
        'MDVP:RAP': 0.0016,
        'MDVP:PPQ': 0.0018,
        'Jitter:DDP': 0.0048,
        'MDVP:Shimmer': 0.0195,
        'MDVP:Shimmer(dB)': 0.175,
        'Shimmer:APQ3': 0.0098,
        'Shimmer:APQ5': 0.0112,
        'MDVP:APQ': 0.0152,
        'Shimmer:DDA': 0.0294,
        'NHR': 0.0085,
        'HNR': 24.52,
        'RPDE': 0.412,
        'DFA': 0.658,
        'spread1': -6.42,
        'spread2': 0.185,
        'D2': 2.12,
        'PPE': 0.142
    }
    return feats

def generate_pd_like_voice_features(seed: int = DEFAULT_SEED) -> Dict[str, float]:
    """
    Generates synthetic PD-like sustained /a/ phonation acoustic features.
    Characteristics:
    - Reduced pitch range (monotone, F0 = 122 Hz)
    - Elevated jitter (0.0128 = 1.28%)
    - Elevated shimmer (0.0582 = 5.82%)
    - Reduced Harmonics-to-Noise Ratio (HNR = 15.2 dB)
    - Increased RPDE entropy (0.645) and PPE pitch entropy (0.348)
    """
    rng = np.random.default_rng(seed)
    
    feats = {
        'MDVP:Fo(Hz)': round(122.4 + rng.normal(0, 0.5), 2),
        'MDVP:Fhi(Hz)': round(132.8 + rng.normal(0, 0.5), 2),
        'MDVP:Flo(Hz)': round(112.1 + rng.normal(0, 0.5), 2),
        'MDVP:Jitter(%)': 0.0128,
        'MDVP:Jitter(Abs)': 0.000085,
        'MDVP:RAP': 0.0068,
        'MDVP:PPQ': 0.0072,
        'Jitter:DDP': 0.0204,
        'MDVP:Shimmer': 0.0582,
        'MDVP:Shimmer(dB)': 0.542,
        'Shimmer:APQ3': 0.0312,
        'Shimmer:APQ5': 0.0354,
        'MDVP:APQ': 0.0482,
        'Shimmer:DDA': 0.0936,
        'NHR': 0.0485,
        'HNR': 15.24,
        'RPDE': 0.645,
        'DFA': 0.785,
        'spread1': -4.12,
        'spread2': 0.312,
        'D2': 2.85,
        'PPE': 0.348
    }
    return feats

def generate_synthetic_audio_wav(
    duration_sec: float = 3.0,
    sample_rate: int = 16000,
    is_pd_like: bool = False,
    seed: int = DEFAULT_SEED
) -> bytes:
    """
    Generates 3-second 16kHz PCM WAV audio file bytes representing sustained /a/ phonation.
    Healthy: Smooth fundamental harmonic synthesis (150 Hz + harmonics).
    PD-like: Fundamental harmonic synthesis with 5.2 Hz micro-tremor pitch modulation and shimmer noise.
    """
    rng = np.random.default_rng(seed)
    num_samples = int(duration_sec * sample_rate)
    t = np.linspace(0.0, duration_sec, num_samples, endpoint=False)
    
    f0 = 122.0 if is_pd_like else 148.0
    
    if is_pd_like:
        # Add 5.2 Hz micro-tremor frequency modulation & amplitude shimmer
        f0_mod = f0 + 4.5 * np.sin(2.0 * np.pi * 5.2 * t)
        phase = 2.0 * np.pi * np.cumsum(f0_mod) / sample_rate
        signal = 0.5 * np.sin(phase) + 0.25 * np.sin(2 * phase) + 0.12 * np.sin(3 * phase)
        # Add slight shimmer amplitude modulation + noise
        shimmer = 1.0 + 0.15 * np.sin(2.0 * np.pi * 10.4 * t)
        noise = rng.normal(0, 0.05, num_samples)
        signal = (signal * shimmer) + noise
    else:
        # Smooth sustained harmonic vowel synthesis
        phase = 2.0 * np.pi * f0 * t
        signal = 0.6 * np.sin(phase) + 0.3 * np.sin(2 * phase) + 0.15 * np.sin(3 * phase)
        noise = rng.normal(0, 0.01, num_samples)
        signal = signal + noise
        
    # Normalize to 16-bit PCM integer range
    signal = np.clip(signal, -1.0, 1.0)
    audio_int16 = (signal * 32767.0).astype(np.int16)
    
    byte_io = io.BytesIO()
    with wave.open(byte_io, 'wb') as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(audio_int16.tobytes())
        
    return byte_io.getvalue()
