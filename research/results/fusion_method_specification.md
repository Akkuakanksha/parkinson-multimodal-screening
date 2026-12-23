# Multimodal Fusion Method Specification

**Version:** 1.0.0  
**Date:** August 28, 2026  
**Module Reference:** `ml_pipeline/fusion/fusion_engine.py` & `research/fusion/monte_carlo_fusion.py`

---

## 1. Overview

This document specifies the versioned research architecture for comparative multimodal fusion in the supervised Parkinson's disease screening system. The system strictly avoids treating provisional equal-weight logit fusion as a final research standard, providing a modular framework to evaluate 5 distinct fusion methodologies.

---

## 2. Comparative Fusion Methods & Specifications

### Method 1: Voice-Only Baseline (`VOICE_ONLY_V1`)
- **Input:** Calibrated probability $p_{voice} \in (0, 1)$ derived from Platt-scaled Random Forest output on Oxford 22 acoustic features.
- **Formula:**
  $$p_{fused} = p_{voice}$$
- **Use Case:** Single-modality baseline assessment when handwriting data is omitted or corrupted.

### Method 2: Handwriting-Only Baseline (`HANDWRITING_ONLY_V1`)
- **Input:** Calibrated probability $p_{hw} \in (0, 1)$ derived from Platt-scaled Random Forest output on dynamic kinematic features.
- **Formula:**
  $$p_{fused} = p_{hw}$$
- **Use Case:** Single-modality baseline assessment when voice audio is missing or acoustic QA fails.

### Method 3: Simple Probability Average (`SIMPLE_AVG_V1`)
- **Input:** Calibrated probabilities $p_{voice}, p_{hw}$.
- **Formula:**
  $$p_{fused} = \frac{p_{voice} + p_{hw}}{2}$$
- **Use Case:** Non-parametric unweighted probability combination assuming equal variance and noise characteristics.

### Method 4: Weighted Probability Fusion (`WEIGHTED_PROB_V1`)
- **Input:** Calibrated probabilities $p_{voice}, p_{hw}$ and non-negative weights $w_{voice}, w_{hw}$ (normalized to $w_v + w_h = 1.0$).
- **Formula:**
  $$p_{fused} = w_{voice} \cdot p_{voice} + w_{hw} \cdot p_{hw}$$
- **Use Case:** Parameterized linear fusion allowed to reflect differential modality reliability discovered during validation.

### Method 5: Monte Carlo Uncertainty-Aware Fusion (`mc_fusion_v1.0`)
- **Input:** Calibrated probabilities $p_{voice}, p_{hw}$, uncertainty standard deviations $\sigma_{voice}, \sigma_{hw}$, weights $w_v, w_h$, sample count $N=10,000$, random seed = $42$.
- **Algorithm:**
  1. Map input probabilities to logit space:
     $$z_v = \text{logit}(p_{voice}), \quad z_h = \text{logit}(p_{hw})$$
  2. Draw $N$ independent normal random samples for each modality:
     $$\tilde{z}_{v, i} \sim \mathcal{N}(z_v, \sigma_{voice}^2), \quad \tilde{z}_{h, i} \sim \mathcal{N}(z_h, \sigma_{hw}^2), \quad i=1, \dots, N$$
  3. Compute weighted logit combination for each sample $i$:
     $$\tilde{z}_{fused, i} = w_v \cdot \tilde{z}_{v, i} + w_h \cdot \tilde{z}_{h, i}$$
  4. Transform samples back to probability space via sigmoid:
     $$\tilde{p}_{fused, i} = \sigma(\tilde{z}_{fused, i}) = \frac{1}{1 + e^{-\tilde{z}_{fused, i}}}$$
  5. Compute empirical summary statistics across the sample distribution:
     - `mean` = $\frac{1}{N} \sum_{i=1}^N \tilde{p}_{fused, i}$
     - `median` = 50th percentile of $\tilde{p}_{fused}$
     - `std` = sample standard deviation
     - `percentile_2_5` = 2.5th percentile (lower 95% bound)
     - `percentile_97_5` = 97.5th percentile (upper 95% bound)

---

## 3. Versioning & Configuration Integrity

All fusion executions record their exact version tag (`VOICE_ONLY_V1`, `HANDWRITING_ONLY_V1`, `SIMPLE_AVG_V1`, `WEIGHTED_PROB_V1`, `mc_fusion_v1.0`) along with input probabilities and parameters in audit logs to ensure 100% scientific reproducibility.
