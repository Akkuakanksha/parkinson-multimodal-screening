"""
Multimodal Fusion Engine Architecture
=====================================
Versioned framework for comparative research across 5 fusion strategies:
1. Voice-Only (VOICE_ONLY_V1)
2. Handwriting-Only (HANDWRITING_ONLY_V1)
3. Simple Probability Average (SIMPLE_AVG_V1)
4. Weighted Probability Fusion (WEIGHTED_PROB_V1)
5. Monte Carlo Uncertainty-Aware Fusion (MONTE_CARLO_V1)
"""

import numpy as np
from typing import Dict, Any, Optional
from research.fusion.monte_carlo_fusion import run_monte_carlo_fusion, VERSION as MC_VERSION

FUSION_METHOD_VERSIONS = {
    "voice_only": "VOICE_ONLY_V1",
    "handwriting_only": "HANDWRITING_ONLY_V1",
    "simple_average": "SIMPLE_AVG_V1",
    "weighted_probability": "WEIGHTED_PROB_V1",
    "monte_carlo_uncertainty": MC_VERSION
}

class MultimodalFusionEngine:
    """
    Unified fusion engine executing and logging versioned multimodal fusion calculations.
    """

    @staticmethod
    def fuse_voice_only(prob_voice: float) -> Dict[str, Any]:
        """Method 1: Voice-only baseline probability."""
        p_v = float(np.clip(prob_voice, 0.0, 1.0))
        return {
            "method": "voice_only",
            "version": FUSION_METHOD_VERSIONS["voice_only"],
            "fused_probability": round(p_v, 6),
            "inputs": {"prob_voice": p_v}
        }

    @staticmethod
    def fuse_handwriting_only(prob_hw: float) -> Dict[str, Any]:
        """Method 2: Handwriting-only baseline probability."""
        p_h = float(np.clip(prob_hw, 0.0, 1.0))
        return {
            "method": "handwriting_only",
            "version": FUSION_METHOD_VERSIONS["handwriting_only"],
            "fused_probability": round(p_h, 6),
            "inputs": {"prob_handwriting": p_h}
        }

    @staticmethod
    def fuse_simple_average(prob_voice: float, prob_hw: float) -> Dict[str, Any]:
        """Method 3: Simple probability average (p_voice + p_hw) / 2."""
        p_v = float(np.clip(prob_voice, 0.0, 1.0))
        p_h = float(np.clip(prob_hw, 0.0, 1.0))
        p_fused = (p_v + p_h) / 2.0
        return {
            "method": "simple_average",
            "version": FUSION_METHOD_VERSIONS["simple_average"],
            "fused_probability": round(p_fused, 6),
            "inputs": {"prob_voice": p_v, "prob_handwriting": p_h}
        }

    @staticmethod
    def fuse_weighted_probability(
        prob_voice: float,
        prob_hw: float,
        weight_voice: float = 0.50,
        weight_hw: float = 0.50
    ) -> Dict[str, Any]:
        """Method 4: Weighted linear probability combination."""
        p_v = float(np.clip(prob_voice, 0.0, 1.0))
        p_h = float(np.clip(prob_hw, 0.0, 1.0))
        total_w = weight_voice + weight_hw
        w_v = weight_voice / total_w if total_w > 0 else 0.5
        w_h = weight_hw / total_w if total_w > 0 else 0.5
        p_fused = w_v * p_v + w_h * p_h
        return {
            "method": "weighted_probability",
            "version": FUSION_METHOD_VERSIONS["weighted_probability"],
            "fused_probability": round(p_fused, 6),
            "weights": {"weight_voice": w_v, "weight_handwriting": w_h},
            "inputs": {"prob_voice": p_v, "prob_handwriting": p_h}
        }

    @staticmethod
    def fuse_monte_carlo(
        prob_voice: float,
        prob_hw: float,
        sigma_voice: float = 0.08,
        sigma_hw: float = 0.08,
        weight_voice: float = 0.50,
        weight_hw: float = 0.50,
        num_samples: int = 10000,
        seed: int = 42
    ) -> Dict[str, Any]:
        """Method 5: Monte Carlo uncertainty-aware probability fusion."""
        mc_results = run_monte_carlo_fusion(
            prob_voice=prob_voice,
            prob_handwriting=prob_hw,
            sigma_voice=sigma_voice,
            sigma_hw=sigma_hw,
            weight_voice=weight_voice,
            weight_hw=weight_hw,
            num_samples=num_samples,
            seed=seed
        )
        return {
            "method": "monte_carlo_uncertainty",
            "version": FUSION_METHOD_VERSIONS["monte_carlo_uncertainty"],
            "fused_probability": mc_results["mean"],
            "mc_summary": {
                "mean": mc_results["mean"],
                "median": mc_results["median"],
                "std": mc_results["std"],
                "percentile_2_5": mc_results["percentile_2_5"],
                "percentile_97_5": mc_results["percentile_97_5"]
            },
            "fusion_config": mc_results["fusion_config"]
        }

    @classmethod
    def evaluate_all_fusion_methods(
        cls,
        prob_voice: float,
        prob_hw: float,
        weight_voice: float = 0.50,
        weight_hw: float = 0.50
    ) -> Dict[str, Any]:
        """Executes all 5 fusion strategies for comparative evaluation."""
        return {
            "voice_only": cls.fuse_voice_only(prob_voice),
            "handwriting_only": cls.fuse_handwriting_only(prob_hw),
            "simple_average": cls.fuse_simple_average(prob_voice, prob_hw),
            "weighted_probability": cls.fuse_weighted_probability(prob_voice, prob_hw, weight_voice, weight_hw),
            "monte_carlo_uncertainty": cls.fuse_monte_carlo(prob_voice, prob_hw, weight_voice=weight_voice, weight_hw=weight_hw)
        }
