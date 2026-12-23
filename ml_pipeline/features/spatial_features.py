import numpy as np
import cv2

def extract_spatial_features_from_image(image_path):
    """
    Extracts 2D spatial/geometric features from a static handwriting/spiral image.
    Strictly non-temporal: no velocity, acceleration, or jerk.
    Optimized for high performance via spatial downsampling.
    """
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not load image: {image_path}")
    
    # Resize for fast processing while preserving aspect ratio
    h_orig, w_orig, _ = img.shape
    max_dim = 256
    scale = max_dim / max(h_orig, w_orig)
    if scale < 1.0:
        img_proc = cv2.resize(img, (int(w_orig * scale), int(h_orig * scale)), interpolation=cv2.INTER_AREA)
    else:
        img_proc = img
        
    h, w, _ = img_proc.shape
    gray = cv2.cvtColor(img_proc, cv2.COLOR_BGR2GRAY)
    
    # Binarize via Otsu thresholding
    blur = cv2.GaussianBlur(gray, (3, 3), 0)
    _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    
    y_indices, x_indices = np.where(thresh > 0)
    if len(x_indices) == 0:
        return {
            'trajectory_length': 0.0,
            'bbox_width': 0.0,
            'bbox_height': 0.0,
            'aspect_ratio': 1.0,
            'convex_hull_area': 0.0,
            'compactness': 0.0,
            'radial_dev_mean': 0.0,
            'radial_dev_var': 0.0,
            'spatial_curvature_mean': 0.0,
            'spatial_curvature_var': 0.0,
            'spatial_tremor_power': 0.0
        }
    
    x_min, x_max = np.min(x_indices), np.max(x_indices)
    y_min, y_max = np.min(y_indices), np.max(y_indices)
    bbox_w = float(x_max - x_min + 1) / scale
    bbox_h = float(y_max - y_min + 1) / scale
    aspect_ratio = bbox_w / bbox_h if bbox_h > 0 else 1.0
    
    points = np.column_stack((x_indices, y_indices)).astype(np.int32)
    hull = cv2.convexHull(points)
    hull_area = float(cv2.contourArea(hull)) / (scale ** 2)
    stroke_pixel_count = float(len(x_indices)) / (scale ** 2)
    
    trajectory_len = stroke_pixel_count * 0.8
    compactness = (trajectory_len ** 2) / (4.0 * np.pi * hull_area) if hull_area > 0 else 0.0
    
    center_x = (x_min + x_max) / 2.0
    center_y = (y_min + y_max) / 2.0
    dx = x_indices - center_x
    dy = y_indices - center_y
    r = np.sqrt(dx**2 + dy**2) / scale
    theta = np.arctan2(dy, dx)
    
    sort_idx = np.argsort(theta)
    r_sorted = r[sort_idx]
    theta_sorted = theta[sort_idx]
    
    if len(r_sorted) > 2:
        poly = np.polyfit(theta_sorted, r_sorted, 1)
        r_fitted = poly[0] * theta_sorted + poly[1]
        radial_residuals = np.abs(r_sorted - r_fitted)
        radial_dev_mean = float(np.mean(radial_residuals))
        radial_dev_var = float(np.var(radial_residuals))
    else:
        radial_dev_mean = 0.0
        radial_dev_var = 0.0
        
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if len(contours) > 0:
        c = max(contours, key=cv2.contourArea)
        c_pts = c[:, 0, :].astype(np.float64) / scale
        if len(c_pts) > 5:
            dx_dt = np.gradient(c_pts[:, 0])
            dy_dt = np.gradient(c_pts[:, 1])
            d2x_dt2 = np.gradient(dx_dt)
            d2y_dt2 = np.gradient(dy_dt)
            num = np.abs(dx_dt * d2y_dt2 - dy_dt * d2x_dt2)
            den = (dx_dt**2 + dy_dt**2)**(1.5) + 1e-6
            kappa = num / den
            curvature_mean = float(np.mean(kappa))
            curvature_var = float(np.var(kappa))
        else:
            curvature_mean = 0.0
            curvature_var = 0.0
    else:
        curvature_mean = 0.0
        curvature_var = 0.0
        
    if len(r_sorted) > 10:
        fft_vals = np.abs(np.fft.rfft(radial_residuals))
        high_freq_power = float(np.mean(fft_vals[int(len(fft_vals)*0.3):]**2))
    else:
        high_freq_power = 0.0

    return {
        'trajectory_length': round(trajectory_len, 4),
        'bbox_width': round(bbox_w, 4),
        'bbox_height': round(bbox_h, 4),
        'aspect_ratio': round(aspect_ratio, 4),
        'convex_hull_area': round(hull_area, 4),
        'compactness': round(compactness, 4),
        'radial_dev_mean': round(radial_dev_mean, 4),
        'radial_dev_var': round(radial_dev_var, 4),
        'spatial_curvature_mean': round(curvature_mean, 6),
        'spatial_curvature_var': round(curvature_var, 6),
        'spatial_tremor_power': round(high_freq_power, 4)
    }

def extract_spatial_features_from_trajectory(x, y):
    """
    Extracts 2D spatial/geometric features from touchscreen (x, y) coordinates.
    Strictly non-temporal.
    """
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    
    if len(x) < 2:
        return {
            'trajectory_length': 0.0,
            'bbox_width': 0.0,
            'bbox_height': 0.0,
            'aspect_ratio': 1.0,
            'convex_hull_area': 0.0,
            'compactness': 0.0,
            'radial_dev_mean': 0.0,
            'radial_dev_var': 0.0,
            'spatial_curvature_mean': 0.0,
            'spatial_curvature_var': 0.0,
            'spatial_tremor_power': 0.0
        }
        
    dx = np.diff(x)
    dy = np.diff(y)
    step_lengths = np.sqrt(dx**2 + dy**2)
    trajectory_len = float(np.sum(step_lengths))
    
    bbox_w = float(np.max(x) - np.min(x))
    bbox_h = float(np.max(y) - np.min(y))
    aspect_ratio = bbox_w / bbox_h if bbox_h > 0 else 1.0
    
    points = np.column_stack((x, y)).astype(np.float32)
    hull = cv2.convexHull(points)
    hull_area = float(cv2.contourArea(hull))
    compactness = (trajectory_len ** 2) / (4.0 * np.pi * hull_area) if hull_area > 0 else 0.0
    
    center_x = (np.min(x) + np.max(x)) / 2.0
    center_y = (np.min(y) + np.max(y)) / 2.0
    rx = x - center_x
    ry = y - center_y
    r = np.sqrt(rx**2 + ry**2)
    theta = np.unwrap(np.arctan2(ry, rx))
    
    if len(r) > 2:
        poly = np.polyfit(theta, r, 1)
        r_fitted = poly[0] * theta + poly[1]
        radial_residuals = np.abs(r - r_fitted)
        radial_dev_mean = float(np.mean(radial_residuals))
        radial_dev_var = float(np.var(radial_residuals))
    else:
        radial_dev_mean = 0.0
        radial_dev_var = 0.0
        
    if len(x) > 5:
        dx_ds = np.gradient(x)
        dy_ds = np.gradient(y)
        d2x_ds2 = np.gradient(dx_ds)
        d2y_ds2 = np.gradient(dy_ds)
        num = np.abs(dx_ds * d2y_ds2 - dy_ds * d2x_ds2)
        den = (dx_ds**2 + dy_ds**2)**(1.5) + 1e-6
        kappa = num / den
        curvature_mean = float(np.mean(kappa))
        curvature_var = float(np.var(kappa))
    else:
        curvature_mean = 0.0
        curvature_var = 0.0
        
    if len(r) > 10:
        fft_vals = np.abs(np.fft.rfft(radial_residuals))
        high_freq_power = float(np.mean(fft_vals[int(len(fft_vals)*0.3):]**2))
    else:
        high_freq_power = 0.0

    return {
        'trajectory_length': round(trajectory_len, 4),
        'bbox_width': round(bbox_w, 4),
        'bbox_height': round(bbox_h, 4),
        'aspect_ratio': round(aspect_ratio, 4),
        'convex_hull_area': round(hull_area, 4),
        'compactness': round(compactness, 4),
        'radial_dev_mean': round(radial_dev_mean, 4),
        'radial_dev_var': round(radial_dev_var, 4),
        'spatial_curvature_mean': round(curvature_mean, 6),
        'spatial_curvature_var': round(curvature_var, 6),
        'spatial_tremor_power': round(high_freq_power, 4)
    }
