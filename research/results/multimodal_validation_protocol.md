# Multimodal Validation Protocol

**Date:** August 28, 2026  
**Protocol Phase:** Unimodal vs. Multimodal Model Evaluation Protocol  
**Key Question:** Does co-registered multimodal sensor fusion provide statistically significant predictive improvement over either single modality on unseen participants?

---

## 1. Candidate Model Formulations

| Model Code | Model Description | Inputs / Formulation | Target Metric |
|---|---|---|---|
| **Model A** | Voice Only | 22 Acoustic Features $\to$ RF Model | Single Modality Baseline |
| **Model B** | Handwriting Only | 9 Dynamic Features $\to$ RF Model | Single Modality Baseline |
| **Model C** | Equal Weight Fusion | $0.5 \cdot \text{logit}(P_{\text{v}}) + 0.5 \cdot \text{logit}(P_{\text{hw}})$ | Provisional Research Rule |
| **Model D** | Prob-Space Grid Search | $w^* P_{\text{v}} + (1-w^*) P_{\text{hw}}$ | Grid-search on Dev Set |
| **Model E** | Log-Odds Grid Search | $w^* \text{logit}(P_{\text{v}}) + (1-w^*) \text{logit}(P_{\text{hw}})$ | Grid-search on Dev Set |
| **Model F** | Learned Stacking | Stacking Meta-Classifier | Trained on Dev Set |

---

## 2. Leakage Isolation Protocol

- Models D, E, and F learn parameters $w^*$ strictly on outer training participants (`TRAIN`).
- Final comparative metrics are evaluated once on the locked test set (`LOCKED_TEST`).
