"""Tati Tega reel compositor: Blender stills/sequences -> 9:16 video with camera moves, fire sparks, smoke,
steam, dust, labels and Telugu subtitles.  usage: python3 comp.py still t1 t2 ... | python3 comp.py <workers>"""
import math
import os
import subprocess
import sys
from multiprocessing import Process

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = "/home/user/Saianu/tati_tega_reel"
AUD = f"{ROOT}/audio"
REN = f"{ROOT}/renders"
FONTS = "/home/user/Saianu/maredumilli_reel/fonts"
F_SUB = f"{FONTS}/NotoSansTelugu%5Bwdth,wght%5D.ttf"
F_HEAD = f"{FONTS}/Ramabhadra-Regular.ttf"
W, H, FPS = 1080, 1920, 30
NV = 6
SCRATCH = "/tmp/claude-0/s/343804824573/scratchpad"


def _dur(k):
    p = f"{AUD}/t{k}.mp3"
    if os.path.exists(p):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                           capture_output=True, text=True)
        return float(r.stdout.strip())
    return [10.4, 14.1, 7.9, 18.0, 28.0, 12.0][k - 1]


VO_LEN = [_dur(k) for k in range(1, NV + 1)]
LEAD, TAIL, END_HOLD = 0.4, 0.55, 2.4
SCENES = []
_t = 0.0
for _k, _d in enumerate(VO_LEN):
    _e = _t + LEAD + _d + TAIL + (END_HOLD if _k == NV - 1 else 0)
    SCENES.append((_k, _t, _e))
    _t = _e
TOTAL = _t
VO_AT = [s[1] + LEAD for s in SCENES]


def _words(k):
    p = f"{AUD}/words_t{k}.txt"
    if not os.path.exists(p):
        return []
    out = []
    for tok in open(p).read().split():
        w, t = tok.rsplit("|", 1)
        out.append((w, float(t)))
    return out


WORDS = [_words(k + 1) for k in range(NV)]


def wt(k, key, default, nth=0):
    """absolute time at which the (nth) word containing key is spoken in VO k (0-based)"""
    c = 0
    for w, t in WORDS[k]:
        if key in w:
            if c == nth:
                return VO_AT[k] + t
            c += 1
    return SCENES[k][1] + default


def _subs():
    subs = []
    for k in range(NV):
        ws = WORDS[k]
        if not ws:
            continue
        line, st = [], None
        for i, (w, t) in enumerate(ws[:-1]):
            if st is None:
                st = t
            line.append(w)
            txt = " ".join(line)
            nxt = ws[i + 1][1]
            sent = w.endswith((".", "?", "!", "...", "…"))
            comma = w.endswith(",")
            if sent or (comma and len(txt) >= 14) or len(txt) >= 24 or ws[i + 1][0] == "END":
                txt = txt.replace("...", "…")
                if subs and len(txt) < 10 and subs[-1][3] == k and len(subs[-1][2]) + len(txt) <= 40:
                    subs[-1][1] = VO_AT[k] + nxt
                    subs[-1][2] += " " + txt
                else:
                    subs.append([VO_AT[k] + st, VO_AT[k] + nxt, txt, k])
                line, st = [], None
    for i in range(len(subs) - 1):
        subs[i][1] = min(subs[i][1] + 0.25, subs[i + 1][0] - 0.04)
    return [s_[:3] for s_ in subs]


SUBS = _subs()


def prog(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a))) if b > a else float(t >= a)


def eio(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def back_out(x):
    x = min(1.0, max(0.0, x))
    c1 = 1.7
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


# ================================================================== images
_IC = {}


def img(name):
    if name in _IC:
        return _IC[name]
    p = f"{REN}/{name}.png"
    if not os.path.exists(p):
        p2 = f"{REN}/{name}_mid.png"
        p = p2 if os.path.exists(p2) else f"{REN}/{name}_preview.png"
    im = Image.open(p).convert("RGB")
    # render at 1.12x of the frame so camera moves never show an edge
    im = im.resize((int(W * 1.12), int(H * 1.12)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    if len(_IC) > 40:
        _IC.clear()
    _IC[name] = a
    return a


def cam(a, zoom=1.0, cx=0.5, cy=0.5):
    """crop a (1.12x) frame: zoom>=1 relative to the full frame; cx,cy = focus in 0..1 of the source."""
    hs, ws_ = a.shape[:2]
    cw, ch = ws_ / (1.12 * zoom) * 1.0, hs / (1.12 * zoom)
    cw, ch = min(cw, ws_), min(ch, hs)
    x0 = min(max(cx * ws_ - cw / 2, 0), ws_ - cw)
    y0 = min(max(cy * hs - ch / 2, 0), hs - ch)
    im = Image.fromarray((a[int(y0):int(y0 + ch), int(x0):int(x0 + cw)] * 255).astype(np.uint8))
    im = im.resize((W, H), Image.BILINEAR)
    return np.asarray(im).astype(np.float32) / 255.0


# ================================================================== text sprites
_FC, _SP = {}, {}


def font(path, size):
    k = (path, size)
    if k not in _FC:
        f = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
        try:
            f.set_variation_by_axes([100, 600])
        except Exception:
            pass
        _FC[k] = f
    return _FC[k]


def sprite_sub(text):
    k = ("s", text)
    if k in _SP:
        return _SP[k]
    f = font(F_SUB, 50)
    d = ImageDraw.Draw(Image.new("L", (8, 8)))
    b = d.textbbox((0, 0), text, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    pw, ph = 30, 18
    w, h = tw + 2 * pw, th + 2 * ph
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.rounded_rectangle((6, 6, w + 6, h + 6), 24, fill=(20, 12, 6, 200))
    g.text((6 + pw - b[0], 6 + ph - b[1]), text, font=f, fill=(255, 250, 235, 255))
    if im.width > 1020:
        im = im.resize((1020, int(im.height * 1020 / im.width)), Image.LANCZOS)
    _SP[k] = im
    return im


def sprite_label(text, accent=(255, 176, 32), size=46, sub=None):
    k = ("l", text, accent, size, sub)
    if k in _SP:
        return _SP[k]
    f1 = font(F_HEAD, size)
    f2 = font(F_SUB, int(size * 0.62))
    d = ImageDraw.Draw(Image.new("L", (8, 8)))
    b1 = d.textbbox((0, 0), text, font=f1)
    b2 = d.textbbox((0, 0), sub, font=f2) if sub else (0, 0, 0, 0)
    tw = max(b1[2] - b1[0], b2[2] - b2[0])
    th = (b1[3] - b1[1]) + ((b2[3] - b2[1]) + 12 if sub else 0)
    pw, ph = 28, 16
    w, h = tw + 2 * pw, th + 2 * ph
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((10, 14, w + 10, h + 14), 20, fill=(0, 0, 0, 110))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6)))
    g = ImageDraw.Draw(im)
    g.rounded_rectangle((10, 10, w + 10, h + 10), 20, fill=(255, 251, 240, 240))
    g.rounded_rectangle((10, 10, 22, h + 10), 6, fill=accent + (255,))
    g.text((10 + pw + 4 - b1[0], 10 + ph - b1[1]), text, font=f1, fill=(40, 24, 10, 255))
    if sub:
        g.text((10 + pw + 4 - b2[0], 10 + ph + (b1[3] - b1[1]) + 12 - b2[1]), sub, font=f2, fill=(110, 80, 50, 255))
    _SP[k] = im
    return im


def sprite_title(text, size=96, fill=(255, 240, 200), stroke=(60, 25, 5)):
    k = ("t", text, size, fill)
    if k in _SP:
        return _SP[k]
    f = font(F_HEAD, size)
    d = ImageDraw.Draw(Image.new("L", (8, 8)))
    b = d.textbbox((0, 0), text, font=f, stroke_width=8)
    pad = 40
    im = Image.new("RGBA", (b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad), (0, 0, 0, 0))
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).text((pad - b[0], pad - b[1]), text, font=f, fill=(255, 150, 40, 180), stroke_width=16,
                           stroke_fill=(255, 150, 40, 160))
    im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), text, font=f, fill=fill + (255,), stroke_width=8,
                            stroke_fill=stroke + (255,))
    _SP[k] = im
    return im


def overlay(a, spr, cx, cy, op=1.0, sc=1.0):
    if op <= 0.003 or sc <= 0.01:
        return a
    im = spr
    if abs(sc - 1) > 0.005:
        im = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BICUBIC)
    arr = np.asarray(im).astype(np.float32) / 255.0
    h, w = arr.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb:
        return a
    sub = arr[ya - y0:yb - y0, xa - x0:xb - x0]
    al = sub[..., 3:4] * op
    a[ya:yb, xa:xb] = a[ya:yb, xa:xb] * (1 - al) + sub[..., :3] * al
    return a


def label(a, t, t0, t1, text, x, y, sub=None, accent=(255, 176, 32), size=46):
    if t < t0 - 0.01 or t > t1 + 0.4:
        return a
    p = prog(t, t0, t0 + 0.45)
    q = 1 - prog(t, t1, t1 + 0.35)
    return overlay(a, sprite_label(text, accent, size, sub), x, y + 30 * (1 - eio(p)), min(p * 1.6, q),
                   0.85 + 0.15 * back_out(p))


# ================================================================== particles / atmosphere
def soft_dots(a, pts, col, add=True):
    """pts: list of (x, y, radius, alpha). additive glow dots."""
    if not pts:
        return a
    lay = np.zeros((H, W), np.float32)
    for x, y, r, al in pts:
        x0, x1 = int(max(0, x - 3 * r)), int(min(W, x + 3 * r + 1))
        y0, y1 = int(max(0, y - 3 * r)), int(min(H, y + 3 * r + 1))
        if x0 >= x1 or y0 >= y1:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1]
        d2 = ((xx - x) ** 2 + (yy - y) ** 2) / (r * r)
        lay[y0:y1, x0:x1] += al * np.exp(-d2)
    lay = np.clip(lay, 0, 1.5)[..., None]
    c = np.array(col, np.float32)
    if add:
        return np.clip(a + lay * c, 0, 1)
    return a * (1 - np.clip(lay, 0, 1)) + np.clip(lay, 0, 1) * c


def sparks(a, t, cx, cy, spread=180, n=40, seed=1, scale=1.0):
    r = np.random.default_rng(seed)
    pts = []
    for i in range(n):
        life = r.uniform(1.2, 2.4)
        ph = (t / life + r.uniform()) % 1.0
        x = cx + r.uniform(-spread, spread) + 60 * math.sin(t * r.uniform(1, 3) + i) * ph
        y = cy - ph * r.uniform(250, 650) * scale
        al = (1 - ph) ** 1.5 * (0.6 + 0.4 * math.sin(t * 20 + i))
        pts.append((x, y, r.uniform(2.5, 5) * scale, al * 0.9))
    return soft_dots(a, pts, (1.0, 0.55, 0.15))


def smoke(a, t, cx, cy, n=10, seed=2, col=(0.75, 0.72, 0.7), amount=0.18, rise=500, width=160):
    r = np.random.default_rng(seed)
    pts = []
    for i in range(n):
        life = r.uniform(3, 5)
        ph = (t / life + r.uniform()) % 1.0
        x = cx + r.uniform(-width, width) * (0.4 + ph) + 80 * math.sin(t * 0.7 + i)
        y = cy - ph * rise
        pts.append((x, y, 60 + 120 * ph, amount * math.sin(math.pi * ph)))
    return soft_dots(a, pts, col, add=False)


def dust(a, t, n=26, seed=3, col=(1.0, 0.93, 0.75), amt=0.35):
    r = np.random.default_rng(seed)
    pts = []
    for i in range(n):
        x = (r.uniform(0, W) + t * r.uniform(-12, 12)) % W
        y = (r.uniform(0, H) - t * r.uniform(5, 25)) % H
        pts.append((x, y, r.uniform(1.5, 3.5), amt * (0.5 + 0.5 * math.sin(t * r.uniform(0.5, 2) + i))))
    return soft_dots(a, pts, col)


def glow_pulse(a, t, cx, cy, rad, col=(1.0, 0.45, 0.1), amt=0.08):
    yy, xx = np.ogrid[0:H, 0:W]
    m = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (rad * rad)))[..., None]
    fl = amt * (0.6 + 0.25 * math.sin(t * 9.0) + 0.15 * math.sin(t * 23.0 + 1))
    return np.clip(a + m * fl * np.array(col, np.float32), 0, 1)


_VIG = None


def grade(a):
    global _VIG
    if _VIG is None:
        yy, xx = np.ogrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
        _VIG = (1 - 0.28 * np.clip(d, 0, 1.2) ** 2)[..., None].astype(np.float32)
    a = a * _VIG
    return np.clip(a, 0, 1)


# ================================================================== shot timeline
def shot_list():
    """(t_start, t_end, renderer(t, lt) -> frame)"""
    S = []
    s = SCENES
    # --- scene 1 hook
    t_macro = wt(0, "ఇవి", 3.8)
    S.append((s[0][1], t_macro, "fire"))
    S.append((t_macro, s[0][2], "macro1"))
    # --- scene 2 munja vs tega
    S.append((s[1][1], s[1][2], "split"))
    # --- scene 3 planting
    t_cut = wt(2, "అక్కడి", 5.5)
    S.append((s[2][1], t_cut, "plant"))
    S.append((t_cut, s[2][2], "cut"))
    # --- scene 4 growth
    S.append((s[3][1], s[3][2], "grow"))
    # --- scene 5 harvest -> wash -> roast -> peel -> sapling
    t_wash = wt(4, "ఆ", 6.0)
    t_roast = wt(4, "బొగ్గుల", 9.5)
    t_peel = wt(4, "తొక్క", 13.0)
    t_sap = wt(4, "ఒకవేళ", 21.0)
    S.append((s[4][1], t_wash, "dig"))
    S.append((t_wash, t_roast, "wash"))
    S.append((t_roast, t_peel, "macro2"))
    S.append((t_peel, t_sap, "peel"))
    S.append((t_sap, s[4][2], "sapling"))
    # --- scene 6 closing
    S.append((s[5][1], s[5][2], "plate"))
    return S


SHOTS = shot_list()
XF = 0.45  # crossfade


def render_shot(kind, t, t0, t1):
    lt = t - t0
    d = max(0.1, t1 - t0)
    u = lt / d
    if kind == "fire":
        blink = any(abs(lt - b) < 0.07 for b in (1.6, 5.2, 8.6))
        a = cam(img("s1_fire_blink" if blink and os.path.exists(f"{REN}/s1_fire_blink.png") else "s1_fire"),
                1.0 + 0.1 * eio(u), 0.5, 0.45)
        a = glow_pulse(a, t, 600, 1500, 260, amt=0.1)
        a = sparks(a, t, 600, 1430, 150, 34, 11)
        a = smoke(a, t, 600, 1350, 8, 5, amount=0.12, rise=700)
        if lt < 3.2:
            p = prog(lt, 0.3, 1.0)
            q = 1 - prog(lt, 2.6, 3.2)
            a = overlay(a, sprite_title("తాటి తేగ", 120), W / 2, 150, min(p, q), 0.8 + 0.2 * back_out(p))
            a = overlay(a, sprite_title("అసలు కథ ఏంటి?", 64, (255, 255, 255)), W / 2, 275, min(p, q) * 0.95,
                        0.8 + 0.2 * back_out(p))
        return a
    if kind in ("macro1", "macro2"):
        a = cam(img("s1_macro"), 1.04 + 0.12 * eio(u), 0.5, 0.58)
        a = glow_pulse(a, t, 540, 1250, 420, amt=0.12)
        a = sparks(a, t, 540, 1300, 300, 60, 21 if kind == "macro1" else 22, 1.4)
        a = smoke(a, t, 540, 1100, 10, 6, amount=0.14, rise=900, width=300)
        if kind == "macro1":
            a = label(a, t, wt(0, "వేర్లా", 4.8) - 0.2, wt(0, "చూద్దాం", 9.5), "వేరా?", 300, 380, None, (230, 90, 40))
            a = label(a, t, wt(0, "ముంజలే", 5.8) - 0.1, wt(0, "చూద్దాం", 9.5), "ముంజా?", 780, 520, None, (230, 90, 40))
        else:
            a = label(a, t, t0 + 0.4, t1 - 0.3, "నిప్పుల సెగలో కాల్చడం", W / 2, 330)
        return a
    if kind == "split":
        # start on the munja half (top), glide to the ripe seeds (bottom)
        t_k = wt(1, "కానీ", 4.9) - t0
        m = eio(prog(lt, t_k - 0.3, t_k + 1.4))
        a = cam(img("s2_split"), 1.18 - 0.08 * m, 0.5, 0.36 + 0.28 * m)
        a = dust(a, t, 18, 4)
        a = label(a, t, wt(1, "ముంజలు", 2.4), wt(1, "కానీ", 4.9), "ముంజ", 300, 330, "గింజలోని లేత భాగం", (90, 170, 220))
        a = label(a, t, wt(1, "తేగ.", 10.3), t1 - 0.2, "తేగ = మొలకెత్తే గింజ", W / 2, 1180, None, (230, 120, 30))
        a = label(a, t, wt(1, "ఒకటి", 11.9), t1 - 0.2, "1 – 3 గింజలు", 760, 1420, "ఒక్కో పండులో", (230, 120, 30), 40)
        a = label(a, t, t0 + 0.4, t0 + 3.0, "ముంజ vs తేగ", W / 2, 250, None, (230, 90, 40), 56)
        return a
    if kind == "plant":
        a = cam(img("s3_plant"), 1.0 + 0.08 * eio(u), 0.5, 0.55)
        a = dust(a, t, 22, 7)
        a = label(a, t, t0 + 0.8, t1, "పండిన టెంకలు", 300, 1500, "తడి మట్టిలో పాతిపెడతారు", (230, 120, 30))
        return a
    if kind == "cut":
        a = cam(img("s3_cut"), 1.3 + 0.12 * eio(u), 0.5, 0.5)
        # moisture shimmer: soft blue glints drifting in the soil
        r = np.random.default_rng(8)
        pts = []
        for i in range(30):
            x, y = r.uniform(80, 1000), r.uniform(800, 1500)
            pts.append((x, y + 10 * math.sin(t * 1.5 + i), r.uniform(3, 6), 0.35 * (0.5 + 0.5 * math.sin(t * 3 + i))))
        a = soft_dots(a, pts, (0.5, 0.75, 1.0))
        a = label(a, t, t0 + 0.3, t1, "తేమ ముఖ్యం", W / 2, 1600, None, (60, 150, 230))
        return a
    if kind == "grow":
        # growth sequence 36 frames: still on the seed until "నిర్మాణం", grow until "ఇదే"
        g0 = wt(3, "గొట్టం", 3.0) - t0
        g1 = wt(3, "ఉబ్బుతుంది", 13.0) - t0 + 0.6
        fi = int(round(35 * eio(prog(lt, g0, g1))))
        name = "s4_grow_%03d" % fi
        # slow push-in on the descending tip around "షీత్"
        z_sheath = wt(3, "షీత్", 5.5) - t0
        zz = 1.0 + 0.22 * eio(prog(lt, z_sheath - 0.5, z_sheath + 2.5)) - 0.12 * eio(prog(lt, g1 - 1.0, g1 + 1.5))
        a = cam(img(name), zz, 0.5, 0.52)
        a = label(a, t, z_sheath - 0.2, wt(3, "గింజలోని", 8.5), "కోటిలిడనరీ షీత్", 290, 1000, "కిందికి గొట్టం", (230, 120, 30))
        a = label(a, t, wt(3, "పిండి", 11.0), t1, "భూగర్భ మొలక", 800, 1150, "పిండి పదార్థంతో ఉబ్బుతుంది", (120, 170, 60))
        if lt > wt(3, "తేగ", 15.5, 1) - t0 - 0.2 or lt > wt(3, "ఇదే", 16.5) - t0 - 0.3:
            a = label(a, t, wt(3, "ఇదే", 16.5) - 0.4, t1, "ఇదే తేగ!", W / 2, 1520, None, (230, 90, 40), 60)
        # downward arrow pulse beside the sheath while it grows
        if g0 < lt < g1:
            k = prog(lt, g0, g1)
            yb = 900 + 500 * k
            pts = [(640, yb - 55 * j + 15 * math.sin(t * 6), 12 - 1.5 * j, 0.9 - 0.13 * j) for j in range(6)]
            a = soft_dots(a, pts, (1.0, 0.75, 0.2))
        return a
    if kind == "dig":
        fi = int(lt * 8) % 14
        fi = fi if fi < 8 else 14 - fi
        a = cam(img("s5_dig_%03d" % fi), 1.02 + 0.06 * eio(u), 0.5, 0.55)
        a = dust(a, t, 20, 9)
        a = label(a, t, t0 + 0.6, t1, "జాగ్రత్తగా తవ్వి", W / 2, 300, "తేగ విరగకుండా", (230, 120, 30))
        return a
    if kind == "wash":
        a = cam(img("s5_wash"), 1.02 + 0.08 * eio(u), 0.5, 0.5)
        r = np.random.default_rng(12)
        pts = [(r.uniform(250, 830), r.uniform(800, 1250), r.uniform(2, 4),
                0.6 * (0.5 + 0.5 * math.sin(t * 4 + i * 1.7))) for i in range(30)]
        a = soft_dots(a, pts, (1.0, 1.0, 1.0))
        a = label(a, t, t0 + 0.2, t1, "నీటితో కడిగి", W / 2, 300, None, (60, 150, 230))
        return a
    if kind == "peel":
        a = cam(img("s5_peel"), 1.0 + 0.1 * eio(u), 0.5, 0.48)
        a = smoke(a, t, 540, 700, 8, 13, (0.95, 0.95, 0.95), 0.1, 500, 120)
        a = label(a, t, t0 + 0.4, t1, "పై తొక్క వలిచి", W / 2, 300, "లోపల లేత పిండి ముక్క", (230, 120, 30))
        return a
    if kind == "sapling":
        a = cam(img("s5_sapling"), 1.12 - 0.1 * eio(u), 0.5, 0.5)
        a = dust(a, t, 22, 14)
        a = label(a, t, wt(4, "కొత్త", 25.0) - 0.3, t1, "కొత్త తాటి చెట్టు", W / 2, 300, None, (120, 170, 60), 54)
        return a
    if kind == "plate":
        a = cam(img("s6_plate"), 1.0 + 0.08 * eio(u), 0.5, 0.56)
        a = smoke(a, t, 540, 1500, 10, 16, (1, 1, 1), 0.12, 600, 200)
        a = dust(a, t, 18, 15)
        t_cta = wt(5, "కామెంట్", 9.0) - 0.8
        a = label(a, t, wt(5, "తొలి", 4.0) - 0.2, t_cta - 0.1, "చెట్టు పుట్టుకలో తొలి అధ్యాయం", W / 2, 320, None,
                  (120, 170, 60), 48)
        if t > t_cta:
            p = prog(t, t_cta, t_cta + 0.5)
            a = overlay(a, sprite_title("మీకు ముందే తెలుసా?", 76, (255, 255, 255)), W / 2, 330, p, 0.8 + 0.2 * back_out(p))
            a = overlay(a, sprite_title("కామెంట్‌లో చెప్పండి", 60), W / 2, 450, prog(t, t_cta + 0.4, t_cta + 0.9),
                        0.8 + 0.2 * back_out(prog(t, t_cta + 0.4, t_cta + 0.9)))
        return a
    raise ValueError(kind)


def frame(t):
    cur = [(a, b, k) for a, b, k in SHOTS if a - XF / 2 <= t < b + XF / 2]
    if not cur:
        cur = [SHOTS[-1]]
    if len(cur) == 1:
        a0, b0, k0 = cur[0]
        out = render_shot(k0, t, a0, b0)
    else:
        (a0, b0, k0), (a1, b1, k1) = cur[0], cur[1]
        m = eio(prog(t, a1 - XF / 2, a1 + XF / 2))
        out = render_shot(k0, t, a0, b0) * (1 - m) + render_shot(k1, t, a1, b1) * m
    out = grade(out)
    for s0, s1, txt in SUBS:
        if s0 - 0.1 <= t <= s1 + 0.1:
            op = min(prog(t, s0 - 0.1, s0 + 0.12), 1 - prog(t, s1 - 0.05, s1 + 0.1))
            out = overlay(out, sprite_sub(txt), W / 2, 1745, op)
            break
    if t > TOTAL - 0.6:
        out = out * (1 - prog(t, TOTAL - 0.6, TOTAL))
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)


def write_srt(path):
    def ts(x):
        h, r = divmod(x, 3600)
        m, s_ = divmod(r, 60)
        return "%02d:%02d:%02d,%03d" % (h, m, int(s_), int((s_ % 1) * 1000))
    with open(path, "w") as f:
        for i, (a, b, txt) in enumerate(SUBS, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{txt}\n\n")


def worker(idx, n, tot):
    out = f"{ROOT}/build/chunks/c{idx:02d}.mp4"
    fs = list(range(idx * tot // n, (idx + 1) * tot // n))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in fs:
        p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close()
    p.wait()
    print("chunk", idx, "done", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "still":
        for tt in sys.argv[2:]:
            Image.fromarray(frame(float(tt))).save(f"{SCRATCH}/tg_{tt}.png")
        sys.exit()
    nw = int(sys.argv[1])
    os.makedirs(f"{ROOT}/build/chunks", exist_ok=True)
    tot = int(TOTAL * FPS)
    NCH = 16
    print("total", TOTAL, "frames", tot, "shots", [(round(a, 1), k) for a, b, k in SHOTS])
    pending = list(range(NCH))
    running = []
    while pending or running:
        while pending and len(running) < nw:
            i = pending.pop(0)
            pr = Process(target=worker, args=(i, NCH, tot))
            pr.start()
            running.append(pr)
        running[0].join()
        running.pop(0)
    with open(f"{ROOT}/build/chunks/list.txt", "w") as f:
        for i in range(NCH):
            f.write(f"file 'c{i:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i",
                    f"{ROOT}/build/chunks/list.txt", "-c", "copy", f"{ROOT}/build/video_noaudio.mp4"])
    write_srt(f"{ROOT}/Tati_Tega_Telugu.srt")
    print("done", TOTAL)
