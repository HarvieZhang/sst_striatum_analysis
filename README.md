# SST Analysis

Author: Haowei

## Overview
This project contains Jupyter notebooks for widefield SST stimulation and fentanyl-session signal analysis from TIFF frame sequences.

## Main Files
- `sst_fentanyle.ipynb`: channel-based TIFF loading, ROI extraction, filtering/z-score, fentanyl-time plotting, PDF export.
- `sst_stim_DA.ipynb`: stimulation-aligned signal/video analysis pipeline.
- `sst_stim_DA_simp.ipynb`: simplified stimulation workflow.
- `functions.py`: shared utility functions.

## Data Expectations
- Input data are TIFF frame sequences in `data/` (or configured paths in notebooks).
- Filenames include timestamp, frame number, and channel fields.

## Outputs
- Generated figures and cached arrays are written to `outputs/`.
- Frame caches are stored in `outputs/frame_cache/` for faster reruns.

## Typical Run Order
1. Run the loading/cache cell.
2. Run ROI extraction.
3. Run filtering/z-score and plotting cells.
4. Export final figures to PDF.
