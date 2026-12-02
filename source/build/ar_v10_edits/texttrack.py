import cv2, numpy as np, json
fr = np.load('tc/frames130.npy')
plate = np.load('plate_full.npy')
R = json.load(open('tc/rings.json'))
shape = R['shape']; cx, cy = shape[0], shape[1]
fs = np.array([int(f) for f in R['frames'] if 23 <= int(f) <= 113])
ks = np.array([R['frames'][str(f)][0] for f in fs])
a, b = np.polyfit(fs, ks, 1)
kf = lambda f: a * f + b
print('push-in k(f) = %.6f f + %.5f' % (a, b))
ref = fr[96].astype(np.float32)
G, Rr = ref[..., 1], ref[..., 0]
core = (G > 150) | (Rr > 140)
boxes = {'logo': (715, 225, 1200, 356), 'title': (40, 395, 1880, 600), 'tagline': (340, 600, 1580, 690)}
elems = {}
for n, (x0, y0, x1, y1) in boxes.items():
    cm = core if n != 'tagline' else ((G > 172) & (Rr > 100))
    m = np.zeros(core.shape, bool); m[y0:y1, x0:x1] = cm[y0:y1, x0:x1]
    ys, xs = np.nonzero(m)
    print(n, 'bbox', xs.min(), ys.min(), xs.max(), ys.max(), 'px', len(xs))
    elems[n] = m
np.save('tc/core96.npy', np.stack([elems[n] for n in boxes]))
def warp(img, s, dy=0.0):
    M = np.array([[s, 0, cx - s * cx], [0, s, cy - s * cy + dy]], np.float32)
    return cv2.warpAffine(img, M, (1920, 1080), flags=cv2.INTER_LINEAR)
gref = ref[..., 1] - plate[..., 1]
out = {}
for n, (x0, y0, x1, y1) in boxes.items():
    tm = (elems[n]).astype(np.float32)
    rows = {}
    for f in range(20, 124):
        s = kf(f) / kf(96)
        img = fr[f][..., 1].astype(np.float32) - plate[..., 1]
        best = None
        for dy in np.arange(-3, 61, 1.0):
            t = warp(gref * tm, s, dy)
            w = warp(tm, s, dy) > 0.5
            if w.sum() < 50: continue
            v1, v2 = t[w], img[w]
            if v2.std() < 1e-3: continue
            c = np.corrcoef(v1, v2)[0, 1]
            if best is None or c > best[0]:
                best = (c, dy, float(np.dot(v1, v2) / np.dot(v1, v1)))
        rows[f] = best
    out[n] = rows
    print(n, [(f, round(rows[f][1], 1), round(rows[f][0], 2), round(rows[f][2], 2)) for f in range(20, 124, 6) if rows[f]])
json.dump({'k': [a, b], 'center': [cx, cy], 'track': {n: {f: v for f, v in r.items()} for n, r in out.items()}}, open('tc/text.json', 'w'))
