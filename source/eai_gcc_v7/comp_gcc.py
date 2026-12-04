"""Composite the plexus network background behind the Solix GCC film (Storyboard v4).

The film's own background is not static (warm and cool glows change per scene), so the
background is estimated per frame and the foreground is found from sharp differences to it:
- Foreground (text, cards, panels, icons, lines) stays 100% opaque. Card and panel interiors
  are filled, so no card is see-through.
- The network video is screen-blended only into empty background, opacity 100% -> 20%
  (ramp from 0.5 s to 2.5 s), fading out with the film's own fade to black at the end; the same treatment as the EAI Pune v14 network-background cut.
Usage: comp_gcc.py REF BG PLATE_PNG START_FRAME NFRAMES OUT
"""
import sys, subprocess, numpy as np, cv2

REF, BG, PLATE, F0, N, OUT = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
W, H, FPS = 1920, 1080, 30
FS = W * H * 3
PL = cv2.imread(PLATE).astype(np.float32)          # empty background at 0.0 s (BGR)
K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
K3, K5, K9, K15 = K(3), K(5), K(9), K(15)
THR = 30

def reader(path, f0):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{f0/FPS:.4f}', '-i', path, '-an', '-frames:v', str(N),
                             '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=FS * 2)

def opacity(t):
    if t < 0.5: return 1.0
    if t < 2.5: return 1.0 - 0.8 * (t - 0.5) / 2.0
    if t > 94.5: return 0.2 * max(0.0, 1.0 - (t - 94.5) / 0.6)   # follow the film's fade to black
    return 0.2

def bgest(ff, fg):
    s = cv2.resize(ff, (240, 135), interpolation=cv2.INTER_AREA)
    w = cv2.resize(1 - fg, (240, 135), interpolation=cv2.INTER_AREA)
    w = np.where(w > 0.95, w, 0)
    num = cv2.GaussianBlur(s * w[..., None], (0, 0), 6); den = cv2.GaussianBlur(w, (0, 0), 6)[..., None]
    b = np.where(den > 0.05, num / np.maximum(den, 1e-3), cv2.GaussianBlur(s, (0, 0), 6))
    return cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC)

def fgmask(ff, t):
    fg = np.zeros((H, W), np.float32)
    for _ in range(3):
        d = cv2.GaussianBlur(np.abs(ff - bgest(ff, fg)).sum(2), (0, 0), 1.5)
        hard = (d > THR).astype(np.uint8)
        hard = cv2.morphologyEx(hard, cv2.MORPH_OPEN, K3)
        hard = cv2.morphologyEx(hard, cv2.MORPH_CLOSE, K9)
        # drop faint blobs (glow) and tiny dots (constellation nodes)
        n, lab, st, _ = cv2.connectedComponentsWithStats(hard, 8)
        mx = np.zeros(n); np.maximum.at(mx, lab.ravel(), d.ravel())
        keep = (mx > 45) & ((st[:, 4] > 250) | (mx > 90)); keep[0] = False
        hard = keep[lab].astype(np.uint8)
        fg = cv2.dilate(hard, K15).astype(np.float32)
    if 36.6 <= t <= 49.1:
        # Data Ask window (scenes 7-8): its dark panel fills reach the frame edge, so mark them by colour
        Bc, Gc, Rc = ff[..., 0], ff[..., 1], ff[..., 2]
        g = cv2.blur(Gc, (5, 5)); sd = np.sqrt(np.maximum(cv2.blur(Gc * Gc, (5, 5)) - g * g, 0))
        pan = ((Gc >= 13) & (Gc <= 40) & (np.abs(Rc - Gc) <= 8) & (Bc - Gc >= 3) & (Bc - Gc <= 16) & (sd < 2.5)).astype(np.uint8)
        pan = cv2.morphologyEx(pan, cv2.MORPH_OPEN, K5)
        hard = np.maximum(hard, pan)
        hard = cv2.morphologyEx(hard, cv2.MORPH_CLOSE, K9)
    # fill card / panel interiors
    dp = cv2.GaussianBlur(np.abs(ff - PL).sum(2), (0, 0), 2)
    inv = (1 - hard).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, 4)
    near = np.bincount(lab.ravel(), (dp < 25).ravel(), n)
    edge = np.zeros(n, bool); edge[np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))] = True
    fill = ((near / np.maximum(st[:, 4], 1) < 0.03) | ~edge) & (st[:, 4] < 0.6 * W * H)
    hard = np.maximum(hard, fill[lab].astype(np.uint8) * inv)
    hard = cv2.dilate(hard, K5).astype(np.float32)
    m = np.clip((d - 7) / 11, 0, 1)
    m = np.maximum(m * (cv2.dilate(hard, K9) > 0), hard)
    return cv2.GaussianBlur(m, (0, 0), 1.5)

if __name__ == '__main__':
    pr, pb = reader(REF, F0), reader(BG, F0)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow',
                            '-crf', '16', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    for i in range(N):
        a = pr.stdout.read(FS); b = pb.stdout.read(FS)
        if len(a) < FS: break
        t = (F0 + i) / FPS
        ff = np.frombuffer(a, np.uint8).reshape(H, W, 3).astype(np.float32)
        bgf = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) if len(b) == FS else np.zeros_like(ff)
        m = fgmask(ff, t)[..., None]
        scr = 255.0 - (255.0 - ff) * (255.0 - bgf * opacity(t)) / 255.0
        out = ff * m + scr * (1 - m)
        enc.stdin.write(np.clip(out + 0.5, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
