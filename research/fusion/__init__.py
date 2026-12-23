"""
Research Fusion Methods Package
================================
Provides versioned multimodal fusion comparison modules, including Monte Carlo uncertainty-aware fusion.
"""

from research.fusion.monte_carlo_fusion import run_monte_carlo_fusion, VERSION as MC_FUSION_VERSION

__all__ = ["run_monte_carlo_fusion", "MC_FUSION_VERSION"]
