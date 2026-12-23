# Monte Carlo Uncertainty Fusion Validation Plan

**Document Version:** 1.0.0  
**Target Module:** `research/fusion/monte_carlo_fusion.py`  
**Date:** August 28, 2026  

---

## 1. Objectives

1. Validate the Monte Carlo uncertainty-aware probability fusion algorithm (`mc_fusion_v1.0`).
2. Verify random seed reproducibility ($seed=42$) across operating systems and execution environments.
3. Validate output probability distribution statistics (`mean`, `median`, `std`, `percentile_2_5`, `percentile_97_5`).
4. Ensure strict isolation: Monte Carlo fusion development and validation MUST NEVER access locked-test set ground truth labels.

---

## 2. Validation Test Cases & Protocol

### Test Case MC-01: Deterministic Reproducibility
- **Condition:** Execute `run_monte_carlo_fusion(0.60, 0.70, seed=42)` twice in separate processes.
- **Expected Outcome:** `mean`, `median`, `std`, `percentile_2_5`, and `percentile_97_5` MUST match to within $10^{-6}$ numerical tolerance across both executions.

### Test Case MC-02: Extreme Probability Bound Behavior
- **Condition:** Execute fusion with near-boundary inputs (e.g. $p_v = 0.01, p_h = 0.99$).
- **Expected Outcome:** Logit transformation clipping ($\epsilon = 10^{-6}$) prevents numerical overflows or NaN values; generated probabilities remain strictly within $(0.0, 1.0)$.

### Test Case MC-03: Uncertainty Dispersion Sensitivity
- **Condition:** Increase logit uncertainty parameters from $\sigma = 0.08$ to $\sigma = 0.25$.
- **Expected Outcome:** The standard deviation (`std`) of the fused distribution increases proportionally, and the 95% interval (`percentile_97_5` minus `percentile_2_5`) widens demonstrably.

### Test Case MC-04: Ground-Truth Blindness Verification
- **Condition:** Audit `monte_carlo_fusion.py` for any database reads or label references.
- **Expected Outcome:** Zero imports of clinical assessment tables or test-set labels. Input inputs are strictly limited to floating-point calibrated probabilities.

---

## 3. Integration with Pilot Analysis

When real pilot data collection completes, Monte Carlo fused predictions will be evaluated alongside the other 4 fusion methods using participant-level cluster bootstrapping to determine empirical performance without unblinding locked-test ground truth.
