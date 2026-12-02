import cv2, numpy as np, json, subprocess, sys
from scipy.optimize import least_squares
src = sys.argv[1]
N = 130
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-frames:v', str(N), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 1080, 1920, 3).astype(np.float32)
np.save('tc/frames130.npy', fr.astype(np.uint8))
plate = np.load('plate_full.npy')
def ringpts(im, thr=18):
    d = im - plate
    m = (d.max(-1) > thr) & ((im[..., 2] - im[..., 0]) > 35) & (im[..., 1] < 150)
    m[600:680, 360:1560] = False      # tagline
    m[230:350, 820:1190] = False      # logo
    m[470:590, 50:1870] = False       # title
    ys, xs = np.nonzero(m)
    return np.c_[xs, ys].astype(np.float64)
def resid(p, pts, k=None):
    cx, cy, ang, ratio, r1, r2, r3 = p
    c, s = np.cos(ang), np.sin(ang)
    x, y = pts[:, 0] - cx, pts[:, 1] - cy
    u, v = c * x + s * y, (-s * x + c * y) / ratio
    r = np.hypot(u, v)
    dd = np.stack([r - r1, r - r2, r - r3])
    return np.min(np.abs(dd), 0)
pts = ringpts(fr[96])
p0 = [960, 510, np.radians(-18), 0.42, 330, 560, 790]
best = least_squares(resid, p0, args=(pts,), loss='soft_l1', f_scale=3)
p = best.x
print('ref fit', np.round(p, 4), 'median resid', np.median(resid(p, pts)))
# per-frame: fit scale + centre shift with shape fixed
geo = {}
for f in range(0, N):
    pts = ringpts(fr[f], 12)
    if len(pts) < 300:
        continue
    def rr(q):
        k, dx, dy = q
        pp = [p[0] + dx, p[1] + dy, p[2], p[3], p[4] * k, p[5] * k, p[6] * k]
        return resid(pp, pts)
    q = least_squares(rr, [1, 0, 0], loss='soft_l1', f_scale=2).x
    geo[f] = [float(v) for v in q] + [len(pts), float(np.median(rr(q)))]
json.dump({'shape': [float(v) for v in p], 'frames': geo}, open('tc/rings.json', 'w'))
for f in sorted(geo)[::6]:
    print(f, np.round(geo[f], 4))
