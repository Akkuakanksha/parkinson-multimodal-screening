"""
Synthetic Handwriting Trajectory Generator for Demo & Simulation
==================================================================
Generates mathematically reproducible (seed=42) Archimedean spiral trajectories
consisting strictly of (x, y, t) dynamic coordinates for demo & presentation purposes.

Guarantees 0 database persistence and complete isolation from production pilot data.
"""

import numpy as np
from typing import List, Dict, Any

DEFAULT_SEED = 42

def generate_healthy_spiral(
    cx: float = 300.0,
    cy: float = 160.0,
    num_points: int = 150,
    total_time_ms: float = 4000.0,
    seed: int = DEFAULT_SEED
) -> List[Dict[str, float]]:
    """
    Generates a synthetic healthy Archimedean spiral trajectory.
    Characteristics:
    - Smooth continuous trajectory
    - Low velocity and acceleration variation
    - Low normalized jerk
    - Minimal hesitation pause ratio
    - Low tremor band power
    """
    rng = np.random.default_rng(seed)
    
    t_vals = np.linspace(0.0, total_time_ms, num_points)
    theta = np.linspace(0.2, 4.5 * np.pi, num_points)
    
    # Archimedean spiral parameters: r = a + b * theta
    a = 10.0
    b = 8.5
    r = a + b * theta
    
    # Ideal spatial coordinates
    x_ideal = cx + r * np.cos(theta)
    y_ideal = cy + r * np.sin(theta)
    
    # Add minimal natural micro-variation (sub-pixel noise)
    noise_x = rng.normal(0.0, 0.15, num_points)
    noise_y = rng.normal(0.0, 0.15, num_points)
    
    x = x_ideal + noise_x
    y = y_ideal + noise_y
    
    trajectory = []
    for i in range(num_points):
        trajectory.append({
            "x": round(float(x[i]), 3),
            "y": round(float(y[i]), 3),
            "t": round(float(t_vals[i]), 2)
        })
        
    return trajectory

def generate_pd_like_spiral(
    cx: float = 300.0,
    cy: float = 160.0,
    num_points: int = 150,
    total_time_ms: float = 4000.0,
    seed: int = DEFAULT_SEED
) -> List[Dict[str, float]]:
    """
    Generates a synthetic PD-like Archimedean spiral trajectory.
    Characteristics:
    - Position jitter and 5.2 Hz tremor-like oscillation
    - Micrographia velocity decay towards outer spiral turns
    - Occasional hesitation pauses (velocity drops)
    - Increased normalized jerk and tremor band power
    """
    rng = np.random.default_rng(seed)
    
    t_vals = np.linspace(0.0, total_time_ms, num_points)
    t_sec = t_vals / 1000.0
    
    theta = np.linspace(0.2, 4.5 * np.pi, num_points)
    
    # Archimedean spiral parameters with slight amplitude decay (micrographia)
    a = 10.0
    b = 8.5 * (1.0 - 0.12 * (theta / (4.5 * np.pi)))  # Slight spiral tightening
    r = a + b * theta
    
    x_ideal = cx + r * np.cos(theta)
    y_ideal = cy + r * np.sin(theta)
    
    # 5.2 Hz tremor-like harmonic oscillation
    tremor_freq = 5.2
    tremor_amp = 2.5
    tremor_x = tremor_amp * np.sin(2.0 * np.pi * tremor_freq * t_sec)
    tremor_y = tremor_amp * np.cos(2.0 * np.pi * tremor_freq * t_sec)
    
    # Controlled positional jitter
    jitter_x = rng.normal(0.0, 1.4, num_points)
    jitter_y = rng.normal(0.0, 1.4, num_points)
    
    # Hesitation pauses: stall movement during specific time windows
    pause_mask = (t_sec > 1.2) & (t_sec < 1.4) | (t_sec > 2.6) & (t_sec < 2.8)
    
    x = x_ideal + tremor_x + jitter_x
    y = y_ideal + tremor_y + jitter_y
    
    # Apply hesitation stalls (hold previous spatial position during pause)
    for i in range(1, num_points):
        if pause_mask[i]:
            x[i] = x[i-1] + rng.normal(0.0, 0.05)
            y[i] = y[i-1] + rng.normal(0.0, 0.05)
            
    trajectory = []
    for i in range(num_points):
        trajectory.append({
            "x": round(float(x[i]), 3),
            "y": round(float(y[i]), 3),
            "t": round(float(t_vals[i]), 2)
        })
        
    return trajectory
