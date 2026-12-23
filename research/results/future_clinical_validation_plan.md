# Future Clinical Validation Plan

**Date:** August 28, 2026  
**Protocol Phase:** Prospective Clinical Validation & Data Collection Roadmap  
**Objective:** Transition from retrospective benchmark screening to prospective clinical validation

---

## 1. Co-Registered Multimodal Data Collection Protocol

To resolve the unpaired dataset gap present in public research benchmarks, future prospective validation will collect **co-registered voice and dynamic handwriting recordings from the same individual participants**:

```
Participant (P_i)
├── Clinical & Demographic Metadata
│   ├── Clinical Diagnosis: PD (1) vs. Healthy Control (0)
│   ├── Clinical Rating Scales: UPDRS-III Motor Score, Hoehn & Yahr Stage
│   └── Levodopa Medication State: ON-State vs. OFF-State
│
├── Task 1: Acoustic Voice Recording (Smartphone Microphone)
│   └── 3-Second Sustained Vowel /a/ WAV (22 Acoustic Features)
│
└── Task 2: Dynamic Touchscreen Handwriting (Smartphone Screen)
    └── Standardized Spiral Trajectory (9 Dynamic Kinematic Features)
```

---

## 2. Prospective Study Design & Statistical Milestones

1. **Cohort Sample Size**: Minimum 200 participants (100 confirmed PD, 100 age-matched controls).
2. **Test-Retest Reliability**: Participants complete 2 screening sessions 7 days apart to evaluate Intra-class Correlation Coefficients (ICC > 0.85).
3. **Clinical Diagnostic Metrics**:
   - Sensitivity & Specificity with 95% Clopper-Pearson Confidence Intervals.
   - Positive Predictive Value (PPV) and Negative Predictive Value (NPV).
   - Receiver Operating Characteristic (ROC-AUC) curve comparison across ON/OFF medication states.
