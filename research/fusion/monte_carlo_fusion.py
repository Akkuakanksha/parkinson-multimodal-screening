"""
Monte Carlo Uncertainty-Aware Fusion Research Module
=====================================================
Version: mc_fusion_v1.0

This research module implements Monte Carlo uncertainty-aware multimodal probability
fusion for calibrated acoustic voice and dynamic handwriting predictions.

Key Scientific Principles:
1. Calibrated Input Probabilities: Accepts Platt-calibrated voice and handwriting probabilities.
2. Explicit Uncertainty Representation: Models input prediction uncertainty in logit space
   using configurable standard deviation parameters (sigma_voice, sigma_hw).
3. Reproducible Sampling: Uses a fixed random seed to guarantee deterministic evaluation.
4. Fused Distribution Metrics: Returns sample distribution mean, median, standard deviation,
   and 2.5th / 97.5th percentiles (95% credible interval).
5. Ground-Truth Isolation: Operates strictly on model prediction probabilities without
   accessing locked-test or clinical ground truth labels.
"""

import numpy as np
from typing import Dict, Any, Optional

VERSION = "mc_fusion_v1.0"
DEFAULT_SEED = 42
DEFAULT_NUM_SAMPLES = 10000
DEFAULT_SIGMA_VOICE = 0.08
DEFAULT_SIGMA_HW = 0.08
DEFAULT_WEIGHT_VOICE = 0.30
DEFAULT_WEIGHT_HW = 0.70

def probability_to_logit(prob: float, eps: float = 1e-6) -> float:
    """Converts a probability value p into logit space with numerical clipping."""
    p_clipped = float(np.clip(prob, eps, 1.0 - eps))
    return float(np.log(p_clipped / (1.0 - p_clipped)))

def logit_to_probability(logit: float, eps: float = 1e-6) -> float:
    """Converts a logit value z back to probability space with numerical clipping."""
    prob = 1.0 / (1.0 + np.exp(-logit))
    return float(np.clip(prob, eps, 1.0 - eps))

def run_monte_carlo_fusion(
    prob_voice: float,
    prob_handwriting: float,
    sigma_voice: float = DEFAULT_SIGMA_VOICE,
    sigma_hw: float = DEFAULT_SIGMA_HW,
    weight_voice: float = DEFAULT_WEIGHT_VOICE,
    weight_hw: float = DEFAULT_WEIGHT_HW,
    num_samples: int = DEFAULT_NUM_SAMPLES,
    seed: int = DEFAULT_SEED
) -> Dict[str, Any]:
    """
    Performs Monte Carlo uncertainty-aware multimodal fusion.

    Parameters:
    -----------
    prob_voice : float
        Calibrated probability score for acoustic voice task (0.0 to 1.0).
    prob_handwriting : float
        Calibrated probability score for dynamic handwriting task (0.0 to 1.0).
    sigma_voice : float
        Standard error / uncertainty estimate in logit space for voice prediction.
    sigma_hw : float
        Standard error / uncertainty estimate in logit space for handwriting prediction.
    weight_voice : float
        Fusion weight assigned to voice modality (default 0.50).
    weight_hw : float
        Fusion weight assigned to handwriting modality (default 0.50).
    num_samples : int
        Number of Monte Carlo random samples to draw (default 10,000).
    seed : int
        Random seed for reproducible sample generation (default 42).

    Returns:
    --------
    dict containing:
        - mean: Mean fused probability across Monte Carlo draws
        - median: 50th percentile of fused probability distribution
        - std: Standard deviation of fused probability distribution
        - percentile_2_5: 2.5th percentile (lower 95% bound)
        - percentile_97_5: 97.5th percentile (upper 95% bound)
        - samples: List of Monte Carlo fused probabilities
        - fusion_config: Complete configuration parameters & version tag
    """
    if not (0.0 <= prob_voice <= 1.0):
        raise ValueError(f"prob_voice must be between 0.0 and 1.0, got {prob_voice}")
    if not (0.0 <= prob_handwriting <= 1.0):
        raise ValueError(f"prob_handwriting must be between 0.0 and 1.0, got {prob_handwriting}")

    # Set random seed for reproducibility
    rng = np.random.default_rng(seed)

    # Convert calibrated probabilities to logit space
    logit_v = probability_to_logit(prob_voice)
    logit_h = probability_to_logit(prob_handwriting)

    # Sample logit distributions assuming normal uncertainty models
    samples_v_logit = rng.normal(loc=logit_v, scale=sigma_voice, size=num_samples)
    samples_h_logit = rng.normal(loc=logit_h, scale=sigma_hw, size=num_samples)

    # Fuse logit distributions according to weights
    w_sum = weight_voice + weight_hw
    norm_w_v = weight_voice / w_sum if w_sum > 0 else 0.5
    norm_w_h = weight_hw / w_sum if w_sum > 0 else 0.5

    fused_logits = norm_w_v * samples_v_logit + norm_w_h * samples_h_logit

    # Transform back to probability space
    fused_probs = 1.0 / (1.0 + np.exp(-fused_logits))
    fused_probs = np.clip(fused_probs, 1e-6, 1.0 - 1e-6)

    # Calculate summary metrics
    mean_val = float(np.mean(fused_probs))
    median_val = float(np.median(fused_probs))
    std_val = float(np.std(fused_probs, ddof=1))
    p2_5 = float(np.percentile(fused_probs, 2.5))
    p97_5 = float(np.percentile(fused_probs, 97.5))

    config = {
        "fusion_version": VERSION,
        "seed": seed,
        "num_samples": num_samples,
        "input_prob_voice": round(prob_voice, 6),
        "input_prob_handwriting": round(prob_handwriting, 6),
        "sigma_voice": sigma_voice,
        "sigma_hw": sigma_hw,
        "weight_voice": norm_w_v,
        "weight_hw": norm_w_h,
        "ground_truth_isolated": True
    }

    return {
        "mean": round(mean_val, 6),
        "median": round(median_val, 6),
        "std": round(std_val, 6),
        "percentile_2_5": round(p2_5, 6),
        "percentile_97_5": round(p97_5, 6),
        "samples": fused_probs.tolist(),
        "fusion_config": config
    }
