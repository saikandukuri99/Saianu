import subprocess, json, sys, numpy as np, cv2
src = sys.argv[1]
F0, F1 = 2070, 2206          # frame range analysed (69.0 s - 73.5 s)
REF = 2100                   # 70.0 s, reference frame
W, H = 1920, 1080
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{F0/30:.6f}', '-i', src, '-frames:v', str(F1 - F0),
                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
gray = fr[..., 2].astype(np.float32)   # blue channel carries the cyan line art
SLOPE, HR = -0.215, 0.654
cards = {'MRI': (718, 461.6, 391), 'XRAY': (876, 370.3, 352), 'CT': (1034, 274.7, 314), 'ECG': (1193, 180.5, 274)}

def tbox(x, y, w):  # label + top-left corner template box, axis aligned
    return int(round(x - 0.02 * w)), int(round(y - 0.06 * w)), int(round(x + 0.32 * w)), int(round(y + 0.14 * w))

ref = gray[REF - F0]
out = {}
for name, (x0, y0, w0) in cards.items():
    bx0, by0, bx1, by1 = tbox(x0, y0, w0)
    tpl = ref[by0:by1, bx0:bx1]
    offx, offy = x0 - bx0, y0 - by0
    tw, th = bx1 - bx0, by1 - by0
    res = {REF: (x0, y0, w0, 1.0)}
    for direction in (1, -1):
        x, y, w = x0, y0, w0
        f = REF + direction
        while F0 <= f < F1:
            img = gray[f - F0]
            best = None
            k0 = w / w0
            for k in np.arange(k0 - 0.06, k0 + 0.0601, 0.005):
                t = cv2.resize(tpl, (max(8, int(round(tw * k))), max(8, int(round(th * k)))), interpolation=cv2.INTER_AREA)
                cx, cy = x - offx * k, y - offy * k
                sx0, sy0 = int(max(0, cx - 40)), int(max(0, cy - 40))
                sx1, sy1 = int(min(W, cx + t.shape[1] + 40)), int(min(H, cy + t.shape[0] + 40))
                win = img[sy0:sy1, sx0:sx1]
                if win.shape[0] <= t.shape[0] or win.shape[1] <= t.shape[1]:
                    continue
                r = cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED)
                _, mv, _, ml = cv2.minMaxLoc(r)
                if best is None or mv > best[0]:
                    best = (mv, k, sx0 + ml[0] + offx * k, sy0 + ml[1] + offy * k)
            if best is None:
                break
            mv, k, nx, ny = best
            if mv > 0.45:
                x, y, w = nx, ny, w0 * k
            res[f] = (float(x), float(y), float(w), float(mv))
            f += direction
    out[name] = {int(k): v for k, v in sorted(res.items())}

# opacity: brightness of the card's top edge relative to the background beside it
def edge_strength(img, x, y, w):
    us = np.linspace(0.1, 0.9, 40)
    xs = (x + us * w).astype(int)
    ys = (y + SLOPE * us * w).astype(int)
    ok = (xs >= 0) & (xs < W) & (ys >= 3) & (ys < H - 9)
    if ok.sum() < 5:
        return 0.0
    xs, ys = xs[ok], ys[ok]
    on = np.max(np.stack([img[ys + d, xs] for d in (-1, 0, 1)]), 0)
    off = img[ys - 8 + 0, xs] * 0.5 + img[ys + 8, xs] * 0.5
    return float(np.median(on - off))

refs = {n: edge_strength(ref, *cards[n]) for n in cards}
front = refs['MRI']
for n in out:
    for f, (x, y, w, mv) in out[n].items():
        e = edge_strength(gray[f - F0], x, y, w)
        out[n][f] = (x, y, w, mv, e / front)
json.dump({'refs': refs, 'cards': out}, open('track.json', 'w'))
for n in out:
    print(n)
    for f in list(out[n])[::6]:
        print('  ', f, [round(v, 2) for v in out[n][f]])
