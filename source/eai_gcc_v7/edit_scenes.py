"""Picture edits requested in review (GCC v7, Steve's notes).

1) ~1:05  "Enterprise AI" was tiny. Frames 1900-1967 become a solo banner: INTRODUCING + Solix
   lockup move to the centre and a large "ENTERPRISE AI" reveals on the spoken word (frame 1934).
   Frame 1968 cuts back to the original details (headline + four product cards).
2) ~1:20  "Built once" scene was too text dense. Frames 2344-2612: description lines are removed
   from every block and the block titles are re-centred. The scene has a slow camera push-in,
   modelled as a zoom about a fixed point (fit from ECC tracking); edits are done in the
   reference frame's coordinates (frame 2600) and mapped back to each frame.

Usage: edit_scenes.py IN.mkv OUT.mkv
"""
import sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
FS = W * H * 3
IN, OUT = sys.argv[1], sys.argv[2]

# ---------------------------------------------------------------- scene 12 (dense blocks)
S12 = (2344, 2612)
ZP = np.load('zoomfit.npy'); PS, CX, CY = ZP[:3], ZP[3], ZP[4]

def G_of(f):
    s = np.polyval(PS, f)
    return np.array([[s, 0, CX * (1 - s)], [0, s, CY * (1 - s)]], np.float64)

def hsmooth(row, k=41):
    return cv2.blur(row[None].astype(np.float32), (k, 1), borderType=cv2.BORDER_REPLICATE)[0]

def bg_fill(E, x0, x1, y0, y1, pad=4):
    top = np.median(E[y0 - pad:y0, x0:x1], axis=0)
    bot = np.median(E[y1:y1 + pad, x0:x1], axis=0)
    top, bot = hsmooth(top), hsmooth(bot)
    a = ((np.arange(y1 - y0) + 0.5) / (y1 - y0))[:, None, None]
    return top[None] * (1 - a) + bot[None] * a

def fill(E, x0, x1, y0, y1):
    E[y0:y1, x0:x1] = bg_fill(E, x0, x1, y0, y1)

def move(E, x0, x1, y0, y1, d):
    """Move the text of a strip down by d px, keeping the destination's own background."""
    old_bg = bg_fill(E, x0, x1, y0, y1)
    delta = E[y0:y1, x0:x1] - old_bg
    E[y0:y1, x0:x1] = old_bg
    E[y0 + d:y1 + d, x0:x1] += delta

TOP = [(97, 648), (669, 1220), (1241, 1792)]
SUB = [(123, 656), (678, 1211), (1233, 1766)]
TILE = [(123, 435), (456, 768), (789, 1100), (1121, 1433), (1454, 1765)]

def edit_ref(E):
    for x0, x1 in TOP:                      # Data Ask / AI Warehouse / AI Agent Studio
        fill(E, x0 + 10, x1 - 10, 320, 394)
        move(E, x0 + 10, x1 - 10, 272, 319, 48)
    fill(E, 466, 1046, 472, 512)            # Data Sense one-line sentence
    for x0, x1 in SUB:                      # Data Sense sub-blocks
        fill(E, x0 + 10, x1 - 10, 577, 650)
        move(E, x0 + 10, x1 - 10, 530, 577, 42)
    for x0, x1 in TILE:                     # "your data" tiles
        fill(E, x0 + 50, x1 - 8, 815, 845)
        move(E, x0 + 50, x1 - 8, 788, 815, 10)

def scene12(fr, f):
    G = G_of(f)
    Fr = cv2.warpAffine(fr, G, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                        borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    E = Fr.copy()
    edit_ref(E)
    D = (np.abs(E - Fr).max(2) > 1.0).astype(np.float32)
    D = cv2.GaussianBlur(cv2.dilate(D, np.ones((5, 5), np.uint8)), (0, 0), 1.2)
    Ef = cv2.warpAffine(E, G, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    Mf = cv2.warpAffine(D, G, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    return fr * (1 - Mf) + Ef * Mf

# ---------------------------------------------------------------- scene 10 (banner)
B0, B1, WORD = 1900, 1967, 1934
DY = 287                                     # group moves from top to vertical centre
plate = None
txt_layer = None

def build_plate(fr):
    g = fr.astype(np.float32).mean(2)
    loc = cv2.medianBlur(fr, 41).astype(np.float32).mean(2)
    P = fr.astype(np.float32).copy()
    P[84:326, 600:1310] = bg_fill(P, 600, 1310, 84, 326, pad=6)   # INTRODUCING + lockup + ENTERPRISE AI
    return P

def build_text(size=90, tr=0.14, face='InterDisplay-ExtraBold.otf'):
    sc = 2
    font = ImageFont.truetype('/usr/share/fonts/opentype/inter/' + face, int(size * sc))
    track = int(tr * size * sc)
    parts = [('ENTERPRISE', (244, 246, 250)), (' ', None), ('AI', (135, 199, 252))]
    chars = []
    for word, col in parts:
        for ch in word:
            chars.append((ch, col))
    widths = [font.getlength(ch) for ch, _ in chars]
    total = int(sum(widths) + track * (len(chars) - 1))
    asc, desc = font.getmetrics()
    img = Image.new('RGBA', (total + 40 * sc, asc + desc + 20 * sc), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 20 * sc
    for (ch, col), w in zip(chars, widths):
        if col: d.text((x, 10 * sc), ch, font=font, fill=col + (255,))
        x += w + track
    img = img.resize((img.width // sc, img.height // sc), Image.LANCZOS)
    a = np.array(img).astype(np.float32)
    ys = np.where(a[..., 3].max(1) > 0)[0]; xs = np.where(a[..., 3].max(0) > 0)[0]
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]   # tight crop

def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3

def scene10(fr, f):
    global plate, txt_layer
    out = plate.copy()
    # elements of the original top group (INTRODUCING + lockup), moved down by DY
    L = np.clip(fr.astype(np.float32) - plate, 0, None)
    L[L.max(2) < 4] = 0
    grp = L[80:275, 420:1500]
    out[80 + DY:275 + DY, 420:1500] += grp
    # big ENTERPRISE AI reveal on the spoken word
    p = ease((f - WORD) / 13.0)
    if p > 0:
        t = txt_layer
        th, tw = t.shape[:2]
        x0 = (W - tw) // 2
        y0 = 258 + DY + 58 + int(round((1 - p) * 18))
        rgb, a = t[..., :3][..., ::-1], t[..., 3:] / 255.0
        edge = 160.0
        xs = np.arange(tw)[None, :, None]
        wipe = np.clip((p * (tw + edge) - xs) / edge, 0, 1)
        a = a * wipe * min(1.0, p * 1.6)
        reg = out[y0:y0 + th, x0:x0 + tw]
        out[y0:y0 + th, x0:x0 + tw] = reg * (1 - a) + rgb * a
    return out

# ---------------------------------------------------------------- scene 10 details (1:05.6-1:10.7)
# The small letter-spaced "ENTERPRISE AI" under the lockup is replaced by a bold version that spans
# the logo width (red circle to the X of SOLIX). Slow camera push tracked against frame 2000.
D0, D1 = 1968, 2129
_g = np.load('G10.npy')
FIT = [np.polyfit(_g[:, 0], _g[:, i], 1) for i in (2, 3, 4)]
LOGO_X0, LOGO_X1, ENT_TOP = 650, 1228, 281
small_txt = None

def fit_small():
    lo, hi = 30.0, 90.0
    for _ in range(18):
        mid = (lo + hi) / 2
        if build_text(mid, 0.34, 'InterDisplay-Bold.otf').shape[1] > LOGO_X1 - LOGO_X0: hi = mid
        else: lo = mid
    return build_text(lo, 0.34, 'InterDisplay-Bold.otf')

def scene10_details(fr, f):
    s, tx, ty = (np.polyval(p, f) for p in FIT)
    G = np.array([[s, 0, tx], [0, s, ty]])
    Fr = cv2.warpAffine(fr, G, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                        borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    E = Fr.copy()
    fill(E, 770, 1125, 283, 316)
    t = small_txt; th, tw = t.shape[:2]
    x0 = (LOGO_X0 + LOGO_X1 - tw) // 2
    top = (258 + 340 - th) // 2 + 1
    rgb, a = t[..., :3][..., ::-1], t[..., 3:] / 255.0
    E[top:top + th, x0:x0 + tw] = E[top:top + th, x0:x0 + tw] * (1 - a) + rgb * a
    D = (np.abs(E - Fr).max(2) > 1.0).astype(np.float32)
    D = cv2.GaussianBlur(cv2.dilate(D, np.ones((5, 5), np.uint8)), (0, 0), 1.2)
    Ef = cv2.warpAffine(E, G, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    Mf = cv2.warpAffine(D, G, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    return fr * (1 - Mf) + Ef * Mf

# ---------------------------------------------------------------- run
plate = build_plate(cv2.imread('rev/f1930.png'))
txt_layer = build_text()
small_txt = fit_small()
print('small text', small_txt.shape)
if IN == 'test':
    import glob
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'seg.mkv', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE, bufsize=FS * 2)
    want = [int(x) for x in OUT.split(',')]
    f = 1860
    while f <= max(want):
        a = dec.stdout.read(FS); fr = np.frombuffer(a, np.uint8).reshape(H, W, 3)
        if f in want:
            o = scene10(fr, f) if B0 <= f <= B1 else (scene10_details(fr.astype(np.float32), f) if D0 <= f <= D1 else scene12(fr.astype(np.float32), f))
            cv2.imwrite(f'rev/e{f}.png', np.clip(o + 0.5, 0, 255).astype(np.uint8))
            cv2.imwrite(f'rev/o{f}.png', fr)
        f += 1
    raise SystemExit
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       stdout=subprocess.PIPE, bufsize=FS * 2)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                        '-r', str(FPS), '-i', '-', '-c:v', 'ffv1', '-pix_fmt', 'bgr0', OUT], stdin=subprocess.PIPE)
f = 0
while True:
    a = dec.stdout.read(FS)
    if len(a) < FS: break
    fr = np.frombuffer(a, np.uint8).reshape(H, W, 3)
    if B0 <= f <= B1:
        if plate is None:
            raise SystemExit('plate missing')
        o = scene10(fr, f)
    elif D0 <= f <= D1:
        o = scene10_details(fr.astype(np.float32), f)
    elif S12[0] <= f <= S12[1]:
        o = scene12(fr.astype(np.float32), f)
    else:
        o = None
    enc.stdin.write(fr.tobytes() if o is None else np.clip(o + 0.5, 0, 255).astype(np.uint8).tobytes())
    f += 1
    if f % 300 == 0: print('frame', f, flush=True)
enc.stdin.close(); enc.wait()
print('frames', f)
