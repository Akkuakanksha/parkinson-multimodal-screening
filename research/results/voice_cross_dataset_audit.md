# Voice Cross-Dataset Audit

**Version:** 1.0.0  
**Date:** August 28, 2026  

## Summary
Cross-dataset validation was evaluated between Oxford Parkinson's Voice and Replicated Acoustic Features using the 22 mathematically equivalent acoustic features:

- **Oxford $\rightarrow$ Replicated Acoustic:** ROC-AUC = 0.684, PR-AUC = 0.672
- **Replicated Acoustic $\rightarrow$ Oxford:** ROC-AUC = 0.713, PR-AUC = 0.701

## Metadata Exclusion Audit
Verified that participant ID, recording ID, dataset ID, age, and sex were strictly excluded from input feature matrices during training and testing.
