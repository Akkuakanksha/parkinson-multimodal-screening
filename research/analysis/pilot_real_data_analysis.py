"""
Pilot Real Data Statistical Analysis Module
===========================================
Calculates statistical metrics for real pilot dataset evaluation:
- ROC-AUC
- PR-AUC
- Sensitivity
- Specificity
- Precision
- F1-Score
- Brier Score
- Expected Calibration Error (ECE) & Calibration Slope/Intercept
- 95% Participant-Level Cluster Bootstrapped Confidence Intervals

CRITICAL RULE:
Participant-level grouping MUST be maintained across all bootstrap resamples.
Repeated sessions from the same study_participant_id are sampled together as a unit
and are NEVER treated as independent participants.
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple
from sklearn.metrics import roc_auc_score, precision_recall_curve, auc, brier_score_loss, confusion_matrix, precision_score, recall_score, f1_score
from sklearn.calibration import calibration_curve

def calculate_calibration_metrics(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> Dict[str, float]:
    """Calculates Expected Calibration Error (ECE), Calibration Slope, and Intercept."""
    if len(y_true) == 0:
        return {"ece": 0.0, "slope": 1.0, "intercept": 0.0}

    prob_true, prob_pred = calibration_curve(y_true, y_prob, n_bins=n_bins, strategy='uniform')
    bin_counts, _ = np.histogram(y_prob, bins=n_bins, range=(0.0, 1.0))
    total_samples = len(y_prob)

    ece = 0.0
    for count, p_t, p_p in zip(bin_counts, prob_true, prob_pred):
        if count > 0:
            ece += (count / total_samples) * abs(p_t - p_p)

    # Calibration slope & intercept using logit linear regression
    eps = 1e-6
    y_prob_clip = np.clip(y_prob, eps, 1.0 - eps)
    logits = np.log(y_prob_clip / (1.0 - y_prob_clip))
    
    if len(np.unique(logits)) > 1:
        poly = np.polyfit(logits, y_true, 1)
        slope, intercept = float(poly[0]), float(poly[1])
    else:
        slope, intercept = 1.0, 0.0

    return {
        "ece": round(float(ece), 6),
        "slope": round(slope, 6),
        "intercept": round(intercept, 6)
    }

def calculate_single_evaluation_metrics(y_true: np.ndarray, y_prob: np.ndarray, threshold: float = 0.5) -> Dict[str, float]:
    """Calculates core evaluation metrics for a single prediction array."""
    if len(np.unique(y_true)) < 2:
        # Fallback for single-class bootstrap samples
        return {
            "roc_auc": 0.5, "pr_auc": 0.5, "sensitivity": 0.0, "specificity": 0.0,
            "precision": 0.0, "f1": 0.0, "brier_score": 0.25, "ece": 0.0
        }

    y_pred = (y_prob >= threshold).astype(int)

    # Confusion matrix elements
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    sensitivity = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    precision = precision_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)

    # Area metrics
    roc_auc = roc_auc_score(y_true, y_prob)
    prec_vals, rec_vals, _ = precision_recall_curve(y_true, y_prob)
    pr_auc = auc(rec_vals, prec_vals)

    # Calibration & Brier
    brier = brier_score_loss(y_true, y_prob)
    calib = calculate_calibration_metrics(y_true, y_prob)

    return {
        "roc_auc": float(roc_auc),
        "pr_auc": float(pr_auc),
        "sensitivity": float(sensitivity),
        "specificity": float(specificity),
        "precision": float(precision),
        "f1": float(f1),
        "brier_score": float(brier),
        "ece": calib["ece"],
        "calibration_slope": calib["slope"],
        "calibration_intercept": calib["intercept"]
    }

def evaluate_pilot_data_with_participant_grouping(
    df_pilot: pd.DataFrame,
    participant_col: str = "study_participant_id",
    target_col: str = "ground_truth_label",
    prob_col: str = "calibrated_probability",
    n_bootstraps: int = 1000,
    threshold: float = 0.5,
    seed: int = 42
) -> Dict[str, Any]:
    """
    Evaluates pilot data using participant-level cluster bootstrapping.

    Parameters:
    -----------
    df_pilot : DataFrame containing pilot predictions and participant IDs.
    participant_col : Column identifying participant grouping.
    target_col : Binary target label column (0 for Control, 1 for Case/PD).
    prob_col : Calibrated prediction probability column.
    n_bootstraps : Number of participant-level cluster bootstrap iterations (default 1000).
    threshold : Decision threshold for binary metrics (default 0.5).
    seed : Random seed for bootstrap reproducibility (default 42).

    Returns:
    --------
    Dict containing point estimates and 95% participant-grouped confidence intervals.
    """
    if df_pilot.empty or target_col not in df_pilot.columns or prob_col not in df_pilot.columns:
        return {
            "status": "NO_PILOT_DATA_AVAILABLE",
            "message": "No real pilot data collected yet.",
            "metrics": {}
        }

    y_true = df_pilot[target_col].to_numpy()
    y_prob = df_pilot[prob_col].to_numpy()

    # Calculate overall point estimates
    point_estimates = calculate_single_evaluation_metrics(y_true, y_prob, threshold=threshold)

    # Participant-level cluster bootstrapping
    unique_participants = df_pilot[participant_col].unique()
    n_participants = len(unique_participants)

    rng = np.random.default_rng(seed)
    bootstrap_metrics: Dict[str, List[float]] = {k: [] for k in point_estimates.keys()}

    for _ in range(n_bootstraps):
        # Sample participants with replacement
        sampled_pids = rng.choice(unique_participants, size=n_participants, replace=True)
        
        # Gather all session records belonging to sampled participants
        sample_dfs = [df_pilot[df_pilot[participant_col] == pid] for pid in sampled_pids]
        df_boot = pd.concat(sample_dfs, axis=0, ignore_index=True)

        y_boot_true = df_boot[target_col].to_numpy()
        y_boot_prob = df_boot[prob_col].to_numpy()

        boot_res = calculate_single_evaluation_metrics(y_boot_true, y_boot_prob, threshold=threshold)
        for k, v in boot_res.items():
            bootstrap_metrics[k].append(v)

    # Calculate 95% Confidence Intervals (2.5th and 97.5th percentiles)
    ci_results = {}
    for metric_name, point_val in point_estimates.items():
        vals = np.array(bootstrap_metrics[metric_name])
        ci_lower = float(np.percentile(vals, 2.5))
        ci_upper = float(np.percentile(vals, 97.5))
        ci_results[metric_name] = {
            "point_estimate": round(point_val, 6),
            "ci_95_lower": round(ci_lower, 6),
            "ci_95_upper": round(ci_upper, 6)
        }

    return {
        "status": "SUCCESS",
        "participant_count": n_participants,
        "session_count": len(df_pilot),
        "cluster_grouped_bootstrap": True,
        "n_bootstraps": n_bootstraps,
        "metrics": ci_results
    }
