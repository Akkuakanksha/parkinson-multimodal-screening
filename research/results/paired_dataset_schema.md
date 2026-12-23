# Paired Dataset & CSV Export Schema

**Date:** August 28, 2026  
**Protocol Phase:** Canonical Database & Export File Specification  
**Objective:** Define normalized database tables and export formats for research analysis.

---

## 1. Export CSV Files

When executing `export_paired_datasets()`, the research data engine generates 5 standardized CSV exports:

1. **`paired_dataset.csv`**: Flat master table containing participant IDs, session IDs, clinical ground truth labels, modality probabilities, fused probability, and QC statuses.
2. **`clinical_labels.csv`**: Independent clinical assessments, UPDRS scores, Hoehn & Yahr staging, and medication states.
3. **`model_predictions.csv`**: Uncalibrated raw probabilities, Platt-calibrated probabilities, and fusion outputs across model versions.
4. **`quality_metrics.csv`**: Voice RMS energy, audio clipping ratio, touch point counts, and timestamp monotonicity flags.
5. **`device_metadata.csv`**: Device model, Android version, screen DPI density, and audio sample rate metadata.

---

## 2. Canonical Column Specification (`paired_dataset.csv`)

| Column Name | Type | Description |
|---|---|---|
| `study_participant_id` | STRING | Pseudonymous ID (`STUDY-000001`) |
| `session_id` | STRING | Assessment session ID (`SESSION-0001`) |
| `clinical_label` | STRING | Independent Ground Truth (`PD` vs `CONTROL`) |
| `voice_valid` | BOOLEAN | Voice QC status (`TRUE` / `FALSE`) |
| `handwriting_valid` | BOOLEAN | Handwriting QC status (`TRUE` / `FALSE`) |
| `prob_voice_calibrated` | FLOAT | Platt-calibrated voice probability |
| `prob_handwriting_calibrated` | FLOAT | Platt-calibrated handwriting probability |
| `prob_fused_provisional` | FLOAT | Provisional 50/50 fused probability |
| `split_group` | STRING | Participant-level split (`TRAIN`, `VAL`, `LOCKED_TEST`) |
