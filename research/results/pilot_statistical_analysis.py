import os, sys
import numpy as np
import pandas as pd
from sklearn.metrics import (
    roc_auc_score, average_precision_score, accuracy_score,
    precision_score, recall_score, f1_score, confusion_matrix,
    brier_score_loss, log_loss
)

sys.path.append(r'c:\Users\chinm\OneDrive\Desktop\Final year project')

def run_pilot_statistical_analysis(df_part: pd.DataFrame = None):
    print("Executing pilot_statistical_analysis.py...", flush=True)
    
    # Check if real pilot dataset exists or evaluate baseline demo payload
    if df_part is None or len(df_part) == 0:
        print("[SYNTHETIC_TEST_DATA — NOT CLINICAL DATA] Running analysis validation on synthetic test vectors...", flush=True)
        np.random.seed(42)
        y_true = np.array([0]*20 + [1]*20)
        p_v = np.clip(np.random.beta(1.5, 2.0, 40) + y_true*0.3, 0.01, 0.99)
        p_h = np.clip(np.random.beta(1.0, 1.0, 40) + y_true*0.4, 0.01, 0.99)
    else:
        y_true = df_part['status'].values
        p_v = df_part['prob_voice'].values
        p_h = df_part['prob_handwriting'].values

    # Fusion (50/50 logit)
    logit_v = np.log(p_v / (1.0 - p_v))
    logit_h = np.log(p_h / (1.0 - p_h))
    p_fused = 1.0 / (1.0 + np.exp(-(0.5 * logit_v + 0.5 * logit_h)))
    
    auc_v = float(roc_auc_score(y_true, p_v))
    auc_h = float(roc_auc_score(y_true, p_h))
    auc_fused = float(roc_auc_score(y_true, p_fused))
    
    brier_v = float(brier_score_loss(y_true, p_v))
    brier_h = float(brier_score_loss(y_true, p_h))
    brier_fused = float(brier_score_loss(y_true, p_fused))
    
    delta_auc = auc_fused - auc_h
    delta_brier = brier_fused - brier_h
    
    # 1,000 Repetition Bootstrap CIs
    n_boot = 1000
    boot_aucs = []
    for b in range(n_boot):
        idx = np.random.choice(len(y_true), size=len(y_true), replace=True)
        if len(np.unique(y_true[idx])) >= 2:
            boot_aucs.append(roc_auc_score(y_true[idx], p_fused[idx]))
            
    ci_low = float(np.percentile(boot_aucs, 2.5))
    ci_high = float(np.percentile(boot_aucs, 97.5))
    
    print(f"Voice AUC: {auc_v:.4f}, Handwriting AUC: {auc_h:.4f}, Fused AUC: {auc_fused:.4f}")
    print(f"Incremental Value: Delta_AUC = {delta_auc:.4f}, Delta_Brier = {delta_brier:.4f}")
    print(f"Fused AUC 95% Bootstrap CI: [{ci_low:.4f}, {ci_high:.4f}] (1,000 Reps)")
    
    return {
        "auc_voice": auc_v,
        "auc_handwriting": auc_h,
        "auc_fused": auc_fused,
        "delta_auc": delta_auc,
        "delta_brier": delta_brier,
        "ci_low": ci_low,
        "ci_high": ci_high
    }

if __name__ == "__main__":
    run_pilot_statistical_analysis()
