# Statistical Sample Size Planning & Power Analysis

**Date:** August 28, 2026  
**Protocol Phase:** Prospective Study Sample Size Justification  
**Objective:** Provide rigorous statistical justification for cohort sizing in prospective clinical validation.

---

## 1. Statistical Power & Precision Requirements

- **Significance Level ($\alpha$)**: $0.05$ (two-tailed $95\%$ confidence interval).
- **Statistical Power ($1-\beta$)**: $80\%$ power.
- **Target Sensitivity Margin of Error ($d$)**: $\pm 5.0\%$ ($0.05$).
- **Expected Sensitivity ($P$)**: $90.0\%$ ($0.90$).

---

## 2. Sample Size Calculation Formula

$$N_{\text{disease}} = \frac{Z_{1-\alpha/2}^2 \cdot P \cdot (1 - P)}{d^2} = \frac{1.96^2 \cdot 0.90 \cdot 0.10}{0.05^2} = \frac{3.8416 \cdot 0.09}{0.0025} = 138.3 \approx 139 \text{ PD Subjects}$$

Accounting for an anticipated $15\%$ data quality exclusion rate (QC failures or participant dropouts):
$$N_{\text{target_PD}} = \frac{139}{0.85} = 164 \text{ PD Participants}$$
$$N_{\text{target_Control}} = 164 \text{ Control Participants}$$
$$\mathbf{Total\ Target\ Cohort\ Size} = \mathbf{328\ Participants}$$
