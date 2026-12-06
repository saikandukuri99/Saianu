# v3 motion-graphics renderer - SolixEmpower "The Request" (SAP & Oracle EBS), 4K.
# Design space 1920x1080, rendered at S=2 -> 3840x2160.
# Usage:  python3 render3.py <out.mp4> <f0> <f1>      |   python3 render3.py still <t> <png> [half]
import sys, os, math, random, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script7 import TL, ENDCARD, TOTAL, FPS, W, H, wt, wte

S = 2
FW, FH = W * S, H * S
ASSETS = "/home/user/Saianu/source/assets"
FD = "/usr/share/fonts/opentype/inter/"

# ------------------------------------------------------------------ basics
FONTS = {"r": FD + "Inter-Regular.otf", "m": FD + "Inter-Medium.otf", "s": FD + "Inter-SemiBold.otf",
         "b": FD + "Inter-Bold.otf", "x": FD + "InterDisplay-ExtraBold.otf", "d": FD + "InterDisplay-Bold.otf",
         "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
         "monob": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"}

@functools.lru_cache(None)
def FF(w, px): return ImageFont.truetype(FONTS[w], max(1, int(px)))
def F(w, size): return FF(w, round(size * S))

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def eback(x, s=1.7): x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)
def lerp(a, b, x): return a + (b - a) * x
def lerpc(c1, c2, x): return tuple(int(round(lerp(a, b, x))) for a, b in zip(c1, c2))
def win(t, a, b, fi=0.35, fo=0.35):
    """fade-in at a, fade-out at b"""
    return eio(prog(t, a, a + fi)) * (1 - eio(prog(t, b - fo, b)))

WHITE = (255, 255, 255); INK = (16, 22, 44); MUTE = (150, 163, 198); DIM = (100, 112, 150)
RED = (236, 56, 46); BLUE = (46, 140, 255); LBLUE = (110, 180, 255); GOLD = (240, 178, 56)
GREEN = (52, 205, 125); AMBER = (246, 170, 60); GREY = (120, 128, 148)


class Layer:
    """RGBA drawing surface in design units; every op is alpha-composited (Pillow doesn't blend on RGBA)."""
    def __init__(self, w, h, k=2):
        self.w, self.h, self.k, self.m = w, h, k, S * k
        self.im = Image.new("RGBA", (int(math.ceil(w * self.m)), int(math.ceil(h * self.m))), (0, 0, 0, 0))

    def _comp(self, b, fn):
        x0, y0 = max(0, int(math.floor(b[0])) - 6), max(0, int(math.floor(b[1])) - 6)
        x1, y1 = min(self.im.width, int(math.ceil(b[2])) + 6), min(self.im.height, int(math.ceil(b[3])) + 6)
        if x1 <= x0 or y1 <= y0: return
        tmp = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        fn(ImageDraw.Draw(tmp), x0, y0)
        self.im.alpha_composite(tmp, (x0, y0))

    def rrect(self, x0, y0, x1, y1, r=0, fill=None, outline=None, width=0):
        m = self.m; b = (x0 * m, y0 * m, x1 * m, y1 * m)
        self._comp(b, lambda d, ox, oy: d.rounded_rectangle((b[0] - ox, b[1] - oy, b[2] - ox, b[3] - oy), r * m,
                                                            fill=fill, outline=outline, width=int(round(width * m))))

    def ellipse(self, cx, cy, rx, ry=None, fill=None, outline=None, width=0):
        ry = rx if ry is None else ry; m = self.m
        b = ((cx - rx) * m, (cy - ry) * m, (cx + rx) * m, (cy + ry) * m)
        self._comp(b, lambda d, ox, oy: d.ellipse((b[0] - ox, b[1] - oy, b[2] - ox, b[3] - oy), fill=fill,
                                                  outline=outline, width=int(round(width * m))))

    def arc(self, cx, cy, r, a0, a1, fill, width, ry=None):
        ry = r if ry is None else ry
        m = self.m; b = ((cx - r) * m, (cy - ry) * m, (cx + r) * m, (cy + ry) * m)
        self._comp(b, lambda d, ox, oy: d.arc((b[0] - ox, b[1] - oy, b[2] - ox, b[3] - oy), a0, a1, fill=fill,
                                              width=int(round(width * m))))

    def line(self, pts, fill, width=1, joint="curve"):
        m = self.m; P = [(x * m, y * m) for x, y in pts]; wpx = width * m
        b = (min(p[0] for p in P) - wpx, min(p[1] for p in P) - wpx, max(p[0] for p in P) + wpx, max(p[1] for p in P) + wpx)
        self._comp(b, lambda d, ox, oy: d.line([(x - ox, y - oy) for x, y in P], fill=fill, width=int(round(wpx)), joint=joint))

    def poly(self, pts, fill):
        m = self.m; P = [(x * m, y * m) for x, y in pts]
        b = (min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P))
        self._comp(b, lambda d, ox, oy: d.polygon([(x - ox, y - oy) for x, y in P], fill=fill))

    def font(self, w, size): return FF(w, round(size * self.m))
    def tlen(self, s, w, size): return self.font(w, size).getlength(s) / self.m

    def text(self, x, y, s, w, size, fill, anchor="la"):
        f = self.font(w, size); m = self.m
        bb = f.getbbox(s, anchor=anchor)
        b = (x * m + bb[0], y * m + bb[1], x * m + bb[2], y * m + bb[3])
        self._comp(b, lambda d, ox, oy: d.text((x * m - ox, y * m - oy), s, font=f, fill=fill, anchor=anchor))

    def tracked(self, x, y, s, w, size, fill, track, anchor="l"):
        """letter-spaced text; anchor l / m / r on the x axis, y = middle"""
        f = self.font(w, size)
        adv = [f.getlength(c) / self.m + track for c in s]
        tot = sum(adv) - track
        xx = x if anchor == "l" else x - tot / 2 if anchor == "m" else x - tot
        for c, a in zip(s, adv):
            if c != " ": self.text(xx, y, c, w, size, fill, "lm")
            xx += a
        return tot

    def put(self, el, x, y, center=True):
        """paste an S-scale element (design coords)"""
        e = el.resize((max(1, round(el.width * self.k)), max(1, round(el.height * self.k))), Image.LANCZOS) if self.k != 1 else el
        px, py = x * self.m, y * self.m
        if center: px -= e.width / 2; py -= e.height / 2
        self.im.alpha_composite(e, (int(round(px)), int(round(py))))

    def done(self):
        if self.k == 1: return self.im
        return self.im.resize((round(self.w * S), round(self.h * S)), Image.LANCZOS)


def shadowed(el, blur=18, off=10, alpha=0.55):
    p = int((blur * 2 + off) * S)
    big = Image.new("RGBA", (el.width + 2 * p, el.height + 2 * p), (0, 0, 0, 0))
    a = el.getchannel("A").point(lambda v: int(v * alpha))
    sh = Image.new("RGBA", el.size, (0, 0, 0, 255)); sh.putalpha(a)
    big.paste(sh, (p, p + int(off * S)))
    big = big.filter(ImageFilter.GaussianBlur(blur * S * 0.5))
    big.alpha_composite(el, (p, p))
    return big


def glow(el, r=14, k=1.4):
    pad = int(r * 3 * S)
    big = Image.new("RGBA", (el.width + 2 * pad, el.height + 2 * pad), (0, 0, 0, 0))
    big.paste(el, (pad, pad), el)
    halo = big.filter(ImageFilter.GaussianBlur(r * S))
    halo.putalpha(halo.getchannel("A").point(lambda v: min(255, int(v * k))))
    halo.alpha_composite(big)
    return halo


@functools.lru_cache(None)
def T(s, w, size, fill=WHITE):
    """text element at S scale"""
    f = F(w, size)
    bb = f.getbbox(s)
    pad = 4
    im = Image.new("RGBA", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), s, font=f, fill=fill)
    return im


@functools.lru_cache(None)
def TB(s, w, size, fill=WHITE):
    """baseline-consistent text element: every word gets the same ascent/descent box"""
    f = F(w, size)
    asc, desc = f.getmetrics()
    pad = 4
    wd = int(f.getlength(s)) + 2 * pad
    im = Image.new("RGBA", (wd, asc + desc + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad, pad + asc), s, font=f, fill=fill, anchor="ls")
    return im


@functools.lru_cache(None)
def GT(s, w, size, c1, c2):
    m = T(s, w, size).getchannel("A")
    arr = np.zeros((m.height, m.width, 4), np.uint8)
    xs = np.linspace(0, 1, m.width)[None, :, None]
    arr[..., :3] = (np.array(c1)[None, None, :] * (1 - xs) + np.array(c2)[None, None, :] * xs).astype(np.uint8)
    arr[..., 3] = np.array(m)
    return Image.fromarray(arr, "RGBA")


def put(C, el, x, y, a=1.0, anchor="c"):
    if el is None or a <= 0.003: return
    px, py = x * S, y * S
    if anchor == "c": px -= el.width / 2; py -= el.height / 2
    elif anchor == "lm": py -= el.height / 2
    elif anchor == "rm": px -= el.width; py -= el.height / 2
    m = el.getchannel("A")
    if a < 0.997: m = m.point(lambda v, a=a: int(v * a))
    C.paste(el, (int(round(px)), int(round(py))), m)


def xf(el, scale=1.0, rot=0.0):
    if abs(scale - 1) > 0.003:
        el = el.resize((max(1, int(el.width * scale)), max(1, int(el.height * scale))), Image.BICUBIC)
    if abs(rot) > 0.05:
        el = el.rotate(rot, Image.BICUBIC, expand=True)
    return el


def fdraw(C): return ImageDraw.Draw(C, "RGBA")
def P(x, y): return (x * S, y * S)

LOGO = Image.open(ASSETS + "/logo_white.png").convert("RGBA"); LOGO = LOGO.crop(LOGO.getbbox())

@functools.lru_cache(None)
def logo(width):
    return LOGO.resize((round(width * S), round(LOGO.height * width * S / LOGO.width)), Image.LANCZOS)


@functools.lru_cache(None)
def gline(width, thick=4):
    L = Layer(width, thick + 4, k=1)
    arr = np.zeros((L.im.height, L.im.width, 4), np.uint8)
    xs = np.linspace(0, 1, L.im.width)
    col = np.array(RED)[None, :] * (1 - xs[:, None]) + np.array(BLUE)[None, :] * xs[:, None]
    a = np.minimum(1, np.minimum(xs, 1 - xs) * 8) * 255
    y0, y1 = int(2 * S), int((2 + thick) * S)
    arr[y0:y1, :, :3] = col[None].astype(np.uint8)
    arr[y0:y1, :, 3] = a[None].astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def gline_put(C, x, y, width, frac, a=1.0, thick=4):
    if frac <= 0.01: return
    el = gline(width, thick)
    wpx = int(el.width * frac)
    if wpx < 2: return
    put(C, el.crop((0, 0, wpx, el.height)), x - width / 2, y, a, anchor="lm")

# ------------------------------------------------------------------ background (precomputed at 4K)
def _radial(cx, cy, c_in, c_out, rad, extra=()):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - cx) / rad) ** 2 + ((yy - cy) / (rad * 0.8)) ** 2)
    k = np.clip(d, 0, 1)[..., None] ** 1.3
    img = np.array(c_in, np.float32) * (1 - k) + np.array(c_out, np.float32) * k
    for (ex, ey, ec, er, ea) in extra:
        dd = np.sqrt((xx - ex) ** 2 + (yy - ey) ** 2) / er
        img = img + np.array(ec, np.float32) * (np.exp(-dd * dd * 2.2)[..., None] * ea)
    vd = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    v = 1 - np.clip((vd - 0.55) / 0.6, 0, 1) ** 1.6 * 0.75
    return np.clip(img * v[..., None], 0, 255)

def _bg(arr):
    im = Image.fromarray(arr.astype(np.uint8), "RGB").resize((FW, FH), Image.BICUBIC)
    a = np.asarray(im).astype(np.int16)
    noise = np.random.default_rng(3).integers(-2, 3, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + noise, 0, 255).astype(np.uint8), "RGB")

_R = _radial(960, 430, (62, 12, 22), (7, 3, 9), 1300, [(220, 300, (130, 22, 22), 520, 0.35), (1720, 820, (95, 15, 30), 620, 0.3)])
BG_RED = _bg(_R)
BG_RED_HOT = _bg(_radial(960, 430, (92, 14, 24), (14, 3, 9), 1300, [(220, 300, (170, 26, 22), 520, 0.4), (1720, 820, (120, 18, 30), 620, 0.35)]))
BG_BLUE = _bg(_radial(960, 400, (18, 42, 120), (3, 7, 24), 1350, [(260, 240, (0, 70, 170), 540, 0.3), (1700, 860, (40, 30, 140), 680, 0.3)]))
del _R

@functools.lru_cache(None)
def bokeh(r, col):
    s = int(r * 4 * S)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    c = s / 2; rr = r * S
    ImageDraw.Draw(im).ellipse((c - rr, c - rr, c + rr, c + rr), fill=col + (255,))
    return im.filter(ImageFilter.GaussianBlur(rr * 0.35))

_rng = random.Random(7)
PARTS = [dict(x=_rng.uniform(0, W), y=_rng.uniform(0, H), r=_rng.choice([5, 8, 12, 18, 28]),
              vx=_rng.uniform(-12, 12), vy=_rng.uniform(-20, -4), a=_rng.uniform(0.06, 0.24),
              ph=_rng.uniform(0, 6.28)) for _ in range(38)]

T3 = TL[2]["start"]

def mood(t): return eio(prog(t, T3 - 0.1, T3 + 1.9))

def background(t):
    m = mood(t)
    if m < 0.999:
        pulse = (0.5 + 0.5 * math.sin(t * 2 * math.pi * 0.85)) ** 2 * 0.55
        red = Image.blend(BG_RED, BG_RED_HOT, pulse)
        C = red if m <= 0.001 else Image.blend(red, BG_BLUE, m)
    else:
        C = BG_BLUE.copy()
    pc = lerpc((255, 96, 76), (100, 170, 255), m)
    for p in PARTS:
        x = (p["x"] + p["vx"] * t) % (W + 200) - 100
        y = (p["y"] + p["vy"] * t) % (H + 200) - 100
        a = p["a"] * (0.7 + 0.3 * math.sin(t * 1.3 + p["ph"]))
        put(C, bokeh(p["r"], pc if p["r"] > 10 else WHITE), x, y, a)
    return C

# ------------------------------------------------------------------ icons drawn into layers
def ic_clock(L, cx, cy, r, col, width=None):
    width = width or r * 0.2
    L.ellipse(cx, cy, r, outline=col, width=width)
    L.line([(cx, cy - r * 0.55), (cx, cy), (cx + r * 0.42, cy + r * 0.2)], col, width * 0.9)

def ic_lock(L, cx, cy, s, col):
    L.arc(cx, cy - s * 0.18, s * 0.26, 180, 360, col, s * 0.11)
    L.line([(cx - s * 0.26, cy - s * 0.18), (cx - s * 0.26, cy)], col, s * 0.11)
    L.line([(cx + s * 0.26, cy - s * 0.18), (cx + s * 0.26, cy)], col, s * 0.11)
    L.rrect(cx - s * 0.38, cy - s * 0.05, cx + s * 0.38, cy + s * 0.45, s * 0.08, fill=col)

def ic_check(L, cx, cy, r, bg, fg=WHITE):
    L.ellipse(cx, cy, r, fill=bg)
    L.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.36), (cx + r * 0.48, cy - r * 0.32)], fg, r * 0.22)

def ic_search(L, cx, cy, s, col):
    L.ellipse(cx - s * 0.1, cy - s * 0.1, s * 0.3, outline=col, width=s * 0.1)
    L.line([(cx + s * 0.12, cy + s * 0.12), (cx + s * 0.4, cy + s * 0.4)], col, s * 0.12)

def ic_doc(L, cx, cy, s, col):
    L.rrect(cx - s * 0.32, cy - s * 0.42, cx + s * 0.32, cy + s * 0.42, s * 0.08, outline=col, width=s * 0.08)
    for i in range(3):
        L.line([(cx - s * 0.17, cy - s * 0.16 + i * s * 0.16), (cx + s * 0.17, cy - s * 0.16 + i * s * 0.16)], col, s * 0.07)

def ic_power(L, cx, cy, r, col, width):
    L.arc(cx, cy, r, 300, 600, col, width)
    L.line([(cx, cy - r * 1.15), (cx, cy - r * 0.2)], col, width)

def ic_db(L, cx, cy, s, col):
    for i in range(3):
        y = cy - s * 0.3 + i * s * 0.3
        L.ellipse(cx, y, s * 0.36, s * 0.12, outline=col, width=s * 0.08)

def ic_link(L, cx, cy, s, col):
    L.rrect(cx - s * 0.5, cy - s * 0.2, cx + s * 0.05, cy + s * 0.2, s * 0.2, outline=col, width=s * 0.12)
    L.rrect(cx - s * 0.05, cy - s * 0.2, cx + s * 0.5, cy + s * 0.2, s * 0.2, outline=col, width=s * 0.12)

def ic_shield(L, cx, cy, s, col):
    L.poly([(cx, cy - s * 0.5), (cx + s * 0.42, cy - s * 0.32), (cx + s * 0.36, cy + s * 0.18), (cx, cy + s * 0.5),
            (cx - s * 0.36, cy + s * 0.18), (cx - s * 0.42, cy - s * 0.32)], col)
    L.line([(cx - s * 0.18, cy), (cx - s * 0.04, cy + s * 0.15), (cx + s * 0.2, cy - s * 0.14)], WHITE, s * 0.09)

# ------------------------------------------------------------------ the audit card
CW, CH = 560, 262
_ul_x0 = None

@functools.lru_cache(None)
def card(ul_step=16, checks=0):
    """ul_step 0..16 = gold underline progress under 'goods receipt'; checks 0..2 ticked boxes"""
    L = Layer(CW, CH)
    L.rrect(0, 0, CW, CH, 16, fill=(249, 246, 238, 255))
    L.tracked(30, 36, "GROUP AUDIT REQUEST", "s", 11.5, (128, 126, 132, 255), 2.2)
    # Due Friday pill
    L.rrect(410, 22, 532, 50, 14, fill=(255, 238, 196, 255), outline=(232, 176, 60, 255), width=1.5)
    ic_clock(L, 428, 36, 7, (196, 130, 20, 255), 1.8)
    L.text(442, 36, "Due Friday", "b", 13.5, (90, 62, 10, 255), "lm")
    L.text(30, 64, "Supplier invoices paid", "d", 31, INK + (255,))
    L.text(30, 103, "without a goods receipt", "d", 31, INK + (255,))
    x0 = 30 + L.tlen("without a ", "d", 31); x1 = 30 + L.tlen("without a goods receipt", "d", 31)
    if ul_step > 0:
        L.rrect(x0, 142, x0 + (x1 - x0) * ul_step / 16, 147, 2.5, fill=GOLD + (255,))
    L.rrect(30, 162, 132, 190, 7, fill=(255, 241, 205, 255), outline=(232, 176, 60, 255), width=1.5)
    L.text(81, 176, "FY 2021-22", "b", 13.5, (90, 62, 10, 255), "mm")
    for i, (s, col, x) in enumerate([("Oracle E-Business Suite", RED, 30), ("SAP ECC", (30, 120, 230), 300)]):
        if i < checks:
            L.rrect(x, 207, x + 22, 229, 5, fill=(30, 120, 230, 255))
            L.line([(x + 5, 218), (x + 9.5, 223), (x + 17, 212)], WHITE + (255,), 2.6)
        else:
            L.rrect(x, 207, x + 22, 229, 5, fill=WHITE + (255,), outline=(170, 170, 180, 255), width=1.6)
        tw = L.tlen(s, "b", 13)
        L.rrect(x + 32, 205, x + 32 + tw + 24, 231, 13, fill=col + (255,))
        L.text(x + 44, 218, s, "b", 13, WHITE + (255,), "lm")
    return shadowed(L.done(), 16, 10, 0.6)

@functools.lru_cache(None)
def stamp_answered():
    L = Layer(330, 96)
    col = (34, 104, 226, 255)
    L.rrect(4, 4, 326, 92, 12, outline=col, width=5)
    L.rrect(14, 14, 316, 82, 8, outline=col, width=2)
    L.tracked(165, 49, "ANSWERED", "x", 44, col, 6, "m")
    return L.done().rotate(12, Image.BICUBIC, expand=True)

# ------------------------------------------------------------------ captions (karaoke)
CAP_SIZE = 33
CAP_Y = 1002

@functools.lru_cache(None)
def cap_layout(li, ci):
    c = TL[li]["chunks"][ci]
    f = F("b", CAP_SIZE)
    sp = f.getlength(" ") / S * 1.75          # wider word spacing, as in the final reference
    xs, x = [], 0.0
    for (wd, _, _) in c["words"]:
        xs.append(x); x += f.getlength(wd) / S + sp
    total = x - sp
    pad = 40
    L = Layer(total + 2 * pad, CAP_SIZE * 2 + 2 * pad, k=1)
    for (wd, _, _), xx in zip(c["words"], xs):
        L.text(pad + xx, pad + CAP_SIZE * 0.2, wd, "b", CAP_SIZE, (0, 0, 0, 255))
    sh = L.done().filter(ImageFilter.GaussianBlur(10 * S))
    sh.putalpha(sh.getchannel("A").point(lambda v: min(255, int(v * 2.2))))
    return xs, total, sh, pad

# Captions only for the rows that have a caption in the client's list (rows marked "-" have none):
# no captions for line 1, "Hey, take a breath", "Dark data -> readable", "Wait... so I can just ask it?" and line 9.
NO_CAP = {(0, 0), (0, 1), (0, 2), (0, 3), (2, 0), (5, 3), (6, 0), (8, 0), (8, 1), (8, 2)}

def captions(C, t):
    f = F("b", CAP_SIZE)
    for li, Ln in enumerate(TL):
        if not (Ln["start"] - 0.3 <= t <= Ln["end"] + 0.5): continue
        for ci, c in enumerate(Ln["chunks"]):
            if (li, ci) in NO_CAP: continue
            if not (c["show0"] <= t <= c["show1"]): continue
            a = eio(prog(t, c["show0"], c["show0"] + 0.16)) * (1 - eio(prog(t, c["show1"] - 0.16, c["show1"])))
            xs, total, sh, pad = cap_layout(li, ci)
            x0 = W / 2 - total / 2
            put(C, sh, x0 - pad, CAP_Y - pad - CAP_SIZE * 0.2 + 4, a * 0.75, anchor="lt")
            words = c["words"]
            cur = -1
            for i, (wd, ws, we) in enumerate(words):
                if t >= ws - 0.03: cur = i
            if t > words[-1][2] + 0.25: cur = -1          # line finished: all white, no pill
            if cur >= 0:
                wd, ws, we = words[cur]
                col = (226, 52, 58) if li < 2 else (34, 112, 240)
                pop = 1 - eo(prog(t, ws - 0.03, ws + 0.12))
                hh = CAP_SIZE * 0.72 + 2 * pop
                xl = x0 + xs[cur] - 10 - 2 * pop
                xr = x0 + xs[cur] + f.getlength(wd) / S + 6 + 2 * pop
                fdraw(C).rounded_rectangle((*P(xl, CAP_Y - hh), *P(xr, CAP_Y + hh)), int(hh * S), fill=col + (int(240 * a),))
            for i, ((wd, ws, we), x) in enumerate(zip(words, xs)):
                el = TB(wd, "b", CAP_SIZE)
                spoken = cur < 0 and t > words[-1][2] or i <= cur
                put(C, el, x0 + x - 4 / S, CAP_Y, a * (1.0 if spoken else 0.42), anchor="lm")

# ================================================================== SCENE 1+2: the problem (red)
L0, L1 = 0, 1
T_AND = wt(0, 3); T_GOODS = wt(0, 18); T_REC = wte(0, 19); T_FRI = wt(0, 20)
T_RECS = wt(1, 0); T_ORA = wt(1, 7); T_SAP = wt(1, 11); T_RO = wt(1, 13); T_PAY = wt(1, 16)
T_NOBODY = wt(1, 22); T_STILL = wt(1, 27)

@functools.lru_cache(None)
def monday_title():
    L = Layer(620, 90, k=2)
    ic_clock(L, 40, 45, 26, GOLD + (255,), 5.5)
    L.tracked(90, 45, "MONDAY · 09:00", "x", 50, WHITE + (255,), 9, "l")
    return L.done()

ORA_ROWS = [("AP_INVOICES_ALL", "INVOICE_ID · VENDOR_ID · INVOICE_AMOUNT"),
            ("RCV_TRANSACTIONS", "SHIPMENT_HEADER_ID · PO_HEADER_ID · QUANTITY"),
            ("AP_CHECKS_ALL", "CHECK_ID · CHECK_DATE · AMOUNT")]
SAP_ROWS = [("RBKP", "BELNR · GJAHR · LIFNR · RMWWR"),
            ("EKBE", "EBELN · EBELP · VGABE · MENGE"),
            ("BSEG", "BUKRS · BELNR · HKONT · WRBTR")]
PW, PH = 690, 420

@functools.lru_cache(None)
def sys_panel(name, col, rows):
    L = Layer(PW, PH)
    L.rrect(0, 0, PW, PH, 16, fill=(24, 16, 26, 236), outline=(255, 255, 255, 34), width=1.5)
    L.ellipse(28, 34, 6, fill=col + (255,))
    L.text(44, 34, name, "b", 21, WHITE + (255,), "lm")
    L.line([(0, 64), (PW, 64)], (255, 255, 255, 22), 1.2)
    for i, (tb, cols) in enumerate(rows):
        y = 92 + i * 80
        L.text(28, y, tb, "monob", 20, (226, 230, 244, 255))
        L.text(28, y + 32, cols, "mono", 13, (125, 128, 152, 255))
        if i < 2: L.line([(28, y + 62), (PW - 28, y + 62)], (255, 255, 255, 14), 1)
    L.line([(0, 330), (PW, 330)], (255, 255, 255, 22), 1.2)
    return shadowed(L.done(), 18, 12, 0.6)

@functools.lru_cache(None)
def status_live():
    L = Layer(90, 30); L.ellipse(14, 15, 5, fill=GREEN + (255,)); L.text(26, 15, "Live", "b", 15, GREEN + (255,), "lm")
    return L.done()

@functools.lru_cache(None)
def status_ro():
    L = Layer(250, 30)
    ic_lock(L, 236, 15, 17, AMBER + (255,))
    L.text(222, 15, "Read-only since 2023", "b", 15, AMBER + (255,), "rm")
    return L.done()

@functools.lru_cache(None)
def cost_strip():
    L = Layer(PW, 90)
    L.text(28, 38, "Paid every", "s", 14, MUTE + (255,), "lm"); L.text(28, 58, "month", "s", 14, MUTE + (255,), "lm")
    for i, s in enumerate(["License", "Hosting", "Support"]):
        x = 160 + i * 172
        L.rrect(x, 22, x + 156, 72, 9, fill=(250, 248, 244, 255))
        L.text(x + 14, 38, s, "b", 15, INK + (255,), "lm")
        L.rrect(x + 14, 54, x + 120, 60, 3, fill=(200, 200, 210, 255))
    return L.done()

@functools.lru_cache(None)
def cost_chip_pulse():
    L = Layer(156, 50); L.rrect(0, 0, 156, 50, 9, outline=(255, 120, 100, 255), width=2.5)
    return L.done()

AVS = ["AK", "BM", "SP", "JD", "NV", "TL"]

@functools.lru_cache(None)
def avatar(s):
    L = Layer(52, 52)
    L.ellipse(26, 26, 23, fill=(48, 40, 62, 255), outline=(255, 255, 255, 80), width=1.5)
    L.text(26, 26, s, "b", 14, WHITE + (255,), "mm")
    return L.done()

@functools.lru_cache(None)
def who_label():
    L = Layer(140, 50)
    L.text(70, 15, "Who can still", "s", 13, MUTE + (255,), "mm"); L.text(70, 34, "report on it", "s", 13, MUTE + (255,), "mm")
    return L.done()

@functools.lru_cache(None)
def week_strip():
    L = Layer(560, 90)
    L.line([(40, 30), (520, 30)], (255, 255, 255, 60), 2)
    for i, d in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri"]):
        x = 40 + i * 120
        L.text(x, 8, d, "b", 15, (WHITE if i == 0 else MUTE) + (255,), "mm")
        L.ellipse(x, 30, 5, fill=(WHITE if i == 0 else (120, 110, 130)) + (255,))
    L.tracked(40, 56, "TODAY", "b", 11, WHITE + (255,), 2, "m")
    return L.done()

@functools.lru_cache(None)
def due_mark():
    L = Layer(80, 70)
    L.ellipse(40, 22, 9, fill=RED + (255,))
    L.tracked(40, 48, "DUE", "x", 12, (255, 110, 96, 255), 2.4, "m")
    return L.done()

def card_pose(t):
    """position/scale/rotation of the audit card in the problem scene"""
    a_in = eo(prog(t, T_AND - 0.35, T_AND + 0.45))
    x, y, s, r = 960, lerp(1250, 420, a_in), lerp(0.85, 1.0, a_in), lerp(9, -2, a_in)
    up = eio(prog(t, T_FRI - 0.25, T_FRI + 0.35))
    y = lerp(y, 385, up)
    top = eio(prog(t, T_RECS - 0.3, T_RECS + 0.5))
    x, y, s, r = lerp(x, 960, top), lerp(y, 172, top), lerp(s, 0.42, top), lerp(r, -2, top)
    return x, y, s, r

def sc_problem(C, t, A=1.0):
    # MONDAY · 09:00 title
    mt = monday_title()
    a_t = eo(prog(t, 0.15, 0.9))
    shrink = eio(prog(t, T_AND - 0.5, T_AND + 0.3))
    s = lerp(lerp(0.9, 1.0, a_t), 0.36, shrink)
    y = lerp(500, 52, shrink)
    fade_top = 1 - eio(prog(t, T_RECS - 0.2, T_RECS + 0.3))
    put(C, xf(mt, s), 960, y, A * a_t * fade_top)
    # card
    if t > T_AND - 0.4:
        x, y, sc, rot = card_pose(t)
        ul = int(round(16 * eio(prog(t, T_GOODS, T_REC - 0.05))))
        put(C, xf(card(ul, 0), sc, rot), x, y, A * eo(prog(t, T_AND - 0.4, T_AND)))
    # week strip on "By Friday"
    a_w = eo(prog(t, T_FRI - 0.1, T_FRI + 0.4)) * (1 - eio(prog(t, T_RECS - 0.3, T_RECS + 0.1)))
    if a_w > 0.01:
        put(C, week_strip(), 960, 650, A * a_w)
        # marker slides Mon -> Fri
        mx = lerp(720, 1200, eio(prog(t, T_FRI + 0.1, T_FRI + 0.9)))
        put(C, due_mark(), 1200, 640 + 17, A * a_w * eo(prog(t, T_FRI + 0.6, T_FRI + 0.9)))
        pulse = 0.5 + 0.5 * math.sin((t - T_FRI) * 9)
        d = fdraw(C)
        rr = 9 + 14 * ((t - T_FRI) * 1.3 % 1)
        aa = int(170 * (1 - ((t - T_FRI) * 1.3 % 1)) * A * a_w * prog(t, T_FRI + 0.6, T_FRI + 0.9))
        d.ellipse((*P(1200 - rr, 627 - rr), *P(1200 + rr, 627 + rr)), outline=RED + (aa,), width=2 * S)
        d.line((*P(720, 625), *P(mx, 625)), fill=(255, 140, 120, int(200 * A * a_w)), width=3 * S)
    # panels
    if t > T_RECS - 0.4:
        for i, (name, col, rows, cx) in enumerate([("Oracle E-Business Suite", RED, tuple(ORA_ROWS), 560),
                                                   ("SAP ECC", (40, 130, 240), tuple(SAP_ROWS), 1360)]):
            ap = eo(prog(t, T_RECS + 0.05 + i * 0.18, T_RECS + 0.65 + i * 0.18))
            if ap <= 0: continue
            cy = 548 + (1 - ap) * 60
            put(C, sys_panel(name, col, rows), cx, cy, A * ap)
            x0, y0 = cx - PW / 2, cy - PH / 2
            # highlight border when named
            th = T_ORA if i == 0 else T_SAP
            hl = eo(prog(t, th - 0.1, th + 0.25)) * (1 - 0.65 * eio(prog(t, th + 1.0, th + 1.8)))
            if hl > 0.01:
                fdraw(C).rounded_rectangle((*P(x0, y0), *P(x0 + PW, y0 + PH)), 16 * S, outline=col + (int(230 * hl * A),), width=3 * S)
            # status: Live -> Read-only
            ro = eio(prog(t, T_RO - 0.1, T_RO + 0.3))
            put(C, status_live(), x0 + PW - 70, y0 + 34, A * ap * (1 - ro))
            put(C, status_ro(), x0 + PW - 140, y0 + 34, A * ap * ro)
            if ro > 0.01:   # rows go grey / frozen
                fdraw(C).rectangle((*P(x0 + 2, y0 + 66), *P(x0 + PW - 2, y0 + 328)), fill=(10, 4, 8, int(110 * ro * A * ap)))
            # costs
            ac = eo(prog(t, T_PAY + 0.05 + i * 0.12, T_PAY + 0.5 + i * 0.12))
            if ac > 0.01:
                put(C, cost_strip(), cx, y0 + 330 + 45 + (1 - ac) * 12, A * ac)
                for k in range(3):     # "paying" ticks: each chip flashes in turn
                    ph = (t - T_PAY - k * 0.33) % 1.0
                    if t > T_PAY + 0.4:
                        put(C, cost_chip_pulse(), x0 + 160 + k * 172 + 78, y0 + 330 + 47, A * ac * max(0, 1 - ph * 2.2) * 0.9)
        # avatars
        aw = eo(prog(t, T_NOBODY - 0.2, T_NOBODY + 0.3))
        if aw > 0.01:
            put(C, who_label(), 960, 370, A * aw)
            for k, s_ in enumerate(AVS):
                ak = eback(prog(t, T_NOBODY - 0.1 + k * 0.08, T_NOBODY + 0.35 + k * 0.08))
                gone = 0 if s_ in ("JD", "NV") else eio(prog(t, T_STILL - 0.2 + k * 0.1, T_STILL + 0.3 + k * 0.1))
                if ak > 0:
                    put(C, xf(avatar(s_), max(0.05, ak * (1 - 0.25 * gone))), 960, 425 + k * 58, A * min(1, ak) * (1 - 0.86 * gone))

# ================================================================== SCENE 3: take a breath -> Solix CDP
L2 = TL[2]
T_BREATH_END = wte(2, 3); T_SOLIX = wt(2, 8); T_20 = wt(2, 15); T_EAA = wt(2, 18)
_SNAP = {}

def snapshot(key, fn_t, blur=22):
    if key not in _SNAP:
        C = frame(fn_t, no_caption=True, snap_mode=key)
        _SNAP[key] = C.filter(ImageFilter.GaussianBlur(blur * S))
    return _SNAP[key]

def sc_breath(C, t, A=1.0):
    a_logo = eo(prog(t, T_BREATH_END - 0.5, T_BREATH_END + 0.4))
    cdp = eio(prog(t, T_SOLIX - 0.15, T_SOLIX + 0.45))
    put(C, xf(logo(420), lerp(0.92, 1.0, a_logo)), 960, 300, A * a_logo)
    put(C, GT("Solix CDP", "x", 118, (255, 255, 255), (220, 232, 255)), 960, 445 + (1 - cdp) * 24, A * cdp)
    gline_put(C, 960, lerp(378, 528, cdp), lerp(300, 380, cdp), eo(prog(t, T_BREATH_END - 0.2, T_BREATH_END + 0.8)), A * a_logo)
    a20 = eo(prog(t, T_20 - 0.15, T_20 + 0.3))
    if a20 > 0:
        n = int(round(20 * eo(prog(t, T_20 - 0.1, T_20 + 0.55))))
        num = GT(f"{n}+", "x", 120, (120, 190, 255), (60, 140, 255))
        yrs = T("years", "b", 54)
        tot = num.width + yrs.width + 16 * S
        x0 = 960 - tot / S / 2
        put(C, num, x0, 660 + (1 - a20) * 20, A * a20, anchor="lm")
        put(C, yrs, x0 + (num.width + 16 * S) / S, 680 + (1 - a20) * 20, A * a20, anchor="lm")
    ae = eo(prog(t, T_EAA - 0.2, T_EAA + 0.3))
    put(C, T("of enterprise application archiving", "m", 30, MUTE), 960, 760 + (1 - ae) * 12, A * ae)

# ================================================================== corner logo
def corner_logo(C, t):
    a = win(t, TL[3]["start"] - 0.3, TL[6]["start"] - 0.1, 0.5, 0.4)
    put(C, logo(118), 1790, 52, a * 0.92)

# ================================================================== SCENE 4: Oracle | SAP — active archiving + application retirement
# spoken words of line 4: 0 For 1 Oracle 2 and 3 SAP 4 Solix 5 archives 6 inactive 7 data 8 from 9 live 10 systems
#                         11 and 12 retires 13 legacy 14 applications 15 for 16 good
T_O4 = wt(3, 1); T_AND1 = wt(3, 2); T_SAP4 = wt(3, 3); T_SOL4 = wt(3, 4); T_ARCH = wt(3, 5); T_INACT = wt(3, 6)
T_AND4 = wt(3, 11); T_RET = wt(3, 12); T_LEGW = wt(3, 13); T_APPS = wt(3, 14); T_GOOD = wt(3, 16)
SAPC = (40, 130, 240)
VEND = [(480, "Oracle", "E-Business Suite · PeopleSoft · JD Edwards · Siebel", RED, (236, 70, 60)),
        (1440, "SAP", "R/3 · ECC · S/4HANA", SAPC, (40, 120, 235))]
BW, LH, AH = 250, 213, 487          # box width, live/legacy box height, archive box height
BOX_Y0, LEG_Y0 = 300, 574

@functools.lru_cache(None)
def vend_title(name, col):
    L = Layer(400, 70)
    tw = L.tlen(name, "d", 50)
    x = 200 - (tw + 30) / 2
    L.ellipse(x + 8, 36, 8, fill=col + (255,))
    L.text(x + 30, 36, name, "d", 50, WHITE + (255,), "lm")
    return L.done()

@functools.lru_cache(None)
def vend_sub(txt):
    return T(txt, "m", 23, (200, 210, 235))

@functools.lru_cache(None)
def os_box(kind, state):
    """kind: live / legacy / archive; state: on / dim / off"""
    h = AH if kind == "archive" else LH
    L = Layer(BW, h)
    if kind == "live":
        L.rrect(0, 0, BW, h, 10, fill=(14, 20, 50, 245), outline=(236, 70, 60, 0), width=0)
    L.rrect(0, 0, BW, h, 10, fill=(12, 22, 60, 235) if kind != "live" else (14, 20, 50, 245),
            outline=(255, 255, 255, 70 if state != "dim" else 34), width=1.6)
    if kind == "live":
        L.text(20, 30, "Live application", "b", 17, WHITE + (255,), "lm")
        L.ellipse(25, 56, 4.5, fill=GREEN + (255,)); L.text(36, 56, "Running", "m", 14, (200, 210, 235, 255), "lm")
    elif kind == "legacy":
        cA = 255 if state == "on" else (150 if state == "off" else 110)
        L.text(20, 30, "Legacy application", "b", 17, (220, 226, 245, cA), "lm")
        L.ellipse(25, 56, 4.5, fill=(140, 150, 175, cA))
        L.text(36, 56, "Switched off" if state == "off" else "Read-only", "m", 14, (170, 180, 205, cA), "lm")
        if state == "off":
            ic_power(L, BW / 2, 130, 24, (215, 222, 245, 255), 5)
    else:
        L.rrect(20, 22, 36, 38, 3, outline=LBLUE + (255,), width=1.6)
        L.line([(23, 29), (33, 29)], LBLUE + (255,), 1.4)
        L.text(46, 30, "Solix archive", "b", 17, (200, 225, 255, 255), "lm")
    return L.done()

@functools.lru_cache(None)
def os_label(l1, l2):
    L = Layer(300, 70)
    L.tracked(150, 20, l1, "b", 25, WHITE + (255,), 2, "m")
    L.tracked(150, 54, l2, "b", 25, WHITE + (255,), 2, "m")
    return L.done()

@functools.lru_cache(None)
def retired_os():
    L = Layer(260, 36)
    ic_check(L, 16, 18, 11, (40, 130, 240, 255))
    L.text(34, 18, "Retired for good", "b", 19, WHITE + (255,), "lm")
    return L.done()

def _dash(d, x0, x1, y, a):
    x = x0
    while x < x1:
        d.line((*P(x, y), *P(min(x + 8, x1), y)), fill=(140, 170, 230, int(150 * a)), width=max(1, int(1.6 * S)))
        x += 14

def sc_archive(C, t, A=1.0):
    d = fdraw(C)
    # centre divider with gaps for the two labels
    dv = eo(prog(t, T_O4 - 0.3, T_O4 + 0.4))
    if dv > 0:
        for y0, y1 in ((100, 370), (450, 645), (725, 800)):
            yy1 = y0 + (y1 - y0) * dv
            d.line((*P(960, y0), *P(960, yy1)), fill=(255, 255, 255, int(60 * A)), width=max(1, int(1.5 * S)))
    for vi, (cx, name, sub, col, rowc) in enumerate(VEND):
        tt = T_O4 - 0.2 if vi == 0 else T_SAP4 - 0.2
        at = eo(prog(t, tt, tt + 0.4))
        if at <= 0: continue
        put(C, vend_title(name, col), cx, 133 + (1 - at) * 14, A * at)
        ts = T_AND1 - 0.1 if vi == 0 else T_SAP4 + 0.1
        put(C, vend_sub(sub), cx, 196, A * eo(prog(t, ts, ts + 0.4)))
        ab = eo(prog(t, T_SOL4 - 0.2 + vi * 0.08, T_SOL4 + 0.3 + vi * 0.08))
        if ab <= 0: continue
        lx, ax = ((108, 535), (1083, 1509))[vi]          # left edges of live/legacy and archive boxes (from reference)
        yo = (1 - ab) * 24
        # legacy state
        leg_on = eo(prog(t, T_AND4 - 0.1, T_AND4 + 0.3))
        off = t >= T_APPS + 0.05
        put(C, os_box("live", "on"), lx, BOX_Y0 + yo, A * ab, anchor="lt")
        put(C, os_box("archive", "on"), ax, BOX_Y0 + yo, A * ab, anchor="lt")
        if off:
            put(C, os_box("legacy", "off"), lx, LEG_Y0 + yo, A * ab, anchor="lt")
        else:
            put(C, os_box("legacy", "dim"), lx, LEG_Y0 + yo, A * ab * (1 - leg_on), anchor="lt")
            put(C, os_box("legacy", "on"), lx, LEG_Y0 + yo, A * ab * leg_on, anchor="lt")
        _dash(d, lx + BW + 6, ax - 6, BOX_Y0 + yo + 106, A * ab)
        _dash(d, lx + BW + 6, ax - 6, LEG_Y0 + yo + 106, A * ab)
        slot = 0
        # live rows: 3 active stay, 2 inactive (grey) move to the archive
        for i in range(7):
            ry = BOX_Y0 + yo + 86 + i * 19
            sx = lx + 18
            if i < 4:
                d.rounded_rectangle((*P(sx, ry), *P(sx + BW - 36, ry + 8)), 2 * S, fill=rowc + (int(255 * A * ab),))
                continue
            tf = T_INACT - 0.1 + (i - 4) * 0.15 + vi * 0.06
            p = eio(prog(t, tf, tf + 0.6))
            ey = BOX_Y0 + yo + 58 + slot * 21
            x = lerp(sx, ax + 18, p); y = lerp(ry, ey, p)
            c_ = lerpc((120, 128, 150), (140, 190, 245), p)
            d.rounded_rectangle((*P(x, y), *P(x + BW - 36, y + 8)), 2 * S, fill=c_ + (int(255 * A * ab),))
            slot += 1
        # archive gets one extra row of its own index line (as in the reference)
        slot = 0
        # legacy rows: all 6 move to the archive on "retires legacy"
        for i in range(6):
            ry = LEG_Y0 + yo + 86 + i * 19
            sx = lx + 18
            tf = T_RET - 0.05 + i * 0.1 + vi * 0.06
            p = eio(prog(t, tf, tf + 0.55))
            ey = BOX_Y0 + yo + 144 + slot * 21
            x = lerp(sx, ax + 18, p); y = lerp(ry, ey, p)
            base = lerpc((40, 48, 80), rowc, 0.35 + 0.65 * leg_on)
            c_ = lerpc(base, (140, 190, 245), p)
            if off and p >= 1 or p > 0:
                pass
            if p <= 0 and off: continue
            d.rounded_rectangle((*P(x, y), *P(x + BW - 36, y + 8)), 2 * S, fill=c_ + (int(255 * A * ab * (0.55 + 0.45 * max(leg_on, p))),))
            slot += 1
        ag = eback(prog(t, T_GOOD - 0.1, T_GOOD + 0.3), 1.5)
        if ag > 0:
            put(C, xf(retired_os(), max(0.05, min(1.1, ag))), lx + 125, LEG_Y0 + LH + 30, A * min(1, ag))
    put(C, os_label("ACTIVE", "ARCHIVING"), 960, 413, A * eo(prog(t, T_ARCH - 0.1, T_ARCH + 0.3)))
    put(C, os_label("APPLICATION", "RETIREMENT"), 960, 688, A * eo(prog(t, T_AND4 - 0.1, T_AND4 + 0.3)))

# ================================================================== SCENE 5: policy -> searchable archive
T_MOVES = wt(4, 1); T_POL = wt(4, 4); T_SEARCH = wt(4, 6); T_FOR = wt(4, 8); T_LAW = wt(4, 13); T_YOUR = wt(4, 15)
T_30 = wt(4, 18); T_60 = wt(4, 20); T_SMALL = wt(4, 21)
SRC = [("Oracle Applications", RED), ("SAP", (40, 130, 240)), ("IBM Mainframe", (150, 160, 190)), ("Every other application", (150, 160, 190))]
SRC_Y = [400, 490, 580, 670]
POL = (1000, 535)
ARX0, ARY0, ARW, ARH = 1160, 300, 620, 480

@functools.lru_cache(None)
def src_row(name, col):
    L = Layer(420, 52)
    L.rrect(4, 6, 44, 46, 9, fill=col + (60,), outline=col + (255,), width=1.6)
    ic_db(L, 24, 26, 26, col + (255,))
    L.text(60, 26, name, "b", 21, WHITE + (255,), "lm")
    return L.done()

@functools.lru_cache(None)
def policy_node():
    L = Layer(160, 100)
    L.rrect(0, 0, 160, 100, 14, fill=(26, 40, 100, 248), outline=(130, 180, 255, 220), width=2)
    L.text(80, 30, "Policy", "b", 22, WHITE + (255,), "mm")
    L.text(80, 58, "Closed fiscal", "m", 14, MUTE + (255,), "mm"); L.text(80, 77, "years", "m", 14, MUTE + (255,), "mm")
    return shadowed(L.done(), 12, 6, 0.5)

AR_RES = [("AP_INVOICES_ALL · INV-21-0614", "14 Jun 2021", RED), ("RBKP · 5105004417", "22 Jul 2021", (40, 130, 240)),
          ("VSAM · AP-HIST-2021-0932", "3 Sep 2021", (150, 160, 190)), ("AP_INVOICES_ALL · INV-21-1103", "3 Nov 2021", RED)]
AR_BTN = ["Retention", "Legal hold", "Purge when due"]

@functools.lru_cache(None)
def archive_panel():
    L = Layer(ARW, ARH)
    L.rrect(0, 0, ARW, ARH, 16, fill=(14, 24, 66, 242), outline=(255, 255, 255, 44), width=1.5)
    L.rrect(26, 26, 46, 48, 4, outline=LBLUE + (255,), width=2); L.line([(30, 35), (42, 35)], LBLUE + (255,), 1.6)
    L.text(58, 37, "Solix archive", "b", 25, WHITE + (255,), "lm")
    L.text(28, 70, "Governed Preservation Zone", "m", 15, MUTE + (255,), "lm")
    return shadowed(L.done(), 18, 12, 0.55)

@functools.lru_cache(None)
def ar_search(active):
    L = Layer(ARW - 48, 46)
    if active:
        L.rrect(0, 0, ARW - 48, 46, 9, fill=(255, 255, 255, 255))
        ic_search(L, 24, 23, 20, (90, 100, 125, 255))
    else:
        L.rrect(0, 0, ARW - 48, 46, 9, fill=(255, 255, 255, 18), outline=(255, 255, 255, 30), width=1.2)
        ic_search(L, 24, 23, 20, (140, 150, 180, 255))
        L.text(44, 23, "Searchable", "m", 16, (140, 150, 180, 255), "lm")
    return L.done()

@functools.lru_cache(None)
def ar_row(i):
    s, dte, col = AR_RES[i]
    L = Layer(ARW - 48, 34)
    L.ellipse(10, 17, 4.5, fill=col + (255,))
    L.text(26, 17, s, "mono", 14, (220, 226, 245, 255), "lm")
    L.text(ARW - 60, 17, dte, "m", 14, MUTE + (255,), "rm")
    L.line([(0, 33), (ARW - 48, 33)], (255, 255, 255, 16), 1)
    return L.done()

@functools.lru_cache(None)
def ar_btn(i, on):
    s = AR_BTN[i]
    L = Layer(176, 40)
    if on:
        L.rrect(0, 0, 176, 40, 8, fill=(255, 255, 255, 255))
        L.text(88, 20, s, "b", 15, INK + (255,), "mm")
    else:
        L.rrect(0, 0, 176, 40, 8, outline=(255, 255, 255, 70), width=1.4)
        L.text(88, 20, s, "s", 15, MUTE + (255,), "mm")
    return L.done()

def bez(p0, p1, p2, p3, u):
    a = (1 - u) ** 3; b = 3 * (1 - u) ** 2 * u; c = 3 * (1 - u) * u * u; d = u ** 3
    return (a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1])

def sc_policy(C, t, A=1.0):
    t0 = TL[4]["start"]
    d = fdraw(C)
    for i, (name, col) in enumerate(SRC):
        a = eo(prog(t, t0 - 0.2 + i * 0.12, t0 + 0.3 + i * 0.12))
        put(C, src_row(name, col), 190, SRC_Y[i], A * a, anchor="lm")
        # curve to policy node
        p0, p3 = (650, SRC_Y[i]), (POL[0] - 80, POL[1])
        p1, p2 = (800, SRC_Y[i]), (820, POL[1])
        dr = eio(prog(t, T_MOVES - 0.2 + i * 0.1, T_POL + 0.1 + i * 0.1))
        if dr > 0:
            n = 40
            pts = [P(*bez(p0, p1, p2, p3, dr * k / n)) for k in range(n + 1)]
            d.line(pts, fill=col + (int(150 * A),), width=2 * S)
            if t > T_POL:
                for k in range(3):
                    u = ((t - T_POL) * 0.55 + k / 3 + i * 0.11) % 1
                    x, y = bez(p0, p1, p2, p3, u)
                    d.ellipse((*P(x - 4, y - 4), *P(x + 4, y + 4)), fill=col + (int(230 * A),))
    ap = eback(prog(t, T_POL - 0.15, T_POL + 0.3))
    if ap > 0:
        put(C, xf(policy_node(), max(0.05, ap)), POL[0], POL[1], A * min(1, ap))
        cl = eo(prog(t, T_POL + 0.1, T_POL + 0.5))
        d.line((*P(POL[0] + 80, POL[1]), *P(POL[0] + 80 + (ARX0 - POL[0] - 80) * cl, POL[1])), fill=(130, 180, 255, int(170 * A)), width=2 * S)
        if t > T_POL + 0.5:
            for k in range(2):
                u = ((t - T_POL) * 0.9 + k / 2) % 1
                x = POL[0] + 80 + (ARX0 - POL[0] - 80) * u
                d.ellipse((*P(x - 4, POL[1] - 4), *P(x + 4, POL[1] + 4)), fill=(170, 210, 255, int(230 * A)))
    aa = eo(prog(t, t0 + 0.1, t0 + 0.6))
    if aa > 0:
        put(C, archive_panel(), ARX0 + ARW / 2, ARY0 + ARH / 2 + (1 - aa) * 20, A * aa)
        sx, sy = ARX0 + 24, ARY0 + 100
        act = eo(prog(t, T_SEARCH - 0.2, T_SEARCH + 0.1))
        put(C, ar_search(False), sx, sy + 23, A * aa * (1 - act), anchor="lm")
        if act > 0:
            put(C, ar_search(True), sx, sy + 23, A * aa * act, anchor="lm")
            q = "invoices FY 2021-22"
            n = int(len(q) * prog(t, T_SEARCH, T_SEARCH + 0.9))
            if n > 0: put(C, T(q[:n], "m", 17, INK), sx + 44, sy + 23, A * act, anchor="lm")
            if (t * 2) % 1 < 0.6 and n < len(q) + 1 and t < T_FOR + 1.2:
                tx = sx + 44 + (F("m", 17).getlength(q[:n]) / S if n else 0) + 2
                d.line((*P(tx, sy + 12), *P(tx, sy + 34)), fill=INK + (int(255 * A * act),), width=S * 2)
        for i in range(4):
            ar = eo(prog(t, T_FOR + i * 0.22, T_FOR + 0.35 + i * 0.22))
            put(C, ar_row(i), sx, sy + 82 + i * 38 + (1 - ar) * 10, A * ar, anchor="lm")
        for i in range(3):
            on = eio(prog(t, T_LAW - 0.1 + i * 0.22, T_LAW + 0.15 + i * 0.22))
            bx = sx + 98 + i * 190 - 10
            put(C, ar_btn(i, False), bx, ARY0 + ARH - 50, A * aa * (1 - on))
            put(C, ar_btn(i, True), bx, ARY0 + ARH - 50, A * aa * on)

# ---- databases get 30-60% smaller
@functools.lru_cache(None)
def cylinder(hq):
    h = hq * 4
    w, ry = 230, 34
    L = Layer(w + 10, h + 2 * ry + 10)
    cx, top, bot = (w + 10) / 2, ry + 5, ry + 5 + h
    body_col = (34, 96, 210, 255)
    L.rrect(cx - w / 2, top, cx + w / 2, bot, 0, fill=body_col)
    L.ellipse(cx, bot, w / 2, ry, fill=(26, 74, 176, 255))
    L.rrect(cx - w / 2, top, cx + w / 2, bot, 0, fill=body_col)
    for k in (1, 2):
        y = top + h * k / 3
        if h > 60: L.arc(cx, y, w / 2, 0, 180, (22, 64, 160, 230), 3, ry)
    L.ellipse(cx, top, w / 2, ry, fill=(96, 160, 255, 255), outline=(150, 200, 255, 255), width=2)
    return L.done()

@functools.lru_cache(None)
def cylinder_ghost(hq):
    h = hq * 4; w, ry = 230, 34
    L = Layer(w + 10, h + 2 * ry + 10)
    cx, top, bot = (w + 10) / 2, ry + 5, ry + 5 + h
    col = (150, 190, 255, 90)
    L.ellipse(cx, top, w / 2, ry, outline=col, width=2)
    L.line([(cx - w / 2, top), (cx - w / 2, bot)], col, 2); L.line([(cx + w / 2, top), (cx + w / 2, bot)], col, 2)
    L.arc(cx, bot, w / 2, 0, 180, col, 2, ry)
    return L.done()

def sc_db(C, t, A=1.0):
    t0 = T_YOUR - 0.25
    a = eo(prog(t, t0, t0 + 0.5))
    BASE = 690
    h0, h1 = 300, 140
    sh = eio(prog(t, T_60 - 0.1, T_SMALL + 0.5))
    hq = int(round(lerp(h0, h1, sh) / 4))
    cyl = cylinder(hq)
    put(C, cylinder_ghost(h0 // 4), 560, BASE + 39 - cylinder_ghost(h0 // 4).height / S / 2, A * a * sh * 0.9)
    put(C, cyl, 560, BASE + 39 - cyl.height / S / 2, A * a)
    put(C, T("Your databases", "s", 22, MUTE), 560, BASE + 90, A * a)
    a30 = eo(prog(t, T_30 - 0.15, T_30 + 0.2))
    if a30 > 0:
        if t < T_60 - 0.05:
            s = str(int(round(30 * eo(prog(t, T_30 - 0.1, T_30 + 0.5)))))
        else:
            s = "30–%d%%" % int(round(lerp(30, 60, eo(prog(t, T_60 - 0.05, T_60 + 0.45)))))
        put(C, GT(s, "x", 190, (255, 255, 255), (150, 200, 255)), 790, 470, A * a30, anchor="lm")
    asm = eo(prog(t, T_SMALL - 0.15, T_SMALL + 0.3))
    put(C, T("smaller", "x", 74, LBLUE), 800 + (1 - asm) * 20, 620, A * asm, anchor="lm")

# ================================================================== SCENE 6: Data Sense
T_DS = wt(5, 1); T_THOSE = wt(5, 4); T_TO = wt(5, 7); T_INV = wt(5, 11); T_GR = wt(5, 12); T_PAYM = wt(5, 14)
T_DARK = wt(5, 15); T_READ = wt(5, 17)
DS_COLS = [(500, "Oracle E-Business Suite", RED, ["AP_INVOICES_ALL", "RCV_TRANSACTIONS", "AP_CHECKS_ALL"]),
           (1420, "SAP ECC", (40, 130, 240), ["RBKP", "EKBE", "BSEG"])]
TERMS = ["Invoice", "Goods receipt", "Payment"]

def ds_nodes(cx): return [(cx, 400), (cx - 200, 590), (cx + 200, 590)]

@functools.lru_cache(None)
def chip(s):
    f = FF("mono", round(17 * S * 2)); w = f.getlength(s) / (S * 2) + 36
    L = Layer(w, 46)
    L.rrect(0, 0, w, 46, 8, fill=(14, 22, 58, 245), outline=(255, 255, 255, 70), width=1.4)
    L.text(w / 2, 23, s, "mono", 17, (220, 226, 245, 255), "mm")
    return L.done()

@functools.lru_cache(None)
def term_pill(s):
    w = Layer(1, 1).tlen(s, "b", 24) + 48
    L = Layer(w, 54)
    L.rrect(0, 0, w, 54, 12, fill=(255, 255, 255, 255))
    L.text(w / 2, 27, s, "b", 24, INK + (255,), "mm")
    return shadowed(L.done(), 10, 6, 0.45)

@functools.lru_cache(None)
def ds_head(name, col):
    L = Layer(460, 36)
    tw = L.tlen(name, "b", 20)
    x = 230 - (tw + 18) / 2
    L.ellipse(x + 5, 18, 5, fill=col + (255,)); L.text(x + 18, 18, name, "b", 20, WHITE + (255,), "lm")
    return L.done()

def sc_datasense(C, t, A=1.0):
    t0 = TL[5]["start"]
    d = fdraw(C)
    at = eo(prog(t, T_DS - 0.25, T_DS + 0.25))
    put(C, T("Data Sense", "x", 64), 960, 130 + (1 - at) * 16, A * at)
    dv = eo(prog(t, t0, t0 + 0.6))
    d.line((*P(960, 220), *P(960, 220 + 560 * dv)), fill=(255, 255, 255, int(36 * A)), width=S)
    for ci, (cx, name, col, tabs) in enumerate(DS_COLS):
        put(C, ds_head(name, col), cx, 250, A * eo(prog(t, t0 + 0.1 + ci * 0.15, t0 + 0.5 + ci * 0.15)))
        N = ds_nodes(cx)
        # triangle edges
        for (i, j, te) in [(0, 1, T_GR), (0, 2, T_PAYM), (1, 2, T_PAYM + 0.25)]:
            e = eio(prog(t, te - 0.1, te + 0.35))
            if e > 0:
                (x0, y0), (x1, y1) = N[i], N[j]
                d.line((*P(x0, y0), *P(lerp(x0, x1, e), lerp(y0, y1, e))), fill=(150, 190, 255, int(150 * A)), width=2 * S)
        for k in range(3):
            x, y = N[k]
            ac = eo(prog(t, T_THOSE - 0.2 + (ci * 3 + k) * 0.09, T_THOSE + 0.2 + (ci * 3 + k) * 0.09))
            mp = eio(prog(t, T_TO - 0.1 + (ci * 3 + k) * 0.1, T_TO + 0.35 + (ci * 3 + k) * 0.1))
            put(C, chip(tabs[k]), x, y, A * ac * (1 - mp))
            if mp > 0:
                tk = [T_INV, T_GR, T_PAYM][k]
                bump = math.sin(math.pi * prog(t, tk - 0.05, tk + 0.4)) * 0.09
                put(C, xf(term_pill(TERMS[k]), lerp(0.8, 1.0, mp) + bump), x, y, A * mp)
                put(C, T(tabs[k], "mono", 12, (130, 140, 175)), x, y + 46, A * mp * 0.9)
    a1 = eo(prog(t, T_DARK - 0.15, T_DARK + 0.25)); a2 = eo(prog(t, T_READ - 0.2, T_READ + 0.25))
    if a1 > 0:
        e1 = T("Dark data", "b", 36, (140, 150, 180)); ar = T("→", "b", 36, (140, 150, 180)); e3 = T("readable", "x", 38, LBLUE)
        tot = (e1.width + ar.width + e3.width) / S + 40
        x = 960 - tot / 2
        put(C, e1, x, 780, A * a1, anchor="lm"); x += e1.width / S + 20
        put(C, ar, x, 780, A * a1, anchor="lm"); x += ar.width / S + 20
        put(C, glow(e3, 10, 0.8) if a2 > 0 else e3, x + (e3.width / S) / 2, 780, A * a2)

# ================================================================== SCENE 7: Data Ask (client screen recording)
DA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "da_full")      # RGBA frames decoded from DataAsk_Screen_1080p_alpha_1.webm
DA_N = 530
T_WAIT = TL[6]["start"]; T_JUST7 = wt(6, 4); T_TYPE1 = TL[7]["start"] - 0.45
T_JUSTASK = wt(7, 0); T_ASKW = wt(7, 1); T_EVERY = wt(7, 2); T_SRC = wt(7, 6); T_PERM = wt(7, 11); T_AUD = wt(7, 13)
T9_ = TL[8]["start"]
# (timeline time, recording time): window in, typing, send, answer, tables, sources, permission, audit, hold
DA_MAP = [(T_WAIT - 0.35, 0.0), (T_WAIT + 0.4, 0.75), (T_JUST7, 1.0), (T_TYPE1, 7.6), (T_JUSTASK - 0.05, 7.7),
          (T_ASKW + 0.1, 8.6), (T_EVERY + 0.5, 9.6), (T_SRC, 10.0), (T_PERM - 0.1, 11.8), (T_AUD - 0.1, 12.95),
          (T9_ + 0.5, 12.95 + (T9_ + 0.6 - T_AUD))]

def da_time(t):
    xs = [p[0] for p in DA_MAP]; ys = [p[1] for p in DA_MAP]
    return float(np.interp(t, xs, ys))

@functools.lru_cache(maxsize=6)
def da_frame(i):
    im = Image.open(os.path.join(DA_DIR, "%04d.png" % (i + 1))).convert("RGBA")
    return im.resize((FW, FH), Image.LANCZOS)

PIN = (1772, 128, 0.32, 6)

def sc_ask(C, t, A=1.0, show_pin=True):
    i = int(round(da_time(t) * 30))
    i = max(0, min(DA_N - 1, i))
    el = da_frame(i)
    C.paste(el, (0, 0), el) if A >= 0.999 else put(C, el, 960, 540, A)
    if show_pin:
        ap = eo(prog(t, T_WAIT + 0.15, T_WAIT + 0.6))
        x, y, sc, r = PIN
        put(C, xf(card(16, 0), sc * lerp(1.25, 1.0, ap), lerp(-6, r, ap)), x, y - (1 - ap) * 40, A * ap)

# ================================================================== SCENE 8: answered -> AI-activated data
T9 = TL[8]["start"]; T_THATS = wt(8, 0); T_IT = wt(8, 1); T_DEAD = wt(8, 6); T_ANYM = wt(8, 8)
T_ITS = wt(8, 9); T_AI = wt(8, 10); T_DATA = wt(8, 11)

@functools.lru_cache(None)
def sent_label():
    L = Layer(330, 36)
    ic_check(L, 18, 18, 12, (40, 130, 240, 255))
    L.text(38, 18, "Sent to auditors · Monday", "b", 19, WHITE + (255,), "lm")
    return L.done()

@functools.lru_cache(None)
def strike_text():
    return T("Locked away", "x", 120, (150, 160, 190))

SPARK = [(random.Random(k).uniform(0, 6.283), random.Random(k + 99).uniform(120, 420), random.Random(k + 7).choice([GOLD, LBLUE, WHITE]))
         for k in range(34)]

def sparkle(C, t, t0, cx, cy, A=1.0):
    p = prog(t, t0, t0 + 1.3)
    if p <= 0 or p >= 1: return
    d = fdraw(C)
    for ang, dist, col in SPARK:
        r = 260 + eo(p) * dist
        x, y = cx + math.cos(ang) * r * 1.4, cy + math.sin(ang) * r * 0.6
        s = 4 * (1 - p) + 1
        d.ellipse((*P(x - s, y - s), *P(x + s, y + s)), fill=col + (int(230 * (1 - p) * A),))

def sc_answer(C, t, A=1.0):
    # blurred Data Ask behind (fades when "dead weight" arrives)
    out = eio(prog(t, T_DEAD - 0.35, T_DEAD + 0.05))
    bl = snapshot("ask", T9 - 0.02)
    a_bl = A * (1 - out)
    if a_bl > 0.003:
        C.paste(Image.blend(C, bl, min(1.0, a_bl)) if a_bl < 0.999 else bl)
        fdraw(C).rectangle((0, 0, FW, FH), fill=(4, 8, 24, int(110 * a_bl)))
    # card flies from the pinned corner to centre, ticks, stamp
    m = eio(prog(t, T9 - 0.15, T9 + 0.55))
    x0, y0, s0, r0 = PIN
    x, y, sc, rot = lerp(x0, 960, m), lerp(y0, 445, m), lerp(s0, 1.0, m), lerp(r0, -3, m)
    checks = (1 if t > T_THATS + 0.05 else 0) + (1 if t > T_THATS + 0.32 else 0)
    ac = A * (1 - out)
    put(C, xf(card(16, checks), sc, rot), x, y, ac)
    ts = T_IT + 0.02
    st = prog(t, ts, ts + 0.18)
    if st > 0:
        sel = xf(stamp_answered(), lerp(1.8, 1.0, eo(st)))
        sh = math.sin((t - ts) * 60) * 4 * (1 - prog(t, ts + 0.18, ts + 0.45)) if t > ts + 0.18 else 0
        put(C, sel, 1065 + sh, 505, ac * eo(st) * 0.94)
    put(C, sent_label(), 960, 650, ac * eo(prog(t, ts + 0.35, ts + 0.7)))
    # Dead weight -> AI-activated data.
    ad = eo(prog(t, T_DEAD - 0.2, T_DEAD + 0.25))
    if ad > 0:
        up = eio(prog(t, T_ITS - 0.15, T_ITS + 0.4))
        dw = strike_text()
        dy = lerp(480, 395, up); ds = lerp(1.0, 0.55, up)
        dwx = xf(dw, ds) if ds < 0.999 else dw
        put(C, dwx, 960, dy + (1 - ad) * 20, A * ad * lerp(1, 0.55, up))
        sp = eio(prog(t, T_ANYM - 0.1, T_ANYM + 0.35))
        if sp > 0:
            wpx = dwx.width / S - 12
            fdraw(C).rectangle((*P(960 - wpx / 2, dy + 2 - 4 * ds), *P(960 - wpx / 2 + wpx * sp, dy + 2 + 4 * ds)),
                               fill=(210, 216, 235, int(240 * A * ad * lerp(1, 0.55, up))))
        a1 = eo(prog(t, T_AI - 0.12, T_AI + 0.3)); a2 = eo(prog(t, T_DATA - 0.12, T_DATA + 0.3))
        if a1 > 0:
            e1 = T("AI-activated", "x", 150); e2 = GT("data.", "x", 150, (120, 190, 255), (60, 140, 255))
            gap = 34
            tot = (e1.width + e2.width) / S + gap
            x = 960 - tot / 2
            put(C, e1, x, 585 + (1 - a1) * 26, A * a1, anchor="lm")
            put(C, e2, x + e1.width / S + gap, 585 + (1 - a2) * 26, A * a2, anchor="lm")

# ================================================================== SCENE 9: end card (hero)
from PIL import ImageChops

@functools.lru_cache(None)
def rays_img():
    """soft light beams, built at 1x and upscaled per frame"""
    n = 1500
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
    ang = np.arctan2(yy, xx)
    r = np.sqrt(xx * xx + yy * yy) / (n / 2)
    beams = (0.5 + 0.5 * np.cos(ang * 9)) ** 6 * 0.7 + (0.5 + 0.5 * np.cos(ang * 5 + 1.3)) ** 10 * 0.5
    fall = np.clip(1 - r, 0, 1) ** 1.8
    a = np.clip(beams * fall * 120, 0, 255).astype(np.uint8)
    im = np.zeros((n, n, 4), np.uint8)
    im[..., 0], im[..., 1], im[..., 2], im[..., 3] = 120, 170, 255, a
    return Image.fromarray(im, "RGBA").filter(ImageFilter.GaussianBlur(6))

@functools.lru_cache(None)
def halo_img(rad=420):
    n = rad * 2
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - rad
    r = np.sqrt(xx * xx + yy * yy) / rad
    a = (np.exp(-r * r * 3.2) * 200).astype(np.uint8)
    im = np.zeros((n, n, 4), np.uint8)
    im[..., 0], im[..., 1], im[..., 2], im[..., 3] = 70, 130, 255, a
    return Image.fromarray(im, "RGBA").resize((n * S, n * S), Image.BICUBIC)

@functools.lru_cache(None)
def orbit_img(rx, ry, width=2.2):
    """elliptical ring coloured red -> blue around its circumference"""
    L = Layer(rx * 2 + 20, ry * 2 + 20, k=1)
    n = 240
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1.4) / n
        u = 0.5 + 0.5 * math.cos(a0)
        col = lerpc(RED, BLUE, u)
        fade = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(a0))   # front half brighter
        L.line([(rx + 10 + rx * math.cos(a0), ry + 10 + ry * math.sin(a0)), (rx + 10 + rx * math.cos(a1), ry + 10 + ry * math.sin(a1))],
               col + (int(200 * fade),), width)
    return L.done().filter(ImageFilter.GaussianBlur(0.6 * S))

@functools.lru_cache(None)
def end_logo():
    return logo(470)

@functools.lru_cache(None)
def shine_band(w, h):
    """diagonal white band (L mode) twice as wide as the logo, for a light sweep"""
    W2 = w * 3
    xs = np.arange(W2)[None, :].astype(np.float32) + np.arange(h)[:, None] * 0.45
    c = W2 / 2
    a = np.exp(-((xs - c) / (w * 0.07)) ** 2) * 255
    return Image.fromarray(a.astype(np.uint8), "L")

def logo_with_shine(p):
    el = end_logo()
    if p <= 0 or p >= 1: return el
    band = shine_band(el.width, el.height)
    off = int((1 - p) * el.width * 2)
    crop = band.crop((off, 0, off + el.width, el.height))
    m = ImageChops.multiply(crop, el.getchannel("A"))
    out = el.copy()
    white = Image.new("RGBA", el.size, (255, 255, 255, 255)); white.putalpha(m)
    out.alpha_composite(white)
    return out

TAG_WORDS = [("Solix", 0), ("CDP.", 0), ("Built", 1), ("for", 1), ("enterprise", 1), ("applications.", 1)]

@functools.lru_cache(None)
def tag_word(w, blue):
    if blue:
        m = TB(w, "x", 56).getchannel("A")
        arr = np.zeros((m.height, m.width, 4), np.uint8)
        xs = np.linspace(0, 1, m.width)[None, :, None]
        arr[..., :3] = (np.array((140, 200, 255)) * (1 - xs) + np.array((70, 150, 255)) * xs).astype(np.uint8)
        arr[..., 3] = np.array(m)
        return Image.fromarray(arr, "RGBA")
    return TB(w, "x", 56)

@functools.lru_cache(None)
def tag_layout():
    sp = F("x", 56).getlength(" ") / S
    ws = [tag_word(w, b) for w, b in TAG_WORDS]
    widths = [(e.width - 8) / S for e in ws]
    tot = sum(widths) + sp * (len(ws) - 1) + 10
    xs, x = [], 960 - tot / 2
    for i, wd in enumerate(widths):
        xs.append(x); x += wd + sp + (10 if i == 1 else 0)
    return ws, xs

@functools.lru_cache(None)
def sys_chip(name, col, big=True):
    size = 25 if big else 19
    tw = Layer(1, 1).tlen(name, "b" if big else "s", size)
    pad = 26 if big else 20
    dot = 16 if col else 0
    w, h = tw + pad * 2 + dot, (56 if big else 44)
    L = Layer(w, h)
    L.rrect(0, 0, w, h, h / 2, fill=(255, 255, 255, 26 if big else 14), outline=(255, 255, 255, 90 if big else 50), width=1.4)
    x = pad
    if col:
        L.ellipse(x + 6, h / 2, 6.5, fill=col + (255,)); x += dot
    L.text(x, h / 2, name, "b" if big else "s", size, (WHITE if big else (200, 212, 240)) + (255,), "lm")
    return L.done()

@functools.lru_cache(None)
def cta_base():
    w, h = 470, 78
    L = Layer(w, h)
    arr_w = int(w * L.m)
    grad = np.zeros((int(h * L.m), arr_w, 4), np.uint8)
    xs = np.linspace(0, 1, arr_w)[None, :]
    for c in range(3):
        grad[..., c] = (np.array(RED)[c] * (1 - xs) + np.array((40, 120, 250))[c] * xs).astype(np.uint8)
    mask = Image.new("L", (arr_w, int(h * L.m)), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, arr_w - 1, int(h * L.m) - 1), int(h / 2 * L.m), fill=255)
    grad[..., 3] = np.array(mask)
    L.im.alpha_composite(Image.fromarray(grad, "RGBA"))
    L.text(w / 2 - 18, h / 2, "Talk to us at the booth", "b", 27, WHITE + (255,), "mm")
    return L.done()

@functools.lru_cache(None)
def cta_arrow():
    return TB("→", "b", 30)

def cta_frame(t, t0):
    el = cta_base().copy()
    ph = ((t - t0) % 2.6) / 1.1
    if ph < 1:
        band = shine_band(el.width, el.height)
        off = int((1 - ph) * el.width * 2)
        m = ImageChops.multiply(band.crop((off, 0, off + el.width, el.height)), el.getchannel("A"))
        m = m.point(lambda v: int(v * 0.55))
        white = Image.new("RGBA", el.size, (255, 255, 255, 255)); white.putalpha(m)
        el.alpha_composite(white)
    return el

END_SP = [(random.Random(500 + k).uniform(120, 1800), random.Random(900 + k).uniform(60, 1020),
           random.Random(1300 + k).uniform(0, 6.28), random.Random(1700 + k).choice([2, 2.5, 3, 4]),
           random.Random(2100 + k).choice([LBLUE, WHITE, (255, 120, 100), GOLD])) for k in range(70)]
BURST = [(random.Random(3000 + k).uniform(0, 6.283), random.Random(3400 + k).uniform(200, 700),
          random.Random(3800 + k).choice([LBLUE, WHITE, (255, 120, 100), GOLD]), random.Random(4200 + k).uniform(2, 5)) for k in range(60)]

@functools.lru_cache(None)
def end_logo_big():
    return logo(1100)

@functools.lru_cache(None)
def end_tag_word(w, blue):
    if blue:
        m = TB(w, "x", 64).getchannel("A")
        arr = np.zeros((m.height, m.width, 4), np.uint8)
        xs = np.linspace(0, 1, m.width)[None, :, None]
        arr[..., :3] = (np.array((140, 200, 255)) * (1 - xs) + np.array((90, 165, 255)) * xs).astype(np.uint8)
        arr[..., 3] = np.array(m)
        return Image.fromarray(arr, "RGBA")
    return TB(w, "x", 64)

@functools.lru_cache(None)
def cta_red():
    w, h = 556, 84
    L = Layer(w, h)
    L.rrect(0, 0, w, h, 10, fill=(236, 40, 30, 255))
    L.text(w / 2, h / 2, "Talk to us at the booth →", "b", 33, WHITE + (255,), "mm")
    return shadowed(L.done(), 22, 6, 0.55)

@functools.lru_cache(None)
def gline_glow(width):
    return glow(gline(width, 5), 10, 1.2)

def sc_end(C, t, A=1.0):
    r = t - ENDCARD
    LY = 420
    put(C, halo_img(), 960, LY, A * eo(prog(r, 0.0, 0.8)) * 0.8)
    el = end_logo_big()
    lh = el.height / S
    top_f, bot_f = LY - lh / 2 - 14, 582
    mid = (top_f + bot_f) / 2
    # 1) a glowing line draws across the centre
    dl = eio(prog(r, 0.15, 0.6))
    # 2) it splits: top and bottom lines open and reveal the logo between them
    op = eio(prog(r, 0.65, 1.35))
    top = lerp(mid, top_f, op); bot = lerp(mid, bot_f, op)
    if op > 0:
        crop_t = max(0, int((top - (LY - lh / 2)) * S)); crop_b = min(el.height, int((bot - (LY - lh / 2)) * S))
        if crop_b > crop_t:
            part = el.crop((0, crop_t, el.width, crop_b))
            put(C, part, 960, (LY - lh / 2) + crop_t / S, A, anchor="mt") if False else None
            C.paste(part, (int(960 * S - el.width / 2), int(((LY - lh / 2)) * S + crop_t)), part) if A >= 0.999 else \
                put(C, part, 960 - el.width / S / 2, (LY - lh / 2) + crop_t / S, A, anchor="lt")
    top_a = 1 - eo(prog(r, 1.5, 1.9))
    if dl > 0:
        gline_put(C, 960, bot, 1240, dl, A, thick=5)
        if op > 0 and top_a > 0:
            gline_put(C, 960, top, 1240, dl, A * top_a, thick=5)
    # 3) tagline types in word by word
    words = [("Solix", 0), ("CDP.", 0), ("Built", 1), ("for", 1), ("enterprise", 1), ("applications.", 1)]
    els = [end_tag_word(w, b) for w, b in words]
    sp = F("x", 64).getlength(" ") / S
    tot = sum((e.width - 8) / S for e in els) + sp * (len(els) - 1) + 8
    x = 960 - tot / 2
    for i, e in enumerate(els):
        tw = 1.6 + i * 0.12
        a = eo(prog(r, tw, tw + 0.3))
        if a > 0: put(C, e, x, 655 + (1 - a) * 12, A * a, anchor="lm")
        x += (e.width - 8) / S + sp + (8 if i == 1 else 0)
    # 4) call to action
    ac = eback(prog(r, 2.55, 2.95), 1.4)
    if ac > 0:
        put(C, xf(cta_red(), max(0.05, min(1.08, 0.7 + 0.3 * ac))), 960, 790, A * min(1, ac))

# ================================================================== frame assembly
SC_PROBLEM_END = T3 + 0.7
SCENES = [
    (sc_problem, -1, SC_PROBLEM_END, 0.0, 0.7),
    (sc_breath, T3 + 0.2, TL[3]["start"] - 0.05, 0.4, 0.45),
    (sc_archive, TL[3]["start"] - 0.25, TL[4]["start"] - 0.05, 0.4, 0.4),
    (sc_policy, TL[4]["start"] - 0.25, T_YOUR - 0.05, 0.4, 0.4),
    (sc_db, T_YOUR - 0.3, TL[5]["start"] - 0.05, 0.35, 0.4),
    (sc_datasense, TL[5]["start"] - 0.25, TL[6]["start"] + 0.1, 0.4, 0.45),
    (sc_ask, TL[6]["start"] - 0.4, T9 + 0.01, 0.01, 0.01),
    (sc_answer, T9, ENDCARD + 0.1, 0.01, 0.55),
    (sc_end, ENDCARD - 0.1, TOTAL + 1, 0.4, 0.01),
]

def frame(t, no_caption=False, snap_mode=None):
    C = background(t)
    if snap_mode == "ask":
        sc_ask(C, t, 1.0, show_pin=False)
        return C
    if snap_mode == "problem":
        sc_problem(C, t, 1.0)
        return C
    # blurred problem snapshot during the breath
    if T3 - 0.01 <= t <= T3 + 2.6:
        bl = snapshot("problem", T3 - 0.02)
        a = 1 - eio(prog(t, T3 + 0.2, T3 + 2.6))
        # snapshot carries the red background; fade it over the (changing) live background
        C = Image.blend(C, bl, a * 0.9)
    for fn, a, b, fi, fo in SCENES:
        if a <= t <= b:
            A = win(t, a, b, fi, fo) if fi > 0.02 or fo > 0.02 else 1.0
            if fn is sc_problem:
                A = 1 - eio(prog(t, T3 - 0.02, T3 + 0.4))
            if fn is sc_ask:
                A = 1.0
            fn(C, t, A)
    corner_logo(C, t)
    if not no_caption:
        captions(C, t)
    # head / tail fades
    fade = min(eio(prog(t, 0, 0.5)), 1 - eio(prog(t, TOTAL - 1.0, TOTAL)))
    if fade < 0.999:
        C = Image.blend(Image.new("RGB", C.size, (0, 0, 0)), C, fade)
    return C


def main():
    if sys.argv[1] == "still":
        t = float(sys.argv[2]); im = frame(t)
        if len(sys.argv) > 4: im = im.resize((FW // 2, FH // 2), Image.LANCZOS)
        im.save(sys.argv[3]); return
    out, f0, f1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-profile:v", "high", "-level", "5.2", "-threads", "2", out], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(frame(fi / FPS).tobytes())
        if fi % 60 == 0: print(out, fi, flush=True)
    p.stdin.close(); p.wait()


if __name__ == "__main__":
    main()
