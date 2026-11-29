import json, subprocess, numpy as np, sys
F0, F1 = 2070, 2206
SLOPE, HR = -0.215, 0.654
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{F0/30:.6f}', '-i', sys.argv[1], '-frames:v', str(F1 - F0),
                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 1080, 1920, 3)[..., 2].astype(np.float32)
T = json.load(open('track.json'))
def smooth(a, k):
    p = k // 2; return np.convolve(np.pad(a, p, mode='edge'), np.ones(k) / k, mode='valid')
for n, rows in T['cards'].items():
    fs = sorted(rows, key=int)
    a = np.array([rows[f] for f in fs], float)
    w_s = smooth(a[:, 2], 9)
    newp = []
    for i, f in enumerate(fs):
        x, y, w, mv, e = a[i]
        img = fr[int(f) - F0]
        xr0 = x + w_s[i]
        ytop = y + SLOPE * w_s[i]
        r0, r1 = int(ytop + 0.15 * w_s[i]), int(ytop + 0.5 * w_s[i])
        c0, c1 = int(xr0 - 14), int(xr0 + 15)
        wr = None
        if mv > 0.6 and 0 <= r0 < r1 <= 1080 and 0 <= c0 < c1 <= 1920:
            prof = img[r0:r1, c0:c1]
            prof = (prof - np.median(prof, 1, keepdims=True)).clip(0).mean(0)
            j = int(np.argmax(prof))
            if prof[j] > 12 and 0 < j < len(prof) - 1:
                l, m, r = prof[j - 1:j + 2]
                d = 0.5 * (l - r) / (l - 2 * m + r) if (l - 2 * m + r) != 0 else 0
                wr = c0 + j + d - x
        newp.append(wr if wr is not None else np.nan)
    wn = np.array(newp)
    ok = ~np.isnan(wn)
    wn[~ok] = w_s[~ok]
    wn = smooth(wn, 3)
    for i, f in enumerate(fs):
        rows[f][2] = float(wn[i])
    print(n, 'edge found', ok.sum(), '/', len(fs), 'rest-frame w (2100-2110):', np.round(wn[30:41], 2))
json.dump(T, open('track.json', 'w'))
