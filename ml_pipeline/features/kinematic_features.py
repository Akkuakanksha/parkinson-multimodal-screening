import numpy as np

def extract_kinematic_features(x, y, t_ms):
    """
    Extracts dynamic kinematic time-series features from (x, y, t) trajectories.
    Inputs:
        x, y: 1D array of spatial coordinates
        t_ms: 1D array of timestamps in milliseconds
    """
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t_ms, dtype=np.float64)
    
    if len(x) < 3 or (t[-1] - t[0]) <= 0:
        return {
            'mean_velocity': 0.0,
            'std_velocity': 0.0,
            'max_velocity': 0.0,
            'mean_acceleration': 0.0,
            'std_acceleration': 0.0,
            'normalized_jerk': 0.0,
            'hesitation_pause_ratio': 0.0,
            'peak_tremor_freq_hz': 0.0,
            'tremor_band_power': 0.0
        }
        
    dt = np.diff(t)
    dt[dt == 0] = 1.0  # avoid div by zero
    
    dx = np.diff(x)
    dy = np.diff(y)
    dist = np.sqrt(dx**2 + dy**2)
    
    # Velocity (px/ms)
    v = dist / dt
    mean_v = float(np.mean(v))
    std_v = float(np.std(v))
    max_v = float(np.max(v))
    
    # Acceleration (px/ms^2)
    dt_acc = dt[:-1]
    dv = np.diff(v)
    a = dv / dt_acc
    mean_a = float(np.mean(a))
    std_a = float(np.std(a))
    
    # Jerk (px/ms^3)
    dt_jerk = dt_acc[:-1]
    da = np.diff(a)
    jerk = da / dt_jerk
    
    # Normalized Jerk Index (dimensionless)
    total_time_ms = t[-1] - t[0]
    total_path_len = np.sum(dist)
    if total_path_len > 0 and total_time_ms > 0:
        jerk_sq_integral = 0.5 * np.sum(jerk**2 * dt_jerk)
        nj = np.sqrt(jerk_sq_integral * (total_time_ms**5) / (total_path_len**2 + 1e-6))
    else:
        nj = 0.0
        
    # Hesitation Pause Ratio (fraction of time v < 0.05 px/ms)
    pause_mask = v < 0.05
    pause_time = np.sum(dt[pause_mask])
    pause_ratio = float(pause_time / total_time_ms) if total_time_ms > 0 else 0.0
    
    # FFT Tremor Frequency & Band Power (3 - 10 Hz band)
    # Estimate sampling frequency
    avg_dt_sec = (total_time_ms / 1000.0) / (len(t) - 1)
    fs = 1.0 / avg_dt_sec if avg_dt_sec > 0 else 100.0
    
    fft_vals = np.abs(np.fft.rfft(v - mean_v))
    freqs = np.fft.rfftfreq(len(v), d=avg_dt_sec)
    
    tremor_mask = (freqs >= 3.0) & (freqs <= 10.0)
    if np.any(tremor_mask):
        peak_idx = np.argmax(fft_vals[tremor_mask])
        peak_freq = float(freqs[tremor_mask][peak_idx])
        tremor_power = float(np.sum(fft_vals[tremor_mask]**2) / (np.sum(fft_vals**2) + 1e-6))
    else:
        peak_freq = 0.0
        tremor_power = 0.0
        
    return {
        'mean_velocity': round(mean_v, 6),
        'std_velocity': round(std_v, 6),
        'max_velocity': round(max_v, 6),
        'mean_acceleration': round(mean_a, 6),
        'std_acceleration': round(std_a, 6),
        'normalized_jerk': round(float(nj), 6),
        'hesitation_pause_ratio': round(pause_ratio, 6),
        'peak_tremor_freq_hz': round(peak_freq, 4),
        'tremor_band_power': round(tremor_power, 6)
    }
