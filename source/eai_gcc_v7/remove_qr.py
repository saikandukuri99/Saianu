"""Remove the QR code and its three text lines from the GCC v7 end card (frames 2872-end).

Works on the delivered v5 picture. The hole is rebuilt as
  smooth background (normalised-convolution low-pass from around the hole)
  + live network detail copied from the empty right side of the frame, in three soft-blended
    tiles taken at different times so no pattern repeats side by side,
and blended into the untouched picture with a feathered edge. Everything else is unchanged.
Usage: remove_qr.py IN.mkv OUT.mkv [test frames,comma,separated]
"""
import sys, subprocess, numpy as np, cv2

W, H, FPS = 1920, 1080, 30
FS = W * H * 3
START = 2872
HX0, HX1, HY0, HY1 = 236, 1366, 468, 856          # hole (QR block + text lines, padded)
SX0, SX1 = 1384, 1904                              # empty source strip on the right
FEATHER = 36
SIG = 40.0

hole = np.zeros((H, W), np.float32); hole[HY0:HY1, HX0:HX1] = 1
outside = 1 - cv2.dilate(hole, np.ones((9, 9), np.uint8))
_d = cv2.distanceTransform((hole > 0).astype(np.uint8), cv2.DIST_L2, 5)
_u = np.clip(_d / FEATHER, 0, 1)
soft = (_u * _u * (3 - 2 * _u))[..., None]         # 0 at the hole edge, 1 from FEATHER px inside

def lowpass(fr, m):
    num = cv2.GaussianBlur(fr * m[..., None], (0, 0), SIG)
    den = cv2.GaussianBlur(m, (0, 0), SIG)[..., None]
    return num / np.maximum(den, 1e-4)

hw, hh = HX1 - HX0, HY1 - HY0
sw = SX1 - SX0
NT = 3
tw = hw / NT
OV = 70                                            # tile overlap for cross-fades

def tile_weights():
    xs = np.arange(hw, dtype=np.float32)
    ws = []
    for k in range(NT):
        c0, c1 = k * tw, (k + 1) * tw
        w = np.clip(np.minimum((xs - (c0 - OV / 2)) / OV + 0.5 if k else np.ones_like(xs) * 9,
                               ((c1 + OV / 2) - xs) / OV + 0.5 if k < NT - 1 else np.ones_like(xs) * 9), 0, 1)
        ws.append(w)
    s = np.sum(ws, 0)
    return [w / s for w in ws]
TW = tile_weights()

def src_detail(fr):
    lp = lowpass(fr, np.ones((H, W), np.float32) * outside)
    return (fr - lp)[HY0:HY1, SX0:SX1]

def coons(fr):
    """Smooth background inside the hole from its four edges (Coons patch of a blurred frame)."""
    k = 121
    T = cv2.blur(fr[HY0 - 7:HY0 - 1, HX0 - 8:HX1 + 8].mean(0)[None], (k, 1))[0][8:-8]
    B = cv2.blur(fr[HY1 + 1:HY1 + 7, HX0 - 8:HX1 + 8].mean(0)[None], (k, 1))[0][8:-8]
    L = cv2.blur(fr[HY0 - 8:HY1 + 8, HX0 - 7:HX0 - 1].mean(1)[:, None], (1, k))[:, 0][8:-8]
    R = cv2.blur(fr[HY0 - 8:HY1 + 8, HX1 + 1:HX1 + 7].mean(1)[:, None], (1, k))[:, 0][8:-8]
    c00, c01, c10, c11 = (T[0] + L[0]) / 2, (T[-1] + R[0]) / 2, (B[0] + L[-1]) / 2, (B[-1] + R[-1]) / 2
    u = np.linspace(0, 1, hw, dtype=np.float32)[None, :, None]
    v = np.linspace(0, 1, hh, dtype=np.float32)[:, None, None]
    P = (1 - v) * T[None] + v * B[None] + (1 - u) * L[:, None] + u * R[:, None]
    P -= (1 - u) * (1 - v) * c00 + u * (1 - v) * c01 + (1 - u) * v * c10 + u * v * c11
    return P

def fill(fr, details):
    """fr: current frame (float); details: list of NT source detail strips (hh x sw x 3)."""
    lp = coons(fr)
    D = np.zeros((hh, hw, 3), np.float32)
    for k in range(NT):
        d = details[k]
        if k == 1: d = d[:, ::-1]                  # mirror the middle tile
        need = int(np.ceil(tw + OV)) + 2
        x0 = max(0, int(k * tw - OV / 2))
        x1 = min(hw, x0 + need)
        piece = d[:, (sw - (x1 - x0)) // 2:(sw - (x1 - x0)) // 2 + (x1 - x0)]
        D[:, x0:x1] += piece * TW[k][x0:x1, None]
    filled = fr.copy()
    filled[HY0:HY1, HX0:HX1] = lp + D
    return fr * (1 - soft) + filled * soft

OFFS = [0, -97, -193]                              # time offsets of the tiles' source frames

def run(inp, out, test=None):
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', inp, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE, bufsize=FS * 2)
    enc = None
    if not test:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                                '-r', str(FPS), '-i', '-', '-c:v', 'ffv1', '-pix_fmt', 'bgr0', out], stdin=subprocess.PIPE)
    frames = {}
    k = 0
    while True:
        a = dec.stdout.read(FS)
        if len(a) < FS: break
        if k >= START: frames[k] = a
        elif enc: enc.stdin.write(a)
        k += 1
    n = k
    cache = {}
    def det(j):
        j = min(max(j, START), n - 1)
        if j not in cache:
            cache[j] = src_detail(np.frombuffer(frames[j], np.uint8).reshape(H, W, 3).astype(np.float32))
        return cache[j]
    def src_index(i, off):
        j = i + off
        if j < START: j = 2 * START - j       # bounce back in time: no jump in the motion
        return min(j, n - 1)
    if test:
        for i in test:
            fr = np.frombuffer(frames[i], np.uint8).reshape(H, W, 3).astype(np.float32)
            o = fill(fr, [det(src_index(i, o_)) for o_ in OFFS])
            cv2.imwrite(f't{i}.png', np.clip(o + .5, 0, 255).astype(np.uint8))
        return
    for i in range(START, n):
        fr = np.frombuffer(frames[i], np.uint8).reshape(H, W, 3).astype(np.float32)
        o = fill(fr, [det(src_index(i, o_)) for o_ in OFFS])
        enc.stdin.write(np.clip(o + .5, 0, 255).astype(np.uint8).tobytes())
        for j in list(cache):
            if j < i - 400: del cache[j]
    enc.stdin.close(); enc.wait()
    print('frames', n)

if __name__ == '__main__':
    t = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    run(sys.argv[1], sys.argv[2], t)
