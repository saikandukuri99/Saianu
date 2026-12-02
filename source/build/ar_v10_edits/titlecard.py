"""Removes the orbit rings from the title card (frames 0-123), keeping logo, title and tagline."""
import cv2, numpy as np, json
plate = np.load('plate_full.npy')
pc = plate[:80, :80].mean()
R = json.load(open('tc/rings.json')); shape = R['shape']
T = json.load(open('tc/text.json'))
a, b = T['k']; cx, cy = T['center']
kf = lambda f: a * f + b
core96 = np.load('tc/core96.npy')          # logo, title, tagline
NAMES = ['logo', 'title', 'tagline']
LAST = 123

def dy_table(rows):
    fs = sorted(int(f) for f in rows)
    good = {f: rows[str(f)][1] for f in fs if rows[str(f)] and rows[str(f)][0] > 0.15 and rows[str(f)][2] > 0.05}
    gf = sorted(good)
    first, last = gf[0], gf[-1]
    tab = {}
    for f in range(0, LAST + 1):
        if f < first - 6:
            continue                       # not on screen yet
        if f in good:
            tab[f] = good[f]
        else:
            near = min(gf, key=lambda g: abs(g - f))
            tab[f] = good[near]
    return tab
DY = {n: dy_table(T['track'][n]) for n in NAMES}

def alpha_table(rows):
    fs = sorted(int(f) for f in rows)
    al = {f: (max(0.0, rows[str(f)][2]) if rows[str(f)] and rows[str(f)][0] > 0.15 else 0.0) for f in fs}
    full = next(f for f in fs if al[f] >= 0.97)
    return {f: min(1.0, al.get(f, 0.0)) for f in range(0, full)}   # fade-in frames only
AL = {n: alpha_table(T['track'][n]) for n in NAMES}
_REF = None
k3 = np.ones((3, 3), np.uint8)

def band_mask(f):
    k = kf(f)
    m = np.zeros((1080, 1920), np.uint8)
    ang = np.degrees(shape[2]); ratio = shape[3]
    for r in shape[4:7]:
        cv2.ellipse(m, (int(round(cx * 16)), int(round(cy * 16))), (int(round(r * k * 16)), int(round(r * k * ratio * 16))),
                    ang, 0, 360, 255, thickness=22, lineType=cv2.LINE_AA, shift=4)
    return m > 0

def _ref_clean():
    global _REF
    if _REF is None:
        fr = np.load('tc/frames130.npy', mmap_mode='r')
        im = fr[96].astype(np.float32)
        _REF = _process_basic(96, im)[0] - plate   # ring-free title card, full opacity
    return _REF

def keep_mask(f, img, bgf, rebuild=None):
    keep = np.zeros((1080, 1920), bool)
    for i, n in enumerate(NAMES):
        if f not in DY[n]:
            continue
        s = kf(f) / kf(96)
        M = np.array([[s, 0, cx - s * cx], [0, s, cy - s * cy + DY[n][f]]], np.float32)
        c = cv2.warpAffine(core96[i].astype(np.uint8) * 255, M, (1920, 1080), flags=cv2.INTER_LINEAR) > 60
        cd = cv2.dilate(c.astype(np.uint8), k3, iterations=1) > 0
        ring = (cv2.dilate(c.astype(np.uint8), k3, iterations=3) > 0) & ~cd
        dark = (img.mean(-1) < bgf.mean(-1) - 3)
        k_e = cd | (ring & dark)
        keep |= k_e
        if rebuild is not None and f in AL[n]:
            rebuild.append((n, M, cv2.dilate(c.astype(np.uint8), k3, iterations=3) > 0, AL[n][f]))
    return keep

def _process_basic(f, img, rebuild=None):
    fade = float(np.clip(img[:80, :80].mean() / pc, 0, 1))
    if fade > 0.9: fade = 1.0
    bgf = plate * fade
    band = band_mask(f)
    sel = band & ~keep_mask(f, img, bgf, rebuild)
    out = img.copy()
    out[sel] = bgf[sel]
    return out, band, bgf

def process(f, img):
    """img: float32 RGB 1080p frame f (modified copy returned)."""
    if f > LAST:
        return img
    reb = []
    out, band, bgf = _process_basic(f, img, reb)
    if reb:
        ref = _ref_clean()
        for n, M, region, a in reb:
            sel = region & band
            if not sel.any(): continue
            # element fading in: rebuild its pixels as the clean letters at opacity a over the background
            w = cv2.warpAffine(ref, M, (1920, 1080), flags=cv2.INTER_LINEAR)
            out[sel] = bgf[sel] + a * w[sel]
    return out

if __name__ == '__main__':
    fr = np.load('tc/frames130.npy')
    tiles = []
    for f in [12, 24, 40, 52, 62, 76, 84, 96, 110, 118]:
        o = process(f, fr[f].astype(np.float32))
        t = cv2.resize(np.clip(o, 0, 255).astype(np.uint8), (640, 360)); cv2.putText(t, str(f), (5, 20), 0, 0.6, (255, 255, 0), 1)
        tiles.append(t)
    rows = [np.concatenate(tiles[i:i + 2], 1) for i in range(0, 10, 2)]
    cv2.imwrite('tc/removed_tile.png', cv2.cvtColor(np.concatenate(rows, 0), cv2.COLOR_RGB2BGR))
    o = process(96, fr[96].astype(np.float32))
    cv2.imwrite('tc/removed_96.png', cv2.cvtColor(np.clip(o, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    o = process(80, fr[80].astype(np.float32))
    cv2.imwrite('tc/removed_80_zoom.png', cv2.cvtColor(np.clip(o, 0, 255).astype(np.uint8)[580:700, 340:1000], cv2.COLOR_RGB2BGR))


# ---- new title text: "Solix Application Retirement" (same font, colour and outline, sized to fit) ----
from PIL import Image, ImageDraw, ImageFont
NEW_TITLE = 'Solix Application Retirement'
TITLE_FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
TITLE_SIZE = 119.5
TITLE_BASELINE = 550.0          # reference-frame (frame 96) coordinates
TITLE_COLOR = np.array([234, 241, 255], np.float32)
_TL = None

def _title_layer():
    global _TL
    if _TL is None:
        S = 4
        f = ImageFont.truetype(TITLE_FONT, TITLE_SIZE * S)
        w = f.getlength(NEW_TITLE) / S
        x = cx - w / 2.0
        def draw(stroke):
            img = Image.new('L', (1920 * S, 1080 * S))
            ImageDraw.Draw(img).text((x * S, TITLE_BASELINE * S), NEW_TITLE, font=f, fill=255, anchor='ls',
                                     stroke_width=stroke * S, stroke_fill=255)
            return np.asarray(img.resize((1920, 1080), Image.LANCZOS), np.float32) / 255.0
        fill = draw(0)
        outline = np.clip(draw(3) - fill, 0, 1) * 0.6          # thin dark outline
        alpha = np.clip(fill + outline, 0, 1)
        color = fill[..., None] * TITLE_COLOR + outline[..., None] * np.array([4, 7, 16], np.float32)
        _TL = (color, alpha)
    return _TL

TROWS = T['track']['title']

def title_alpha(f):
    if f in AL['title']:
        return AL['title'][f]
    r = TROWS.get(str(f))
    if f >= 100 and r:                     # dissolve into scene 1
        return float(np.clip(r[2], 0, 1)) if r[0] > 0.15 else 0.0
    return 1.0 if f in DY['title'] else 0.0

_process_rings = process

def process(f, img):
    out = _process_rings(f, img)
    if f > LAST or f not in DY['title']:
        return out
    fade = float(np.clip(img[:80, :80].mean() / pc, 0, 1))
    if fade > 0.9: fade = 1.0
    s = kf(f) / kf(96)
    M = np.array([[s, 0, cx - s * cx], [0, s, cy - s * cy + DY['title'][f]]], np.float32)
    # erase the old title (and its outline)
    old = cv2.warpAffine(core96[1].astype(np.uint8) * 255, M, (1920, 1080), flags=cv2.INTER_LINEAR) > 30
    old = cv2.dilate(old.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=5) > 0
    out[old] = plate[old] * fade
    # draw the new title with the old title's opacity / rise / push-in
    a = title_alpha(f)
    if a > 0:
        color, alpha = _title_layer()
        c = cv2.warpAffine(color, M, (1920, 1080), flags=cv2.INTER_LINEAR)
        al = cv2.warpAffine(alpha, M, (1920, 1080), flags=cv2.INTER_LINEAR)[..., None] * a
        out[:] = out * (1 - al) + c * a
    return out
