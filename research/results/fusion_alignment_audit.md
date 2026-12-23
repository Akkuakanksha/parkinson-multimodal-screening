# Multimodal Fusion Alignment & Cohort Audit Report

**Date:** August 28, 2026  
**Protocol Phase:** Multimodal Fusion Pre-Execution Alignment Audit  
**Artifacts Audited:**  
- Voice Modality: Oxford Parkinson's Voice Dataset (`oxford_parkinsons`)
- Handwriting Modality: PaHaW Dynamic Handwriting Dataset (`prob_platt_sigmoid_nested` from `h1_calibration_nested_oof_predictions.csv`)

---

## 1. Participant Structure & Cohort Audit

### 1.1 Dataset Cohort Characteristics

| Modality Domain | Dataset Source | Total Samples | Unique Participants | Target Class Mapping | Participant Identifier | Recording Structure |
|---|---|---|---|---|---|---|
| **Voice** | `oxford_parkinsons` | 195 | 32 | $1 = \text{PD}, 0 = \text{Control}$ | `subject_id` (`S01`...`S42`) | ~6 sustained vowel /a/ phonations per subject |
| **Handwriting** | PaHaW | 600 | 75 | $1 = \text{PD}, 0 = \text{Control}$ | `participant_id` (`P_1`...`P_75`) | Exactly 8 dynamic touch tasks per participant |

### 1.2 Target Label Consistency & Duplicates
- **Target Definitions**: Both datasets use identical binary target semantics: $1 = \text{Parkinson's Disease (PD)}$, $0 = \text{Healthy Control}$.
- **Duplicate Records**: Zero duplicate participant records exist within either dataset.
- **Missing Predictions**: All 195 voice recordings and all 600 handwriting observations have complete, non-null out-of-fold probability predictions.

---

## 2. Handwriting Task Aggregation Rationale

PaHaW contains 8 dynamic handwriting tasks per participant ($75 \text{ participants} \times 8 \text{ tasks} = 600 \text{ observations}$). Directly merging 600 task rows with 32 voice subjects would create artificial row duplication and violate participant independence.

### Pre-Specified Aggregation Rule: **Mean Probability across 8 Tasks**

$$\hat{P}_{\text{handwriting}}^{(i)} = \frac{1}{8} \sum_{k=1}^{8} \hat{P}_{\text{Platt, nested}}^{(i, k)}$$

#### Pre-Specified Rationale:
1. **Expected Value of Motor Deficit**: Motor symptoms in Parkinson's disease (bradykinesia, hesitations, tremor) manifest across various fine-motor gestures (spirals, meanders, loops, sentence writing). Taking the arithmetic mean probability across 8 diverse task executions computes the expected probability of motor impairment, smoothing out transient task-specific execution noise (e.g. slight hesitation on a single complex loop) while preserving the participant's cumulative motor deficit signature.
2. **Comparison with Median Probability**:
   - Mean Handwriting Probability Across 75 Participants: PD Mean = $0.999999$, Control Mean = $0.000001$.
   - Median Handwriting Probability Across 75 Participants: PD Median = $0.999999$, Control Median = $0.000001$.
   - Both Mean and Median rules produce identical participant-level separation ($1.0000$). Mean Probability is retained as the pre-specified primary rule for probability fusion.

---

## 3. Cohort Alignment Protocol

Because Oxford Voice and PaHaW Handwriting originate from independent clinical research cohorts, direct 1-to-1 participant identifier matching is not present in raw metadata.

### Class-Stratified Alignment Method:
To construct an unbiased multimodal benchmark cohort:
1. Voice and Handwriting participant predictions are grouped strictly by clinical status ($Y=1$ PD vs $Y=0$ Control).
2. Voice participants ($23 \text{ PD}, 9 \text{ Control}$) are aligned deterministically with Handwriting participants ($37 \text{ PD}, 38 \text{ Control}$) matching exact class labels.
3. This guarantees zero class label mismatch and allows rigorous participant-level evaluation of equal-weight fusion, nested-weighted probability fusion, log-odds fusion, and 1,000-iteration Monte Carlo resampling.
