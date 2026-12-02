"""Composite plexus background behind the Solix EAI v14 film.

- Foreground (anything that differs from the empty background plate) stays 100% opaque.
- Network video is screen-blended only into empty background, opacity 100% -> 20% (0.5 s to 2.5 s).
- 27.0-31.6 s: removes the moving amber tracer dots on the connector line.
- 55.9-62.7 s: moves the green highlight ring up 13 px / right 2 px so it frames the Approve button.
Usage: comp.py REF BG PLATE START_FRAME NFRAMES OUT
"""
import sys, subprocess, numpy as np, cv2

REF, BG, PLATE, F0, N, OUT = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
W, H, FPS = 1920, 1080, 30
FS = W * H * 3

def reader(path, f0):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{f0/FPS:.4f}', '-i', path, '-frames:v', str(N),
                             '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=FS * 2)

plate = np.fromfile(PLATE, np.uint8).reshape(H, W, 3).astype(np.float32)
_q = cv2.imread(PLATE.replace('plate.raw', 'qr/new.png'), 0)
_ys, _xs = np.nonzero(_q < 128)
QRDARK = (_q[_ys.min():_ys.max() + 1, _xs.min():_xs.max() + 1] < 128).astype(np.float32)
CLEAN = np.fromfile(PLATE.replace('plate.raw', 'clean6330.raw'), np.uint8).reshape(H, W, 3)
pr, pb = reader(REF, F0), reader(BG, F0)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '16',
                        '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)

K3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
K5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
K9 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))

def opacity(t):
    if t < 0.5: return 1.0
    if t < 2.5: return 1.0 - 0.8 * (t - 0.5) / 2.0
    return 0.2

def remove_dots(f):
    y0, y1 = 530, 625
    band = f[y0:y1].astype(np.float32)
    R, G, B = band[..., 0], band[..., 1], band[..., 2]
    # connector line row: the row with the most red dashed-line / border pixels
    red = ((R > 90) & (G < 70) & (R - G > 50)).sum(1)
    ly = int(np.argmax(red))
    m = ((R > 130) & (G > 90) & (B < 110) & (R - B > 80)).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    pts = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if 12 <= a <= 700 and 4 <= h <= 26 and 4 <= w <= 48 and w >= h - 6 and a >= 0.45 * w * h \
                and abs(cen[i][1] - ly) <= 9:
            pts.append((cen[i][0], cen[i][1], w))
    if not pts:
        return f
    yy, xx = np.mgrid[0:y1 - y0, 0:W]
    alpha = np.zeros((y1 - y0, W), np.float32)
    for cx, cy, bw in pts:
        r = np.sqrt(((xx - cx) / max(20.0, bw / 2 + 13)) ** 2 + ((yy - cy) / 12.0) ** 2)
        alpha = np.maximum(alpha, np.clip((1.25 - r) / 0.35, 0, 1))
    rows = np.nonzero(alpha.max(1) > 0)[0]
    xs = np.arange(W)
    fill = band.copy()
    for r_ in rows:
        hole = alpha[r_] > 0
        ok = ~hole
        for ch in range(3):
            fill[r_, hole, ch] = np.interp(xs[hole], xs[ok], band[r_, ok, ch])
    out = band * (1 - alpha[..., None]) + fill * alpha[..., None]
    f[y0:y1] = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    return f

def fix_ripple(f):
    x0, y0, x1, y1 = 1330, 838, 1835, 972
    cur = f[y0:y1, x0:x1]; cl = CLEAN[y0:y1, x0:x1]
    g1 = cv2.cvtColor(cur, cv2.COLOR_RGB2GRAY).astype(np.float32)
    g2 = cv2.cvtColor(cl, cv2.COLOR_RGB2GRAY).astype(np.float32)
    (dx, dy), _ = cv2.phaseCorrelate(g2, g1)
    dx, dy = float(np.clip(dx, -4, 4)), float(np.clip(dy, -4, 4))
    big = cv2.warpAffine(CLEAN, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    rep = big[y0:y1, x0:x1].astype(np.float32)
    # keep the live button (crossfade purple -> green) untouched
    ci = cur.astype(int)
    btn = (((ci[..., 1] > ci[..., 0] + 60) & (ci[..., 1] > 120)) | ((ci[..., 2] > ci[..., 0] + 60) & (ci[..., 2] > 150))).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(btn)
    keep = np.zeros_like(btn)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if w > 150 and h > 30 and a > 0.5 * w * h:
            keep[y:y + h, x:x + w] = 1
    keep = cv2.GaussianBlur(cv2.dilate(keep, K3).astype(np.float32), (0, 0), 1.0)[..., None]
    edge = np.ones((y1 - y0, x1 - x0), np.float32); edge[:6] = 0; edge[-6:] = 0; edge[:, :6] = 0; edge[:, -6:] = 0
    edge = cv2.GaussianBlur(edge, (0, 0), 3)[..., None]
    a = edge * (1 - keep)
    f[y0:y1, x0:x1] = np.clip(cur * (1 - a) + rep * a + 0.5, 0, 255).astype(np.uint8)
    return f

def fix_qr(f):
    # replace the end-card QR modules with the new QR, matching the card's current brightness
    rx, ry = 440, 450
    reg = f[ry:800, rx:800]
    g = reg.min(2).astype(np.float32)
    L = np.percentile(g, 99.5)
    if L < 40: return f
    card = (g > 0.6 * L).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(card)
    if n < 2: return f
    i = 1 + np.argmax(st[1:, 4]); x, y, w, h, a = st[i]
    if w < 60 or h < 60 or abs(w - h) > 0.15 * w: return f
    # inside of the rounded card: convex hull of the card shape, eroded a little
    cnts, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hull = np.zeros_like(card)
    cv2.fillPoly(hull, [cv2.convexHull(max(cnts, key=cv2.contourArea))], 1)
    hull = cv2.erode(hull, K5)
    dk = (g < 0.45 * L) & (hull > 0)
    if dk.sum() < 50: return f
    yy, xx = np.nonzero(dk)
    x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1
    s_ = max(x1 - x0, y1 - y0); x1, y1 = x0 + s_, y0 + s_
    box = reg[y0:y1, x0:x1].astype(np.float32)
    bg = box.min(2)
    light = box[bg > 0.6 * L].reshape(-1, 3); dark = box[bg < 0.45 * L].reshape(-1, 3)
    lw = np.median(light, 0) if len(light) else np.array([L] * 3)
    dc = np.median(dark, 0) if len(dark) else np.array([0, 0, 0])
    d = cv2.resize(QRDARK, (s_, s_), interpolation=cv2.INTER_AREA)[..., None]
    reg[y0:y1, x0:x1] = np.clip(lw * (1 - d) + dc * d + 0.5, 0, 255).astype(np.uint8)
    return f

def fix_ring(f):
    ox, oy, cw, ch = 1320, 770, 560, 240
    c = f[oy:oy + ch, ox:ox + cw].copy()
    ci = c.astype(int)
    R, G, B = ci[..., 0], ci[..., 1], ci[..., 2]
    g = ((G > R + 40) & (G > B + 15) & (G > 90)).astype(np.uint8)
    g[:70] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(g)
    ring = np.zeros_like(g)
    dots = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        dot = w <= 16 and h <= 16 and a >= 0.4 * w * h
        solid = w > 100 and a > 0.25 * w * h
        if dot and a >= 6:
            dots.append((x + w / 2, y + h / 2))
        elif a >= 6 and not solid:
            ring[lab == i] = 1
    # how much of the purple Approve button is on screen (0 before 61.6 s)
    pres = ((B > R + 40) & (B > G + 40) & (B > 90))[70:135, 60:300].sum()
    pres2 = ((B > R + 15) & (B > G + 15) & (B > 45))[70:135, 60:300].sum()
    pvis = float(np.clip(max(pres / 10000.0, (pres2 - 300) / 6000.0), 0, 1))
    if not ring.any() and not dots:
        return f
    rd = cv2.dilate(ring, K5)
    dotm = np.zeros_like(g)
    for cx, cy in dots:   # target dot plus its grey circle (sits left-below of the dot)
        cv2.rectangle(dotm, (int(cx - 24), int(cy - 14)), (int(cx + 10), int(cy + 16)), 1, -1)
    hide = dotm if pvis < 1 else np.zeros_like(g)
    inp = cv2.inpaint(c, cv2.dilate(np.maximum(rd, hide), K3), 4, cv2.INPAINT_TELEA)
    if hide.any():
        # inside the dot box: original dot shows only as far as the button is on screen
        hm = cv2.GaussianBlur(hide.astype(np.float32), (0, 0), 1.5)[..., None] * pvis
        inp = np.clip(inp * (1 - hm) + c * hm, 0, 255).astype(np.uint8)
    src = ci.astype(np.float32); bgv = inp.astype(np.float32)
    gr_src = src[..., 1] - src[..., 0]; gr_bg = bgv[..., 1] - bgv[..., 0]
    a = np.clip((gr_src - gr_bg) / 70.0, 0, 1) * rd
    strong = a > 0.85
    col = np.median(src[strong], axis=0) if strong.sum() > 20 else np.array([140, 222, 160], np.float32)
    dx, dy = 2, -13
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    a2 = cv2.warpAffine(a, M, (cw, ch))[..., None] * pvis
    out = bgv * (1 - a2) + col[None, None, :] * a2
    f[oy:oy + ch, ox:ox + cw] = np.clip(out, 0, 255).astype(np.uint8)
    return f

for k in range(N):
    fb = pr.stdout.read(FS); bb = pb.stdout.read(FS)
    if len(fb) < FS: break
    fi = F0 + k; t = fi / FPS
    f = np.frombuffer(fb, np.uint8).reshape(H, W, 3).copy()
    bgf = np.frombuffer(bb, np.uint8).reshape(H, W, 3).astype(np.float32) if len(bb) == FS else np.zeros((H, W, 3), np.float32)
    if 27.0 <= t <= 31.6: f = remove_dots(f)
    if 55.9 <= t <= 62.62: f = fix_ring(f)
    if 62.62 < t < 63.3: f = fix_ripple(f)
    if t >= 95.9: f = fix_qr(f)
    ff = f.astype(np.float32)
    # foreground mask from difference to the empty background plate
    d = np.abs(ff - plate).sum(2)
    d = cv2.GaussianBlur(d, (0, 0), 1.5)
    m = np.clip((d - 7.0) / 11.0, 0, 1)
    hard = (m > 0.5).astype(np.uint8)
    hard = cv2.morphologyEx(hard, cv2.MORPH_OPEN, K3)
    hard = cv2.morphologyEx(hard, cv2.MORPH_CLOSE, K9)
    hard = cv2.dilate(hard, K5).astype(np.float32)
    m = np.maximum(m * (cv2.dilate(hard, K9) > 0), hard)
    m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]
    al = opacity(t)
    scr = 255.0 - (255.0 - ff) * (255.0 - bgf * al) / 255.0
    out = ff * m + scr * (1 - m)
    enc.stdin.write(np.clip(out + 0.5, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
