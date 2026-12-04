"""Remove compression block-mosaic in the scene dissolves.
Only low-contrast areas (local luma range < ~24 levels over 15x15 px, so never text or borders) are
smoothed, and only on frames whose measured 8x8 blockiness is high; normal frames are untouched."""
import cv2, numpy as np
K15 = np.ones((15, 15), np.uint8)
def frame_weight(r):
    return float(np.clip((r - 1.22) / 0.15, 0, 1))
def demosaic(f, wt, sigma=8.0):
    if wt <= 0:
        return f, None
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    rng = (cv2.dilate(g, K15).astype(np.float32) - cv2.erode(g, K15).astype(np.float32))
    w = np.clip((30.0 - rng) / 12.0, 0, 1)
    w = cv2.GaussianBlur(w, (0, 0), 3) * wt
    ff = f.astype(np.float32)
    sm = cv2.GaussianBlur(ff, (0, 0), sigma)
    return np.clip(ff + (sm - ff) * w[..., None] + 0.5, 0, 255).astype(np.uint8), w
