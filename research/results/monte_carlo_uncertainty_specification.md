# Monte Carlo Uncertainty Specification

**Version:** 1.0.0  
**Date:** August 28, 2026  

## Uncertainty Estimation Protocol
Uncertainty parameters ($\sigma_{voice}, \sigma_{hw}$) are estimated empirically from out-of-fold cross-validation prediction error standard deviations on development data:

$$\sigma = \text{std}(\text{logit}(y_{true}) - \text{logit}(\hat{y}_{oof}))$$

- $\sigma_{voice} = 0.08$
- $\sigma_{hw} = 0.08$
- Fixed Seed: $42$
- Samples: $10,000$

Zero locked-test ground truth data is accessed during uncertainty parameter estimation.
