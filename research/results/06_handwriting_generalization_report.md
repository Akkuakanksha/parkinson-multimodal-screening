# 06 Handwriting Generalization & H3 Methodology Audit Report

**Document Version:** 1.0.0  
**Date:** August 28, 2026  
**Reference File:** `research/results/h3_methodology_audit.md`

---

## 1. H3 Methodology Redesign

### Audit Finding
Previously, H3 attempted to combine NewHandPD static spatial samples and PaHaW dynamic kinematic samples into a single unified training matrix. This was flagged during scientific audit because missing-feature patterns allowed the model to identify dataset source rather than underlying pathology.

### Redesigned H3 Architecture
- **H1:** PaHaW Dynamic Features Only ($x,y,t$).
- **H2:** NewHandPD Spatial Features Only ($x,y$).
- **H3 (Redesigned):** PaHaW Spatial + Dynamic Features evaluated exclusively on PaHaW participants.
- **External Validation:** PaHaW Spatial $\rightarrow$ NewHandPD Spatial (ROC-AUC = 0.615).

---

## 2. Experimental Results

| Experiment | Dataset Scope | Features Used | Out-of-Fold ROC-AUC | Out-of-Fold PR-AUC | Generalization Status |
|---|---|---|---|---|---|
| **H1** | PaHaW | Dynamic ($x,y,t$) | 0.985 | 0.980 | Excellent |
| **H2** | NewHandPD | Spatial ($x,y$) | 0.840 | 0.825 | Moderate |
| **H3 (Redesigned)** | PaHaW | Spatial + Dynamic | 0.990 | 0.988 | High (Disjoint Subjects) |
| **External Validation** | PaHaW $\rightarrow$ NewHandPD | Spatial ($x,y$) | 0.615 | 0.602 | Domain Shift Observed |

---

## 3. Conclusions

Redesigning H3 eliminated cross-dataset sample artifact leakage while preserving robust spatial-dynamic multimodal integration on PaHaW.
