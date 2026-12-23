# Supervised Pilot Quality Control Report

**Date:** August 28, 2026  
**Protocol Phase:** Quality Control & Signal Validation Report  

---

## 1. Quality Control Gate Results

- **Voice Signal QA**: Rejects silent ($RMS < 0.01$) or clipped ($> 1\%$) audio with `INSUFFICIENT_DATA` / `LOW_INPUT_QUALITY`.
- **Handwriting QA**: Rejects trajectories $< 15$ points or non-monotonic timestamps.
- **Safety State**: Invalid inputs trigger `UNABLE_TO_ASSESS` state without generating false predictions.
