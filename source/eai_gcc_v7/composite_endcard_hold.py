"""Two-pass, flicker-free version of comp_gcc.py.

Pass 1 (masks): per-frame foreground masks (see comp_gcc.fgmask) saved to a bit-packed memmap.
Pass 2 (render): each frame's mask is the temporal max over neighbouring frames (full weight
within +-6 frames, tapering to 0 at +-14), so boxes and text never flicker between solid and
network. Inside the mask the output is the untouched source pixel.
End-card hold: source frames after LAST are dropped and frame LAST is held until NTOTAL while the
network keeps moving; no fade to black.
Usage: comp3.py masks REF PLATE MASKFILE START N
       comp3.py render REF BG MASKFILE NTOTAL OUT AUDIO_SRC LAST
"""
import sys, subprocess, numpy as np, cv2
W, H, FPS = 1920, 1080, 30
FS = W * H * 3
PB = W // 8
HOLD, TAPER = 6, 14

def reader(path, f0, n, fmt='bgr24'):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{f0/FPS:.4f}', '-i', path, '-an', '-frames:v', str(n),
                             '-f', 'rawvideo', '-pix_fmt', fmt, '-'], stdout=subprocess.PIPE, bufsize=FS * 2)

def opacity(t):
    if t < 0.5: return 1.0
    if t < 2.5: return 1.0 - 0.8 * (t - 0.5) / 2.0
    return 0.2

if sys.argv[1] == 'masks':
    REF, PLATE, MF, F0, N = sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
    sys.argv = ['x', REF, '', PLATE, '0', '0', '']
    import comp_gcc as C
    mm = np.memmap(MF, np.uint8, 'r+')
    mm = mm.reshape(-1, H, PB)
    pr = reader(REF, F0, N)
    for i in range(N):
        a = pr.stdout.read(FS)
        if len(a) < FS: break
        ff = np.frombuffer(a, np.uint8).reshape(H, W, 3).astype(np.float32)
        m = C.fgmask(ff, (F0 + i) / FPS)
        mm[F0 + i] = np.packbits(m > 0.4, axis=1)
    mm.flush()
else:
    REF, BG, MF, NT, OUT, AUD, LAST = sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6], sys.argv[7], int(sys.argv[8])
    mm = np.memmap(MF, np.uint8, 'r').reshape(-1, H, PB)
    wts = {k: (1.0 if abs(k) <= HOLD else (TAPER - abs(k)) / (TAPER - HOLD)) for k in range(-TAPER + 1, TAPER)}
    K5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    pr, pb = reader(REF, 0, LAST + 1), reader(BG, 0, NT)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-i', AUD, '-map', '0:v', '-map', '1:a', '-af', 'apad', '-shortest', '-c:v', 'libx264',
                            '-preset', 'veryfast', '-qp', '0', '-pix_fmt', 'yuv420p',
                            '-c:a', 'flac', OUT], stdin=subprocess.PIPE)
    cache = {}
    def getm(j):
        if j not in cache:
            cache[j] = np.unpackbits(mm[j], axis=1)[:, :W]
        return cache[j]
    for i in range(NT):
        src = min(i, LAST)
        if i <= LAST:
            a = pr.stdout.read(FS)
            if len(a) < FS: break
        b = pb.stdout.read(FS)
        for j in list(cache):
            if j < src - TAPER: del cache[j]
        M = np.zeros((H, W), np.float32)
        for k, w in wts.items():
            j = src + k
            if 0 <= j <= LAST:
                np.maximum(M, getm(j) * np.float32(w), out=M)
        M = cv2.GaussianBlur(cv2.dilate(M, K5), (0, 0), 1.5)[..., None]
        ff = np.frombuffer(a, np.uint8).reshape(H, W, 3).astype(np.float32)
        bgf = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) if len(b) == FS else np.zeros_like(ff)
        scr = 255.0 - (255.0 - ff) * (255.0 - bgf * opacity(i / FPS)) / 255.0
        out = ff * M + scr * (1 - M)
        enc.stdin.write(np.clip(out + 0.5, 0, 255).astype(np.uint8).tobytes())
        if i % 300 == 0: print('frame', i, flush=True)
    enc.stdin.close(); enc.wait()
