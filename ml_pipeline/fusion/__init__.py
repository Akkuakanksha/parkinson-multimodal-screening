"""
Multimodal Fusion Architecture Package.
"""

from ml_pipeline.fusion.fusion_engine import MultimodalFusionEngine, FUSION_METHOD_VERSIONS
from research.fusion.monte_carlo_fusion import run_monte_carlo_fusion, VERSION as MC_FUSION_VERSION

__all__ = [
    "MultimodalFusionEngine",
    "FUSION_METHOD_VERSIONS",
    "run_monte_carlo_fusion",
    "MC_FUSION_VERSION"
]
