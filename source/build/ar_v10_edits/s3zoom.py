import numpy as np, cv2, json
F0 = 798
fr = np.load('tc/s3gray.npy').astype(np.float32)
ref = fr[1200 - F0]
patches = {'header': (520, 90), 'panelL': (500, 550), 'tiles': (60, 120), 'tiles2': (60, 520), 'steps': (620, 380),
           'gpz': (1190, 560), 'slabR': (1600, 330), 'pills': (1240, 660)}
W, H = 256, 128
win = np.outer(np.hanning(H), np.hanning(W)).astype(np.float32)
res = {}
for f in range(F0, F0 + len(fr)):
    rows = []
    for n, (x0, y0) in patches.items():
        a = ref[y0:y0 + H, x0:x0 + W]; b = fr[f - F0][y0:y0 + H, x0:x0 + W]
        if b.std() < 3: continue
        (dx, dy), resp = cv2.phaseCorrelate(a * win, b * win)
        if resp > 0.25 and abs(dx) < 20 and abs(dy) < 20:
            rows.append((x0 + W / 2, y0 + H / 2, dx, dy))
    if len(rows) < 3:
        continue
    r = np.array(rows)
    for it in range(3):
        A = np.zeros((2 * len(r), 3)); bb = np.zeros(2 * len(r))
        A[0::2, 0] = r[:, 0]; A[0::2, 1] = 1; bb[0::2] = r[:, 2]
        A[1::2, 0] = r[:, 1]; A[1::2, 2] = 1; bb[1::2] = r[:, 3]
        sol, *_ = np.linalg.lstsq(A, bb, rcond=None)
        e = np.abs(A @ sol - bb).reshape(-1, 2).max(1)
        if e.max() < 1.0 or len(r) <= 3: break
        r = r[e < max(1.0, np.median(e) * 2.5)]
    res[f] = [float(v) for v in sol] + [len(r), float(e.max())]
fs = np.array(sorted(res)); M = np.array([res[f][:3] for f in fs])
# smooth
k = 9; p = k // 2
Ms = np.stack([np.convolve(np.pad(M[:, i], p, mode='edge'), np.ones(k) / k, mode='valid') for i in range(3)], 1)
json.dump({int(f): [float(v) for v in Ms[i]] for i, f in enumerate(fs)}, open('tc/s3zoom.json', 'w'))
for i in range(0, len(fs), 30):
    print(fs[i], np.round(M[i], 5), res[fs[i]][3:], np.round(Ms[i], 5))
