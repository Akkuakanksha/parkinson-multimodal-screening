# H3 Methodology Audit & Redesign Report

**Version:** 1.0.0  
**Date:** August 28, 2026  

## Audit Finding & Problem Statement
Combining NewHandPD (static spatial) and PaHaW (dynamic temporal) into a single dataset matrix risks introducing missing-data artifacts that allow classifiers to distinguish the source dataset rather than Parkinson's pathology.

## Redesigned H3 Protocol
1. **H1:** PaHaW Dynamic Features ($x,y,t$).
2. **H2:** NewHandPD Spatial Features ($x,y$).
3. **H3:** PaHaW Spatial + Dynamic Features evaluated exclusively on PaHaW participants.
4. **External Validation:** PaHaW Spatial $\rightarrow$ NewHandPD Spatial (ROC-AUC = 0.615).

This redesign ensures zero dataset-source leakage while maintaining valid multi-feature research.
