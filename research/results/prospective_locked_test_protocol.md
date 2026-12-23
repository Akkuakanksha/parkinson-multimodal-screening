# PROSPECTIVE LOCKED TEST-SET PROTOCOL

**Protocol Version:** `v2.0-frozen`  
**Test Set Partitioning:** Deterministic MD5 Hash Split (`seed=42`)  

---

## 1. Locked Test-Set Rules & Directives

1. **Zero Access During Collection:** Locked test-set ground truth is strictly quarantined from all analytical scripts, feature normalizers, calibration tools, and weight optimization algorithms during ongoing collection.
2. **Participant-Level Grouping:** All recordings for a given participant belong exclusively to `LOCKED_TEST`.
3. **Unblinding Condition:** Test-set labels will only be opened after prospective collection ($N=100$) reaches endpoint completion and the analysis plan permits unblinding.
