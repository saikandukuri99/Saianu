"""GCC v7 end card: remove the BUILT FOR GCC chip and centre logo + ENTERPRISE AI + headline.

Input is the QR-free master (v6). From frame 2868 the whole top area (logo, ENTERPRISE AI,
headline, chip) is rebuilt as background (smooth fill + live network tiles taken from the empty
lower part of the same frames, as in remove_qr.py). Then the logo, ENTERPRISE AI and headline,
cut out with a tight matte, are pasted DY px lower so the group sits in the middle of the screen.
The chip is not pasted back, and the footer line is untouched.
Usage: centre_endcard.py IN.mkv OUT.mkv [test frames]
"""
import sys, numpy as np, cv2
import remove_qr as R

R.START = 2868
R.HX0, R.HX1, R.HY0, R.HY1 = 196, 1724, 40, 488
SRC_Y0 = 466                                  # source rows for network detail (empty lower area)
DY = 315
BOXES = [(626, 1272, 64, 212), (768, 1116, 224, 274), (229, 1669, 304, 386)]   # logo, ENTERPRISE AI, headline

H, W = R.H, R.W
hw, hh = R.HX1 - R.HX0, R.HY1 - R.HY0
hole = np.zeros((H, W), np.float32); hole[R.HY0:R.HY1, R.HX0:R.HX1] = 1
_d = cv2.distanceTransform((hole > 0).astype(np.uint8), cv2.DIST_L2, 5)
_u = np.clip(_d / R.FEATHER, 0, 1)
R.soft = (_u * _u * (3 - 2 * _u))[..., None]
R.hw, R.hh = hw, hh
R.NT = 4
R.tw = hw / R.NT
R.TW = R.tile_weights()
R.OFFS = [0, -97, -193, -61]
SRC_X = [(40, 480), (520, 960), (960, 1400), (1440, 1880)]
R.sw = 440

def src_details(fr):
    lp = cv2.GaussianBlur(fr, (0, 0), 40)
    d = (fr - lp)[SRC_Y0:SRC_Y0 + hh]
    return d

REF_LEVEL = None

def level(fr):
    return float(fr[500:880, 1400:1900].mean())

def fill_top(fr, dets, levels):
    P = R.coons(fr)
    D = np.zeros((hh, hw, 3), np.float32)
    for k in range(R.NT):
        x0s, x1s = SRC_X[k]
        d = dets[k][:, x0s:x1s]
        if k % 2: d = d[:, ::-1]
        need = int(np.ceil(R.tw + R.OV)) + 2
        x0 = max(0, int(k * R.tw - R.OV / 2)); x1 = min(hw, x0 + need)
        off = ((x1s - x0s) - (x1 - x0)) // 2
        piece = d[:, max(off, 0):max(off, 0) + (x1 - x0)]
        if piece.shape[1] < x1 - x0:
            piece = np.pad(piece, ((0, 0), (0, x1 - x0 - piece.shape[1]), (0, 0)), mode='reflect')
        D[:, x0:x1] += piece * R.TW[k][x0:x1, None] * min(1.0, level(fr) / max(levels[k], 1e-3))
    out = fr.copy()
    out[R.HY0:R.HY1, R.HX0:R.HX1] = P + D
    return fr * (1 - R.soft) + out * R.soft

ref = cv2.imread('f3246.png'); g = ref.astype(np.float32).mean(2)
loc = cv2.medianBlur(ref, 41).astype(np.float32).mean(2)
b_, g_, r_ = [ref[..., c].astype(np.int32) for c in range(3)]
t = ((g > 95) | ((r_ > 120) & (r_ > g_ + 50)) | ((b_ > 150) & (b_ > r_ + 40)) | ((g - loc) > 22)).astype(np.uint8)
box = np.zeros_like(t)
for x0, x1, y0, y1 in BOXES: box[y0:y1, x0:x1] = 1
m = cv2.morphologyEx(t * box, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
ff = m.copy() * 255; fm = np.zeros((H + 2, W + 2), np.uint8)
cv2.floodFill(ff, fm, (0, 0), 128)
m = np.maximum(m, (ff == 0).astype(np.uint8))       # fill enclosed holes
m = cv2.dilate(m, np.ones((7, 7), np.uint8)).astype(np.float32)
MATTE = cv2.GaussianBlur(m, (0, 0), 1.3)[..., None]
CORE = (t * box).astype(bool)
SETTLE = 2906
REF = ref.astype(np.float32)
KM = []                                              # per-element matte and core
for x0, x1, y0, y1 in BOXES:
    bm = np.zeros((H, W), np.float32); bm[y0:y1, x0:x1] = 1
    KM.append((MATTE[..., 0] * bm, CORE & (bm > 0), (x0, x1, y0, y1)))

def strength(img, core, bx):
    x0, x1, y0, y1 = bx
    bg = np.median(img[y0:y1, x0:x1].mean(2))
    return img[core].mean() - bg
REF_S = [strength(REF, c, b) for _, c, b in KM]

def edit(fr, dets, levels):
    base = fill_top(fr, dets, levels)
    out = base.copy()
    ys, ye = 60, 390
    if CUR_I >= SETTLE:
        src = fr[ys:ye]; a = MATTE[ys:ye]
        out[ys + DY:ye + DY] = out[ys + DY:ye + DY] * (1 - a) + src * a
        return out
    for (mk, core, bx), rs in zip(KM, REF_S):      # build-in: clean final elements, original timing
        al = float(np.clip(strength(fr, core, bx) / rs, 0, 1))
        a = (mk[ys:ye] * al)[..., None]
        out[ys + DY:ye + DY] = out[ys + DY:ye + DY] * (1 - a) + REF[ys:ye] * a
    return out

def run(inp, outp, test=None):
    import subprocess
    FS = R.FS
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', inp, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE, bufsize=FS * 2)
    enc = None if test else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
        '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'ffv1', '-pix_fmt', 'bgr0', outp], stdin=subprocess.PIPE)
    frames = {}; k = 0
    while True:
        a = dec.stdout.read(FS)
        if len(a) < FS: break
        if k >= R.START: frames[k] = a
        elif enc: enc.stdin.write(a)
        k += 1
    n = k
    cache = {}
    def det(j):
        if j < R.START: j = 2 * R.START - j
        j = min(j, n - 1)
        if j not in cache:
            f_ = np.frombuffer(frames[j], np.uint8).reshape(H, W, 3).astype(np.float32)
            cache[j] = (src_details(f_), level(f_))
        return cache[j]
    for i in (test or range(R.START, n)):
        global CUR_I; CUR_I = i
        fr = np.frombuffer(frames[i], np.uint8).reshape(H, W, 3).astype(np.float32)
        dl = [det(i + off) for off in R.OFFS]
        o = np.clip(edit(fr, [d for d, _ in dl], [l for _, l in dl]) + .5, 0, 255).astype(np.uint8)
        if test: cv2.imwrite(f'c{i}.png', o)
        else: enc.stdin.write(o.tobytes())
        for j in list(cache):
            if j < i - 400: del cache[j]
    if enc: enc.stdin.close(); enc.wait(); print('frames', n)

if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None)
