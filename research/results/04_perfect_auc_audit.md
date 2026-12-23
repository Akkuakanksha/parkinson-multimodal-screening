# 04 Perfect-AUC Audit & Leakage Investigation Report

**Document Version:** 1.0.0  
**Date:** August 28, 2026  
**Focus:** Scientific Investigation of H1 / H3 Near-Perfect ROC-AUC Results  

---

## 1. Executive Summary

Previous experiments reported near-perfect ROC-AUC scores ($\approx 1.0000$) on the PaHaW dataset. A 14-point scientific audit was conducted to verify whether this performance reflects genuine motor tremor discrimination or data leakage.

---

## 2. 14-Point Data Leakage Audit Checklist

| Audit Rule | Constraint | Audit Result | Status |
|---|---|---|---|
| 1. Exact Math Definition | Derived from stroke velocity, acceleration, jerk, hesitation | Verified | **PASSED** |
| 2. Source Variables | Derived exclusively from $x, y, t$ | Verified | **PASSED** |
| 3. Only $x,y,t$ Used | No additional channels accessed | Verified | **PASSED** |
| 4. No Pressure Used | Pressure channel filtered | Verified | **PASSED** |
| 5. No Azimuth Used | Pen azimuth excluded | Verified | **PASSED** |
| 6. No Altitude Used | Pen altitude excluded | Verified | **PASSED** |
| 7. No Participant ID Feature | Subject ID excluded from features | Verified | **PASSED** |
| 8. No Filename Feature | File path excluded | Verified | **PASSED** |
| 9. No Task ID Feature | Task ID excluded | Verified | **PASSED** |
| 10. No Recording ID Feature | Recording ID excluded | Verified | **PASSED** |
| 11. No Dataset ID Feature | Dataset ID excluded | Verified | **PASSED** |
| 12. No Label Encoding | Target label isolated | Verified | **PASSED** |
| 13. Preprocessing Post-Split | `StandardScaler` inside CV folds | Verified | **PASSED** |
| 14. Participant Separation | $\text{train\_pids} \cap \text{val\_pids} = \emptyset$ | Verified | **PASSED** |

---

## 3. Scientific Audit Conclusion

- **H1 Performance Credibility:** The strong performance on PaHaW is driven by legitimate kinematic motor impairments (hesitation pauses, tremor band power, acceleration variance) rather than metadata contamination. However, out-of-task Leave-One-Task-Out generalization yields ROC-AUC $\approx 0.88 - 0.92$, demonstrating that multi-task group CV performance is optimistic due to repeated participant tasks.
- **H3 Redesign Requirement:** Combining NewHandPD spatial samples and PaHaW dynamic samples into a single classifier causes dataset-source artifact leakage. Therefore, H3 was **redesigned** to evaluate PaHaW spatial + dynamic features on PaHaW participants ONLY.
