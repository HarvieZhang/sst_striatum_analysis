from scipy.signal import savgol_filter, butter, filtfilt
import imageio
import os
import numpy as np

def bandpass(x, fs, lo=0.05, hi=5.0, order=3):
    b, a = butter(order, [lo, hi], btype='band', fs=fs)
    return filtfilt(b, a, x, axis=0)

def save_trials_as_gifs(red_mx, output_folder="trial_gifs", fps=10, colormap=False):
    """
    Saves each trial in red_mx as a separate .gif file.
    
    Parameters:
    -----------
    red_mx : np.ndarray
        Shape (Trials, Time, Height, Width).
    output_folder : str
        Name of the folder to save files in.
    fps : int
        Frames per second for the playback speed.
    """
    
    # 1. Create the output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Created folder: {output_folder}")
    
    num_trials = red_mx.shape[0]
    
    print(f"Processing {num_trials} trials...")

    for i in range(num_trials):
        trial_data = red_mx[i] # Shape: (Time, Height, Width)
        
        # 2. Normalize data to 0-255 range for image display
        # We normalize strictly based on this trial's min/max to maximize contrast.
        # If you want to compare absolute intensity across trials, 
        # compute global_min and global_max outside this loop.
        v_min, v_max = trial_data.min(), trial_data.max()
        
        # Avoid division by zero if the image is flat
        if v_max - v_min == 0:
            trial_norm = np.zeros_like(trial_data, dtype=np.uint8)
        else:
            # Min-Max scaling
            trial_norm = (trial_data - v_min) / (v_max - v_min)
            # Scale to 0-255 and convert to uint8 (standard image format)
            trial_norm = (trial_norm * 255).astype(np.uint8)

        # 3. Save to GIF
        filename = os.path.join(output_folder, f"trial_{i:03d}.gif")
        
        # imageio.mimsave takes a list of frames or a 3D array (Time, H, W)
        imageio.mimsave(filename, trial_norm, fps=fps, loop=0)
        
    print(f"Done! {num_trials} GIFs saved to '{output_folder}/'")

def baseline_zscore(red_mx, elapsed, baseline_window=(-0.5, 0)):
    """
    Calculates Z-score based on pre-stimulation statistics only.
    
    Parameters:
    -----------
    red_mx : np.ndarray
        Shape (Trials, Time, Height, Width)
    elapsed : np.ndarray
        1D time array aligned to 0 (e.g., [-2, -1, 0, 1, 2])
    baseline_window : tuple
        (start_time, end_time) to define the baseline period.
        
    Returns:
    --------
    z_mx : np.ndarray
        Z-scored data relative to baseline.
    """
    
    # 1. Find indices corresponding to the baseline window
    base_idx = np.where((elapsed >= baseline_window[0]) & (elapsed < baseline_window[1]))[0]
    
    if len(base_idx) == 0:
        raise ValueError("No frames found in the specified baseline window.")

    # 2. Calculate Mean and Std ONLY on baseline frames
    # Slicing: [All Trials, Baseline_Frames, All H, All W]
    baseline_data = red_mx[:, base_idx, :, :]
    
    # keepdims=True ensures shapes remain (Trials, 1, H, W) for broadcasting
    mu = np.mean(baseline_data, axis=1, keepdims=True)
    sigma = np.std(baseline_data, axis=1, keepdims=True)
    
    # 3. Handle division by zero (e.g., dead pixels with 0 std)
    # Replace 0s in sigma with 1s (or NaNs) to avoid runtime warnings
    sigma[sigma == 0] = 1 
    
    # 4. Apply to the whole trace
    z_mx = (red_mx - mu) / sigma
    
    return z_mx