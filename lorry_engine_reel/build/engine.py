"""Lorry diesel engine - technical cutaway explainer, 9:16 (pycairo).
The mechanism is kinematically driven: crank angle -> piston/rod position, cam lobes (half speed) -> valve lift,
4-stroke phase -> gas state (intake air, compression heat, injection spray, combustion, exhaust).
usage:  python3 engine.py still t1 t2 ...    |    python3 engine.py <workers>"""
import math
import os
import subprocess
import sys
from multiprocessing import Process

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = "/home/user/Saianu/lorry_engine_reel"
AUD = f"{ROOT}/audio"
FONTS = "/home/user/Saianu/maredumilli_reel/fonts"
F_SUB = f"{FONTS}/NotoSansTelugu%5Bwdth,wght%5D.ttf"
F_HEAD = f"{FONTS}/Ramabhadra-Regular.ttf"
W, H, FPS = 1080, 1920, 30
NV = 6
PI = math.pi
SCRATCH = "/tmp/claude-0/s/343804824573/scratchpad"


def c(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


# ------------------------------------------------------------------ palette
BG_T, BG_B = c("1C2733"), c("0B1118")
GRID = c("2A3A4A")
STEEL_D, STEEL, STEEL_L = c("4A5662"), c("6E7C8A"), c("A9B7C4")
EDGE = c("D4E3EF")
CAST, CAST_L = c("56606B"), c("78838F")
ALU, ALU_L = c("8E9AA6"), c("C5D0DA")
CYAN, CYAN_L = c("22D3F5"), c("9AF0FF")
AMBER, COPPER = c("FFB020"), c("D9823B")
FLAME_W, FLAME_Y, FLAME_O, FLAME_R = c("FFF6D8"), c("FFD54A"), c("FF8A1E"), c("E0401A")
SMOKE = c("8C929A")
COOL, COOL_L = c("1FD18B"), c("8BF5C6")
OIL, OIL_L = c("E8B923"), c("FFE58A")
HOT = c("FF5A2A")
WHITE = (1, 1, 1)
CAVITY = c("0E151C")


def _dur(k):
    p = f"{AUD}/e{k}.mp3"
    if os.path.exists(p):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                           capture_output=True, text=True)
        return float(r.stdout.strip())
    return [15.0, 17.0, 16.0, 17.0, 17.0, 17.0][k - 1]


VO_LEN = [_dur(k) for k in range(1, NV + 1)]
LEAD, TAIL, END_HOLD = 0.35, 0.5, 2.6
SCENES = []
_t = 0.0
for _k, _d in enumerate(VO_LEN):
    _e = _t + LEAD + _d + TAIL + (END_HOLD if _k == NV - 1 else 0)
    SCENES.append((_k, _t, _e))
    _t = _e
TOTAL = _t
VO_AT = [s[1] + LEAD for s in SCENES]


def _words(k):
    p = f"{AUD}/words_e{k}.txt"
    if not os.path.exists(p):
        return []
    out = []
    for tok in open(p).read().split():
        w, t = tok.rsplit("|", 1)
        out.append((w, float(t)))
    return out


WORDS = [_words(k + 1) for k in range(NV)]


def wt(k, key, default):
    """local scene time at which the first word containing `key` is spoken in VO k (0-based)"""
    for w, t in WORDS[k]:
        if key in w:
            return LEAD + t
    return default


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
            if sent or (comma and len(txt) >= 14) or len(txt) >= 22 or ws[i + 1][0] == "END":
                txt = txt.replace("...", "…")
                if subs and len(txt) < 10 and subs[-1][3] == k and len(subs[-1][2]) + len(txt) <= 42:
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


def eout(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def back_out(x):
    x = min(1.0, max(0.0, x))
    c1 = 1.7
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def keyed(lt, keys):
    """piecewise-linear phase with smoothstep inside each segment's first/last 15% removed (keeps speed continuous-ish)"""
    if lt <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys[:-1], keys[1:]):
        if lt <= t1:
            return v0 + (v1 - v0) * (lt - t0) / (t1 - t0)
    t0, v0 = keys[-2]
    t1, v1 = keys[-1]
    return v1 + (v1 - v0) / (t1 - t0) * (lt - t1)


# ================================================================== text sprites
_FC = {}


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


_SP = {}


def sprite_text(text, size=56, fill=(255, 255, 255), stroke=(8, 14, 20), sw=6, fpath=F_HEAD, glow=None):
    k = ("t", text, size, fill, stroke, sw, fpath, glow)
    if k in _SP:
        return _SP[k]
    f = font(fpath, size)
    d = ImageDraw.Draw(Image.new("L", (8, 8)))
    b = d.textbbox((0, 0), text, font=f, stroke_width=sw)
    pad = 30
    im = Image.new("RGBA", (b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad), (0, 0, 0, 0))
    if glow:
        from PIL import ImageFilter
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text((pad - b[0], pad - b[1]), text, font=f, fill=glow + (200,), stroke_width=sw + 6,
                               stroke_fill=glow + (200,))
        im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(10)))
    dr = ImageDraw.Draw(im)
    dr.text((pad - b[0], pad - b[1]), text, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=stroke + (255,))
    _SP[k] = im
    return im


def sprite_callout(title, sub=None, accent=(34, 211, 245)):
    k = ("c", title, sub, accent)
    if k in _SP:
        return _SP[k]
    f1, f2 = font(F_SUB, 38), font(F_SUB, 27)
    d = ImageDraw.Draw(Image.new("L", (8, 8)))
    b1 = d.textbbox((0, 0), title, font=f1)
    b2 = d.textbbox((0, 0), sub, font=f2) if sub else (0, 0, 0, 0)
    tw = max(b1[2] - b1[0], b2[2] - b2[0])
    th = (b1[3] - b1[1]) + ((b2[3] - b2[1]) + 10 if sub else 0)
    pw, ph = 24, 14
    w, h = tw + 2 * pw + 8, th + 2 * ph
    im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.rounded_rectangle((4, 4, w + 4, h + 4), 14, fill=(10, 18, 26, 225), outline=accent + (255,), width=3)
    g.rectangle((4 + 3, 4 + 10, 4 + 9, h + 4 - 10), fill=accent + (255,))
    y = 4 + ph - b1[1]
    g.text((4 + pw + 8 - b1[0], y), title, font=f1, fill=(255, 255, 255, 255))
    if sub:
        g.text((4 + pw + 8 - b2[0], 4 + ph + (b1[3] - b1[1]) + 10 - b2[1]), sub, font=f2, fill=(170, 200, 220, 255))
    _SP[k] = im
    return im


def sprite_sub(text):
    k = ("s", text)
    if k in _SP:
        return _SP[k]
    f = font(F_SUB, 48)
    d = ImageDraw.Draw(Image.new("L", (8, 8)))
    b = d.textbbox((0, 0), text, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    pw, ph = 30, 18
    w, h = tw + 2 * pw, th + 2 * ph
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.rounded_rectangle((6, 6, w + 6, h + 6), 22, fill=(8, 14, 20, 215), outline=(34, 211, 245, 160), width=2)
    g.text((6 + pw - b[0], 6 + ph - b[1]), text, font=f, fill=(255, 255, 255, 255))
    if im.width > 1020:
        im = im.resize((1020, int(im.height * 1020 / im.width)), Image.LANCZOS)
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


# ================================================================== drawing helpers
def src(ctx, col, a=1.0):
    ctx.set_source_rgba(col[0], col[1], col[2], a)


def rr(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -PI / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, PI / 2)
    ctx.arc(x + r, y + h - r, r, PI / 2, PI)
    ctx.arc(x + r, y + r, r, PI, 1.5 * PI)
    ctx.close_path()


def poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def lw(ctx, px):
    """line width in device px regardless of current scale"""
    ux, _ = ctx.device_to_user_distance(px, 0)
    return abs(ux) if ux else px


def metal(ctx, x0, y0, x1, y1, base=STEEL, edge=EDGE, elw=1.6, hatch=False, fill_only=False):
    """fill current path with a brushed-metal gradient and a crisp light edge"""
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *mix(base, WHITE, 0.22))
    g.add_color_stop_rgb(0.45, *base)
    g.add_color_stop_rgb(1, *mix(base, (0, 0, 0), 0.35))
    path = ctx.copy_path()
    ctx.set_source(g)
    ctx.fill()
    if hatch:
        ctx.save()
        ctx.append_path(path)
        ctx.clip()
        s = lw(ctx, 14)
        xa, xb = min(x0, x1) - 50, max(x0, x1) + 50
        ya, yb = min(y0, y1) - 50, max(y0, y1) + 50
        k = xa - (yb - ya)
        while k < xb:
            ctx.move_to(k, yb)
            ctx.line_to(k + (yb - ya), ya)
            k += s
        src(ctx, WHITE, 0.07)
        ctx.set_line_width(lw(ctx, 1.2))
        ctx.stroke()
        ctx.restore()
    if not fill_only:
        ctx.append_path(path)
        src(ctx, edge, 0.85)
        ctx.set_line_width(lw(ctx, elw))
        ctx.stroke()
    else:
        ctx.new_path()


def glow_dot(ctx, x, y, r, col, a=1.0):
    g = cairo.RadialGradient(x, y, 0, x, y, r * 3)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], 0.55 * a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.set_source(g)
    ctx.arc(x, y, r * 3, 0, 2 * PI)
    ctx.fill()
    ctx.arc(x, y, r, 0, 2 * PI)
    src(ctx, mix(col, WHITE, 0.45), a)
    ctx.fill()


class Path:
    def __init__(self, pts):
        self.p = np.array(pts, float)
        seg = np.hypot(*(self.p[1:] - self.p[:-1]).T)
        self.cum = np.r_[0, np.cumsum(seg)]
        self.L = self.cum[-1]

    def at(self, s):
        s = min(max(s, 0), self.L)
        i = min(np.searchsorted(self.cum, s, "right") - 1, len(self.p) - 2)
        f = (s - self.cum[i]) / max(1e-9, self.cum[i + 1] - self.cum[i])
        return self.p[i] + (self.p[i + 1] - self.p[i]) * f

    def stroke(self, ctx, width, col, a=1.0, edge=None):
        if edge:
            self._p(ctx)
            src(ctx, edge)
            ctx.set_line_width(width + lw(ctx, 4))
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()
        self._p(ctx)
        src(ctx, col, a)
        ctx.set_line_width(width)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()

    def _p(self, ctx):
        ctx.move_to(*self.p[0])
        for q in self.p[1:]:
            ctx.line_to(*q)


def pipe(ctx, path, w, col=STEEL, inner=CAVITY):
    """hollow cutaway pipe: metal wall + dark bore"""
    path.stroke(ctx, w, col, edge=EDGE)
    path.stroke(ctx, w * 0.62, inner)


def flow(ctx, path, t, speed, spacing, col, r, a=1.0, jitter=0.0, seed=0):
    if a <= 0.01:
        return
    off = (t * speed) % spacing
    rng = np.random.default_rng(seed)
    s = off - spacing
    k = 0
    while s < path.L:
        if s >= 0:
            x, y = path.at(s)
            jx, jy = (rng.uniform(-jitter, jitter, 2) if jitter else (0, 0))
            fade = min(1, s / (spacing * 1.5), (path.L - s) / (spacing * 1.5))
            glow_dot(ctx, x + jx, y + jy, r, col, a * fade)
        s += spacing
        k += 1


def arrow_head(ctx, x, y, ang, s, col, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    poly(ctx, [(s, 0), (-s * 0.7, -s * 0.65), (-s * 0.35, 0), (-s * 0.7, s * 0.65)])
    src(ctx, col, a)
    ctx.fill()
    ctx.restore()


def gear(ctx, x, y, r, n, ang, col=STEEL, tooth=None, hole=True):
    tooth = tooth or r * 0.12
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.move_to(r + tooth, 0)
    for i in range(n):
        a0 = 2 * PI * i / n
        da = 2 * PI / n
        for f, rad in ((0.0, r + tooth), (0.18, r + tooth), (0.32, r - tooth * 0.4), (0.68, r - tooth * 0.4),
                       (0.82, r + tooth)):
            a = a0 + da * f
            ctx.line_to(math.cos(a) * rad, math.sin(a) * rad)
    ctx.close_path()
    metal(ctx, -r, -r, r, r, col)
    ctx.arc(0, 0, r * 0.72, 0, 2 * PI)
    src(ctx, (0, 0, 0), 0.18)
    ctx.fill()
    if hole:
        for i in range(5):
            a = 2 * PI * i / 5
            ctx.arc(math.cos(a) * r * 0.45, math.sin(a) * r * 0.45, r * 0.12, 0, 2 * PI)
            src(ctx, CAVITY)
            ctx.fill()
        ctx.arc(0, 0, r * 0.18, 0, 2 * PI)
        metal(ctx, -r * 0.2, -r * 0.2, r * 0.2, r * 0.2, STEEL_L)
    ctx.restore()


def background(ctx):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *BG_T)
    g.add_color_stop_rgb(1, *BG_B)
    ctx.set_source(g)
    ctx.paint()
    for x in range(0, W + 1, 60):
        ctx.move_to(x + 0.5, 0)
        ctx.line_to(x + 0.5, H)
    for y in range(0, H + 1, 60):
        ctx.move_to(0, y + 0.5)
        ctx.line_to(W, y + 0.5)
    src(ctx, GRID, 0.35)
    ctx.set_line_width(1)
    ctx.stroke()
    for x in range(0, W + 1, 300):
        ctx.move_to(x + 0.5, 0)
        ctx.line_to(x + 0.5, H)
    for y in range(0, H + 1, 300):
        ctx.move_to(0, y + 0.5)
        ctx.line_to(W, y + 0.5)
    src(ctx, GRID, 0.6)
    ctx.stroke()
    g = cairo.RadialGradient(W / 2, H * 0.45, 100, W / 2, H * 0.45, 1100)
    g.add_color_stop_rgba(0, 0.25, 0.45, 0.6, 0.18)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.set_source(g)
    ctx.paint()


_CACHE = {}


def cached(name, fn, w=W, h=H):
    if name not in _CACHE:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        fn(cairo.Context(s))
        s.flush()
        _CACHE[name] = s
    return _CACHE[name]


def cam(ctx, z, cx, cy):
    ctx.translate(W / 2, H / 2)
    ctx.scale(z, z)
    ctx.translate(-cx, -cy)


# ================================================================== engine kinematics
R_CR, L_ROD = 1.1, 3.6
DECK = -5.75


def piston_pin(th):
    return -(R_CR * math.cos(th) + math.sqrt(L_ROD ** 2 - (R_CR * math.sin(th)) ** 2))


def lift_in(phi):
    p = phi % 720
    if p > 700:
        p -= 720
    return 0.36 * math.sin(PI * (p + 15) / 225) if -15 <= p <= 210 else 0.0


def lift_ex(phi):
    p = phi % 720
    if p < 25:
        p += 720
    return 0.36 * math.sin(PI * (p - 505) / 225) if 505 <= p <= 730 else 0.0


STROKES = [("ఇంటేక్", CYAN), ("కంప్రెషన్", c("7FA8FF")), ("పవర్", FLAME_O), ("ఎగ్జాస్ట్", SMOKE)]


def stroke_of(phi):
    return int((phi % 720) // 180)


def cam_shape(ctx, x, y, rb, h, ang):
    """cam profile; lobe points in direction `ang` (radians, cairo coords)"""
    n = 60
    for i in range(n + 1):
        a = 2 * PI * i / n
        d = (a - ang + PI) % (2 * PI) - PI
        r = rb + h * (math.cos(d * 1.7) ** 2 if abs(d * 1.7) < PI / 2 else 0)
        px, py = x + math.cos(a) * r, y + math.sin(a) * r
        ctx.line_to(px, py) if i else ctx.move_to(px, py)
    ctx.close_path()


def gas_state(phi):
    p = phi % 720
    st = int(p // 180)
    f = (p % 180) / 180
    return st, f


def chamber_gas(ctx, phi, crown, t, spray=True):
    """fills the chamber (x -1..1, DECK..crown) according to the 4-stroke phase"""
    p = phi % 720
    ctx.save()
    ctx.rectangle(-1.0, DECK, 2.0, crown - DECK)
    ctx.clip()
    if p < 180:
        src(ctx, CYAN, 0.16 + 0.1 * (p / 180))
        ctx.paint()
        rng = np.random.default_rng(1)
        for i in range(26):
            x = rng.uniform(-0.9, 0.9)
            y0 = rng.uniform(0, 1)
            yy = DECK + (crown - DECK) * ((y0 + t * 0.35) % 1)
            sw = 0.25 * math.sin(t * 2 + i)
            glow_dot(ctx, x + sw, yy, 0.045, CYAN, 0.6)
    elif p < 360:
        f = (p - 180) / 180
        col = mix(CYAN, c("FF9A4A"), f ** 1.6)
        src(ctx, col, 0.2 + 0.45 * f)
        ctx.paint()
        rng = np.random.default_rng(1)
        for i in range(26):
            x = rng.uniform(-0.9, 0.9)
            y0 = rng.uniform(0.02, 0.98)
            yy = DECK + (crown - DECK) * y0
            glow_dot(ctx, x + 0.04 * math.sin(t * 9 + i), yy, 0.045, mix(CYAN_L, FLAME_Y, f), 0.7)
        if spray and 340 <= p:
            fuel_spray(ctx, (p - 340) / 30, t)
    elif p < 540:
        k = max(0.0, 1 - (p - 360) / 180) ** 0.6
        if p < 372 and spray:
            fuel_spray(ctx, 1.0 + (p - 360) / 30, t)
        ig = prog(p, 361, 368)
        k *= ig
        cy = DECK + 0.1
        rad = 1.2 + 3.5 * eout(prog(p, 361, 430))
        g = cairo.RadialGradient(0, cy, 0.05, 0, cy, rad)
        fl = 0.9 + 0.1 * math.sin(t * 40)
        g.add_color_stop_rgba(0, *FLAME_W, 1.0 * k * fl)
        g.add_color_stop_rgba(0.25, *FLAME_Y, 0.95 * k)
        g.add_color_stop_rgba(0.6, *FLAME_O, 0.85 * k)
        g.add_color_stop_rgba(1, *FLAME_R, 0.55 * k)
        ctx.set_source(g)
        ctx.paint()
        src(ctx, SMOKE, 0.25 * (1 - k))
        ctx.paint()
        # turbulent flame tongues licking down the bore
        rng = np.random.default_rng(int(t * 24))
        for j in range(18):
            fx = rng.uniform(-0.95, 0.95)
            fy = DECK + rng.uniform(0, 1) * (crown - DECK)
            glow_dot(ctx, fx, fy, 0.09 + 0.06 * rng.uniform(), mix(FLAME_Y, FLAME_O, rng.uniform()), 0.8 * k)
    else:
        f = (p - 540) / 180
        src(ctx, SMOKE, 0.5 * (1 - f) + 0.08)
        ctx.paint()
        rng = np.random.default_rng(3)
        for i in range(20):
            x = rng.uniform(-0.9, 0.9)
            y0 = rng.uniform(0, 1)
            yy = DECK + (crown - DECK) * ((y0 - t * 0.5) % 1)
            glow_dot(ctx, x, yy, 0.06, SMOKE, 0.55 * (1 - f * 0.6))
    ctx.restore()


def fuel_spray(ctx, f, t):
    """multi-hole nozzle: 6 plumes of fine droplets from the injector tip"""
    if f <= 0:
        return
    L = 1.6 * min(1, f)
    fade = 1 - prog(f, 1.0, 1.4)
    rng = np.random.default_rng(int(t * 30) % 7)
    for k, ang in enumerate((-70, -42, -15, 15, 42, 70)):
        a = math.radians(90 + ang)
        for j in range(14):
            d = L * (j + 1) / 14
            spread = 0.06 + d * 0.12
            x = math.cos(a) * d + rng.uniform(-spread, spread)
            y = DECK + 0.05 + math.sin(a) * d * 0.62 + rng.uniform(-spread, spread) * 0.5
            glow_dot(ctx, x, y, 0.028 + 0.012 * (1 - j / 14), AMBER, 0.9 * fade)


def cylinder(ctx, X, Y, S, phi, t, hl=None, spray=True, show_jacket=True, port_flow=True, rings_glow=0.0, cw_arcs=0.0):
    """full single-cylinder cross-section. crank centre at (X, Y), S px per unit. returns device-space anchors."""
    hl = hl or {}
    th = math.radians(phi % 360)
    pin = piston_pin(th)
    crown, skirt = pin - 0.95, pin + 0.55
    cpx, cpy = R_CR * math.sin(th), -R_CR * math.cos(th)
    li, le = lift_in(phi), lift_ex(phi)
    ctx.save()
    ctx.translate(X, Y)
    ctx.scale(S, S)
    A = {}

    def anchor(name, x, y):
        A[name] = ctx.user_to_device(x, y)

    # ---- crankcase + sump
    ctx.move_to(-2.15, -1.0)
    ctx.line_to(-2.65, -0.3)
    ctx.line_to(-2.65, 1.7)
    ctx.line_to(-2.35, 1.7)
    ctx.line_to(-2.35, 2.75)
    ctx.line_to(2.35, 2.75)
    ctx.line_to(2.35, 1.7)
    ctx.line_to(2.65, 1.7)
    ctx.line_to(2.65, -0.3)
    ctx.line_to(2.15, -1.0)
    ctx.close_path()
    metal(ctx, -2.6, -1, 2.6, 2.7, CAST, hatch=True)
    ctx.move_to(-1.0, -1.05)
    ctx.line_to(-2.3, -0.2)
    ctx.line_to(-2.3, 1.75)
    ctx.line_to(-2.05, 1.75)
    ctx.line_to(-2.05, 2.5)
    ctx.line_to(2.05, 2.5)
    ctx.line_to(2.05, 1.75)
    ctx.line_to(2.3, 1.75)
    ctx.line_to(2.3, -0.2)
    ctx.line_to(1.0, -1.05)
    ctx.close_path()
    src(ctx, CAVITY)
    ctx.fill()
    # oil in sump
    wob = 0.03 * math.sin(t * 3)
    ctx.move_to(-2.05, 2.05 + wob)
    for i in range(21):
        x = -2.05 + 4.1 * i / 20
        ctx.line_to(x, 2.05 + 0.03 * math.sin(t * 4 + i * 0.8))
    ctx.line_to(2.05, 2.5)
    ctx.line_to(-2.05, 2.5)
    ctx.close_path()
    g = cairo.LinearGradient(0, 2.0, 0, 2.5)
    g.add_color_stop_rgb(0, *OIL)
    g.add_color_stop_rgb(1, *mix(OIL, (0, 0, 0), 0.45))
    ctx.set_source(g)
    ctx.fill()
    anchor("sump", 1.3, 2.3)
    # main bearing bulkhead (behind crank)
    ctx.arc(0, 0, 0.62, 0, 2 * PI)
    metal(ctx, -0.6, -0.6, 0.6, 0.6, CAST_L)
    # ---- block walls with liners and water jackets
    for sgn in (-1, 1):
        x_o, x_i = 2.15 * sgn, 1.0 * sgn
        poly(ctx, [(x_o, DECK), (x_i, DECK), (x_i, -1.05), (x_o, -1.05)])
        metal(ctx, min(x_o, x_i), DECK, max(x_o, x_i), -1.0, CAST, hatch=True)
        if show_jacket:
            jx0, jx1 = sorted((1.32 * sgn, 1.85 * sgn))
            rr(ctx, jx0, DECK + 0.25, jx1 - jx0, 3.1, 0.12)
            g = cairo.LinearGradient(jx0, 0, jx1, 0)
            g.add_color_stop_rgb(0, *mix(COOL, (0, 0, 0), 0.35))
            g.add_color_stop_rgb(0.5, *COOL)
            g.add_color_stop_rgb(1, *mix(COOL, (0, 0, 0), 0.35))
            ctx.set_source(g)
            ctx.fill_preserve()
            src(ctx, COOL_L, 0.8)
            ctx.set_line_width(lw(ctx, 1.4))
            ctx.stroke()
            for j in range(4):
                yy = DECK + 0.35 + ((j * 0.75 + t * 0.4 * -sgn) % 3.0)
                glow_dot(ctx, (jx0 + jx1) / 2, yy, 0.05, COOL_L, 0.8)
        # liner sleeve
        lx0, lx1 = sorted((1.0 * sgn, 1.2 * sgn))
        ctx.rectangle(lx0, DECK, lx1 - lx0, 4.6)
        metal(ctx, lx0, 0, lx1, 0, STEEL_L, elw=1.0)
    anchor("jacket", -1.6, -3.6)
    anchor("liner", 1.1, -2.2)
    anchor("block", 1.75, -1.4)
    # bore (dark) behind piston
    ctx.rectangle(-1.0, DECK, 2.0, 4.7)
    src(ctx, CAVITY)
    ctx.fill()
    chamber_gas(ctx, phi, crown, t, spray)
    # ---- crank: counterweight, web, pin
    ctx.save()
    ctx.rotate(th)
    if cw_arcs > 0:
        for k in range(6):
            ctx.arc(0, 0, 1.55 + k * 0.001, -PI / 2 - 0.25 - k * 0.22, -PI / 2 - 0.05 - k * 0.22)
            src(ctx, CYAN, cw_arcs * (0.55 - k * 0.08))
            ctx.set_line_width(lw(ctx, 4))
            ctx.stroke()
    ctx.new_path()
    ctx.arc(0, 0, 1.45, 0.25, PI - 0.25)
    ctx.arc_negative(0, 0, 0.5, PI - 0.25, 0.25)
    ctx.close_path()
    metal(ctx, -1.4, 0, 1.4, 1.6, STEEL_D)
    rr(ctx, -0.55, -R_CR - 0.5, 1.1, R_CR + 0.9, 0.5)
    metal(ctx, -0.5, -1.6, 0.5, 0.4, STEEL)
    ctx.restore()
    ctx.arc(0, 0, 0.36, 0, 2 * PI)
    metal(ctx, -0.36, -0.36, 0.36, 0.36, STEEL_L)
    anchor("crank", -0.9 * math.sin(th + PI), 0.9 * math.cos(th + PI) * -1)
    anchor("crankc", 0, 0)
    anchor("cw", 1.1 * math.sin(th + PI), -1.1 * math.cos(th + PI))
    # ---- connecting rod
    ang = math.atan2(cpx - 0, cpy - pin)
    ctx.save()
    ctx.translate(0, pin)
    ctx.rotate(-ang)
    L = math.hypot(cpx, cpy - pin)
    poly(ctx, [(-0.2, 0), (0.2, 0), (0.33, L - 0.4), (-0.33, L - 0.4)])
    metal(ctx, -0.3, 0, 0.3, 0, STEEL if not hl.get("rod") else mix(STEEL, CYAN, 0.35))
    ctx.arc(0, L, 0.5, 0, 2 * PI)
    metal(ctx, -0.5, L - 0.5, 0.5, L + 0.5, STEEL if not hl.get("rod") else mix(STEEL, CYAN, 0.35))
    ctx.arc(0, L, 0.3, 0, 2 * PI)
    metal(ctx, -0.3, L - 0.3, 0.3, L + 0.3, STEEL_L)
    ctx.arc(0, 0, 0.3, 0, 2 * PI)
    metal(ctx, -0.3, -0.3, 0.3, 0.3, STEEL)
    ctx.restore()
    anchor("rod", cpx * 0.5, (pin + cpy) * 0.5)
    anchor("crankpin", cpx, cpy)
    # ---- piston with rings
    pc = mix(ALU, CYAN, 0.25) if hl.get("piston") else ALU
    rr(ctx, -0.97, crown, 1.94, skirt - crown, 0.08)
    metal(ctx, -0.97, crown, 0.97, crown, pc)
    ctx.move_to(-0.6, crown + 0.02)
    ctx.curve_to(-0.3, crown + 0.32, 0.3, crown + 0.32, 0.6, crown + 0.02)
    src(ctx, (0, 0, 0), 0.25)
    ctx.set_line_width(lw(ctx, 2))
    ctx.stroke()
    for k, dy in enumerate((0.18, 0.36, 0.56)):
        for sgn in (-1, 1):
            ctx.rectangle(sgn * 0.97 - (0.16 if sgn > 0 else 0), crown + dy - 0.05, 0.16, 0.1)
            src(ctx, mix(COPPER, FLAME_Y, rings_glow * 0.5) if k < 2 else STEEL_L)
            ctx.fill()
        if rings_glow > 0 and k < 2:
            for sgn in (-1, 1):
                glow_dot(ctx, sgn * 0.93, crown + dy, 0.06, FLAME_Y, rings_glow)
    ctx.arc(0, pin, 0.2, 0, 2 * PI)
    src(ctx, STEEL_D)
    ctx.fill()
    anchor("piston", 0.0, crown + 0.6)
    anchor("rings", 0.97, crown + 0.27)
    # ---- cylinder head with ports
    poly(ctx, [(-2.15, DECK), (2.15, DECK), (2.15, -7.4), (-2.15, -7.4)])
    metal(ctx, -2.1, -7.4, 2.1, DECK, CAST_L, hatch=True)
    ports = []
    for sgn, lift, col in ((-1, li, CYAN), (1, le, SMOKE)):
        ctx.move_to(sgn * 0.98, DECK)
        ctx.curve_to(sgn * 1.0, DECK - 0.5, sgn * 1.4, -6.35, sgn * 2.2, -6.3)
        ctx.line_to(sgn * 2.2, -7.05)
        ctx.curve_to(sgn * 1.2, -7.1, sgn * 0.35, -6.7, sgn * 0.15, DECK)
        ctx.close_path()
        src(ctx, CAVITY)
        ctx.fill_preserve()
        src(ctx, EDGE, 0.6)
        ctx.set_line_width(lw(ctx, 1.2))
        ctx.stroke()
        ports.append(Path([(sgn * 2.4, -6.68), (sgn * 1.55, -6.62), (sgn * 0.95, -6.3), (sgn * 0.62, -5.85),
                           (sgn * 0.5, -5.2)]))
    # gas in ports
    if port_flow:
        if li > 0.02:
            flow(ctx, ports[0], t, 3.2, 0.3, CYAN, 0.06, a=min(1, li / 0.2))
        if le > 0.02:
            pr = Path(list(reversed(ports[1].p.tolist())))
            flow(ctx, pr, t, 3.2, 0.3, SMOKE, 0.075, a=min(1, le / 0.2))
    anchor("inport", -1.9, -6.7)
    anchor("export", 1.9, -6.7)
    # ---- valves, springs, buckets, cams
    phi_m = {-1: 97.5, 1: 617.5}
    for sgn, lift in ((-1, li), (1, le)):
        vx = sgn * 0.55
        vy = DECK + lift
        hlc = hl.get("valve_in" if sgn < 0 else "valve_ex")
        vcol = mix(STEEL_L, CYAN if sgn < 0 else HOT, 0.45) if hlc else STEEL_L
        poly(ctx, [(vx - 0.42, vy), (vx + 0.42, vy), (vx + 0.42, vy - 0.07), (vx + 0.08, vy - 0.3), (vx + 0.06, -7.45 + lift),
                   (vx - 0.06, -7.45 + lift), (vx - 0.08, vy - 0.3), (vx - 0.42, vy - 0.07)])
        metal(ctx, vx - 0.4, 0, vx + 0.4, 0, vcol, elw=1.2)
        # spring
        top = -7.4 + lift * 0.0
        ctx.move_to(vx - 0.22, -6.95)
        n = 7
        for i in range(n + 1):
            yy = -6.95 - (0.45 + lift * 0) * i / n * (1 - lift * 0.35)
            ctx.line_to(vx + (0.22 if i % 2 else -0.22), yy)
        src(ctx, c("C9A227"))
        ctx.set_line_width(lw(ctx, 3))
        ctx.stroke()
        rr(ctx, vx - 0.28, -7.62 + lift, 0.56, 0.22, 0.05)
        metal(ctx, vx - 0.28, 0, vx + 0.28, 0, STEEL)
        anchor("valve_in" if sgn < 0 else "valve_ex", vx, vy - 0.15)
    # cam cover
    ctx.move_to(-2.15, -7.4)
    ctx.line_to(-2.15, -8.35)
    ctx.curve_to(-2.1, -8.75, -1.7, -8.8, -1.4, -8.8)
    ctx.line_to(1.4, -8.8)
    ctx.curve_to(1.7, -8.8, 2.1, -8.75, 2.15, -8.35)
    ctx.line_to(2.15, -7.4)
    ctx.line_to(1.95, -7.4)
    ctx.line_to(1.95, -8.3)
    ctx.curve_to(1.9, -8.55, 1.6, -8.6, 1.35, -8.6)
    ctx.line_to(-1.35, -8.6)
    ctx.curve_to(-1.6, -8.6, -1.9, -8.55, -1.95, -8.3)
    ctx.line_to(-1.95, -7.4)
    ctx.close_path()
    metal(ctx, -2.1, -8.8, 2.1, -7.4, ALU)
    for sgn in (-1, 1):
        vx = sgn * 0.55
        lift = li if sgn < 0 else le
        cang = PI / 2 + math.radians((phi % 720 - phi_m[sgn])) / 2
        cam_shape(ctx, vx, -7.62 - 0.33 - 0.02, 0.33, 0.37, cang)
        metal(ctx, vx - 0.4, -8.4, vx + 0.4, -7.6, STEEL if not hl.get("cam") else mix(STEEL, AMBER, 0.4))
        ctx.arc(vx, -7.97, 0.1, 0, 2 * PI)
        src(ctx, CAVITY)
        ctx.fill()
    anchor("cam", -0.55, -7.97)
    # injector
    poly(ctx, [(-0.17, -8.9), (0.17, -8.9), (0.17, -6.6), (0.08, -6.3), (0.06, DECK - 0.02), (-0.06, DECK - 0.02),
               (-0.08, -6.3), (-0.17, -6.6)])
    metal(ctx, -0.17, 0, 0.17, 0, mix(STEEL_L, AMBER, 0.35) if hl.get("injector") else STEEL_L, elw=1.2)
    anchor("injector", 0.1, -6.2)
    anchor("injtop", 0, -8.9)
    anchor("chamber", 0.0, (DECK + crown) / 2)
    anchor("head", 1.75, -7.0)
    ctx.restore()
    return A


def inline4(ctx, X, Y, S, phi, t, glow=1.0, flywheel=True):
    """side view of an inline-4: block, 4 pistons/rods, crankshaft with throws (firing order 1-3-4-2), cam cover, flywheel"""
    offs = [0, 540, 180, 360]  # phase lag of cylinders 1..4
    sp = 2.55
    ctx.save()
    ctx.translate(X, Y)
    ctx.scale(S, S)
    A = {}
    xs = [(i - 1.5) * sp for i in range(4)]
    # block + crankcase silhouette
    poly(ctx, [(-5.4, DECK), (5.4, DECK), (5.4, -1.0), (5.9, -0.3), (5.9, 1.7), (5.4, 1.7), (5.4, 2.7), (-5.4, 2.7), (-5.4, 1.7),
               (-5.9, 1.7), (-5.9, -0.3), (-5.4, -1.0)])
    metal(ctx, -5.6, DECK, 5.6, 2.7, CAST, hatch=True)
    ctx.rectangle(-5.1, -0.95, 10.2, 3.2)
    src(ctx, CAVITY)
    ctx.fill()
    ctx.rectangle(-5.1, 1.95, 10.2, 0.6)
    src(ctx, OIL, 0.85)
    ctx.fill()
    # head + cam cover
    poly(ctx, [(-5.4, DECK), (5.4, DECK), (5.4, -7.4), (-5.4, -7.4)])
    metal(ctx, -5.4, -7.4, 5.4, DECK, CAST_L, hatch=True)
    rr(ctx, -5.2, -8.8, 10.4, 1.5, 0.4)
    metal(ctx, -5.2, -8.8, 5.2, -7.3, ALU)
    # camshaft along the cover with lobes
    ctx.rectangle(-5.0, -8.12, 10.0, 0.24)
    metal(ctx, -5, -8.1, 5, -7.9, STEEL_L, elw=1.0)
    for i, x in enumerate(xs):
        ph = phi - offs[i]
        for dx, pm in ((-0.55, 97.5), (0.55, 617.5)):
            a = math.radians((ph % 720 - pm)) / 2
            hgt = 0.18 + 0.2 * max(0, math.cos(a)) ** 2
            rr(ctx, x + dx - 0.22, -8.0 - 0.05, 0.44, hgt + 0.1, 0.1)
            metal(ctx, x + dx - 0.2, -8, x + dx + 0.2, -7.6, STEEL)
    A["camshaft"] = ctx.user_to_device(3.3, -8.0)
    # water jacket slots between cylinders
    for k in range(5):
        x = -5.4 + 0.25 + k * sp + (0.0 if k else 0.15)
        x = (k - 2) * sp
        rr(ctx, x - 0.2, DECK + 0.3, 0.4, 3.2, 0.1)
        src(ctx, COOL, 0.9)
        ctx.fill()
    A["jacket"] = ctx.user_to_device(-2 * sp + 0.0, -3.5)
    A["block"] = ctx.user_to_device(-5.25, -2.5)
    for i, x in enumerate(xs):
        ph = phi - offs[i]
        th = math.radians(ph % 360)
        pin = piston_pin(th)
        crown = pin - 0.95
        ctx.rectangle(x - 1.0, DECK, 2.0, 4.7)
        src(ctx, CAVITY)
        ctx.fill()
        ctx.save()
        ctx.translate(x, 0)
        chamber_gas(ctx, ph, crown, t + i, spray=False)
        # side-view throw: pin height = -R cos(th); rod drawn to it
        cpy = -R_CR * math.cos(th)
        poly(ctx, [(-0.18, pin), (0.18, pin), (0.3, cpy), (-0.3, cpy)])
        metal(ctx, -0.3, 0, 0.3, 0, STEEL)
        ctx.arc(0, cpy, 0.42, 0, 2 * PI)
        metal(ctx, -0.4, cpy - 0.4, 0.4, cpy + 0.4, STEEL)
        rr(ctx, -0.95, crown, 1.9, 1.5, 0.08)
        metal(ctx, -0.95, crown, 0.95, crown, ALU)
        for dy in (0.18, 0.36, 0.56):
            ctx.rectangle(-0.95, crown + dy - 0.04, 1.9, 0.08)
            src(ctx, COPPER, 0.8)
            ctx.fill()
        ctx.restore()
        A[f"p{i}"] = ctx.user_to_device(x, crown + 0.5)
        if ph % 720 >= 360 and ph % 720 < 400:
            A["firing"] = i
    # crankshaft: mains + webs + pins (side projection)
    ctx.rectangle(-5.6, -0.18, 11.2 + (1.2 if flywheel else 0), 0.36)
    metal(ctx, -5.6, -0.2, 5.6, 0.2, STEEL_L, elw=1.0)
    for i, x in enumerate(xs):
        th = math.radians((phi - offs[i]) % 360)
        cpy = -R_CR * math.cos(th)
        for dx in (-0.55, 0.55):
            top, bot = min(cpy, 0) - 0.4, max(cpy, 0) + 0.4
            rr(ctx, x + dx - 0.16, top, 0.32, bot - top, 0.12)
            metal(ctx, x + dx - 0.16, 0, x + dx + 0.16, 0, STEEL_D)
            cwy = -cpy * 1.0
            ctx.rectangle(x + dx - 0.16, min(0, cwy * 1.3), 0.32, abs(cwy * 1.3) + 0.01)
            src(ctx, STEEL_D)
            ctx.fill()
        ctx.rectangle(x - 0.4, cpy - 0.22, 0.8, 0.44)
        metal(ctx, x - 0.4, cpy - 0.2, x + 0.4, cpy + 0.2, STEEL_L, elw=1.0)
    A["crank"] = ctx.user_to_device(xs[1] + 1.27, 0)
    if flywheel:
        fx = 6.4
        ctx.rectangle(fx - 0.25, -2.6, 0.5, 5.2)
        g = cairo.LinearGradient(0, -2.6, 0, 2.6)
        for k in range(13):
            f = k / 12
            v = 0.5 + 0.5 * math.sin(2 * PI * (f * 3) - math.radians(phi) * 2)
            g.add_color_stop_rgb(f, *mix(STEEL_D, STEEL_L, v))
        ctx.set_source(g)
        ctx.fill_preserve()
        src(ctx, EDGE, 0.8)
        ctx.set_line_width(lw(ctx, 1.5))
        ctx.stroke()
        A["flywheel"] = ctx.user_to_device(fx, -2.0)
    ctx.restore()
    return A


# ================================================================== callouts + HUD
def callout(ctx, ov, title, sub, anchor, label_xy, lt, t0, t1=999.0, accent=CYAN):
    """leader line (drawn in device space) from anchor to label + popping label sprite"""
    if lt < t0 or lt > t1 + 0.4:
        return
    p = eout(prog(lt, t0, t0 + 0.45))
    op = 1 - prog(lt, t1, t1 + 0.4)
    ax, ay = anchor
    lx, ly = label_xy
    ctx.save()
    ctx.identity_matrix()
    ex, ey = ax + (lx - ax) * p, ay + (ly - ay) * p
    ctx.move_to(ax, ay)
    ctx.line_to(ex, ey)
    src(ctx, WHITE, 0.85 * op)
    ctx.set_line_width(2)
    ctx.stroke()
    ctx.arc(ax, ay, 7, 0, 2 * PI)
    src(ctx, accent, op)
    ctx.fill()
    ctx.arc(ax, ay, 12 + 6 * math.sin(lt * 6), 0, 2 * PI)
    src(ctx, accent, 0.5 * op)
    ctx.set_line_width(2)
    ctx.stroke()
    ctx.restore()
    if p > 0.55:
        sp = sprite_callout(title, sub, tuple(int(v * 255) for v in accent))
        q = prog(lt, t0 + 0.25, t0 + 0.6)
        ov.append((sp, lx, ly, min(1, q * 2) * op, 0.85 + 0.15 * back_out(q)))


def stroke_hud(ctx, ov, phi, op=1.0, x=150, y=250):
    """4-segment stroke counter ring + label 'n/4  name'"""
    if op <= 0:
        return
    st = stroke_of(phi)
    f = (phi % 180) / 180
    ctx.save()
    ctx.identity_matrix()
    ctx.arc(x, y, 78, 0, 2 * PI)
    src(ctx, c("0A1219"), 0.85 * op)
    ctx.fill()
    for i in range(4):
        a0 = -PI / 2 + i * PI / 2 + 0.06
        a1 = a0 + PI / 2 - 0.12
        ctx.arc(x, y, 62, a0, a1)
        src(ctx, STROKES[i][1], (0.95 if i == st else 0.22) * op)
        ctx.set_line_width(14)
        ctx.stroke()
    a = -PI / 2 + st * PI / 2 + f * PI / 2
    ctx.arc(x + math.cos(a) * 62, y + math.sin(a) * 62, 9, 0, 2 * PI)
    src(ctx, WHITE, op)
    ctx.fill()
    ctx.restore()
    name, col = STROKES[st]
    ov.append((sprite_text(f"{st + 1}/4", 50, (255, 255, 255), glow=tuple(int(v * 255) for v in col)), x, y, op, 1.0))
    ov.append((sprite_text(name, 38, tuple(int(v * 255) for v in col), sw=5), x, y + 108, op, 1.0))


def title_card(ov, text, sub, lt, t0, t1, y=170):
    if lt < t0 or lt > t1 + 0.4:
        return
    p = prog(lt, t0, t0 + 0.5)
    op = min(1, p * 2) * (1 - prog(lt, t1, t1 + 0.4))
    ov.append((sprite_text(text, 64, (255, 255, 255), glow=(34, 211, 245)), W / 2, y, op, 0.9 + 0.1 * back_out(p)))
    if sub:
        ov.append((sprite_text(sub, 38, (170, 220, 240), sw=4, fpath=F_SUB), W / 2, y + 72, op, 1.0))


# ================================================================== scene 1: hook - lorry on the ghat, into the engine
def truck(ctx, x, y, s, ang, t, eng_glow):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    # chassis
    rr(ctx, -330, -60, 600, 26, 6)
    src(ctx, c("2B3946"))
    ctx.fill()
    # cargo body (bamboo-loaded open body)
    rr(ctx, -340, -250, 380, 190, 10)
    src(ctx, c("1D2A36"))
    ctx.fill_preserve()
    src(ctx, CYAN, 0.9)
    ctx.set_line_width(3)
    ctx.stroke()
    for k in range(6):
        ctx.move_to(-330 + k * 62, -248)
        ctx.line_to(-330 + k * 62, -62)
    src(ctx, CYAN, 0.25)
    ctx.set_line_width(2)
    ctx.stroke()
    # cab
    ctx.move_to(60, -60)
    ctx.line_to(60, -270)
    ctx.line_to(190, -270)
    ctx.line_to(250, -170)
    ctx.line_to(280, -160)
    ctx.line_to(285, -60)
    ctx.close_path()
    src(ctx, c("1D2A36"))
    ctx.fill_preserve()
    src(ctx, CYAN, 0.95)
    ctx.set_line_width(3)
    ctx.stroke()
    poly(ctx, [(80, -250), (180, -250), (228, -175), (80, -175)])
    src(ctx, CYAN, 0.18)
    ctx.fill()
    # engine bay glow (under the cab, front axle)
    g = cairo.RadialGradient(200, -100, 5, 200, -100, 110)
    g.add_color_stop_rgba(0, *AMBER, 0.85 * eng_glow)
    g.add_color_stop_rgba(1, *AMBER, 0)
    ctx.set_source(g)
    ctx.arc(200, -100, 110, 0, 2 * PI)
    ctx.fill()
    rr(ctx, 140, -140, 120, 70, 8)
    src(ctx, AMBER, 0.9 * eng_glow)
    ctx.set_line_width(3)
    ctx.stroke()
    # exhaust stack + puffs
    rr(ctx, 40, -330, 16, 270, 6)
    src(ctx, STEEL_L)
    ctx.fill()
    for k in range(5):
        f = ((t * 0.9 + k / 5) % 1)
        ctx.arc(48 - f * 160, -340 - f * 140, 14 + f * 40, 0, 2 * PI)
        src(ctx, SMOKE, 0.35 * (1 - f))
        ctx.fill()
    # wheels
    for wx in (-260, -150, 190):
        ctx.arc(wx, -20, 52, 0, 2 * PI)
        src(ctx, c("0E151C"))
        ctx.fill_preserve()
        src(ctx, CYAN, 0.9)
        ctx.set_line_width(3)
        ctx.stroke()
        for k in range(5):
            a = t * 4 + k * 2 * PI / 5
            ctx.move_to(wx, -20)
            ctx.line_to(wx + math.cos(a) * 40, -20 + math.sin(a) * 40)
        src(ctx, CYAN, 0.55)
        ctx.set_line_width(3)
        ctx.stroke()
    ctx.restore()


def s1(ctx, lt, d, ov):
    ctx.set_source_surface(cached("bg", background), 0, 0)
    ctx.paint()
    T_IN = wt(0, "కాస్ట్", d * 0.38) - 1.6  # zoom into the engine before "cast iron block"
    if lt < T_IN + 1.0:
        # ghat road climbing to the right
        z = 1.0 + 1.6 * eio(prog(lt, T_IN - 1.2, T_IN + 1.0))
        ctx.save()
        cam(ctx, z, 540 + 120 * eio(prog(lt, T_IN - 1.2, T_IN + 1.0)), 1010)
        slope = -0.3
        ctx.move_to(-200, 1500)
        ctx.line_to(1300, 1500 + slope * 1500)
        ctx.line_to(1300, 2400)
        ctx.line_to(-200, 2400)
        ctx.close_path()
        src(ctx, c("152029"))
        ctx.fill()
        ctx.move_to(-200, 1500)
        ctx.line_to(1300, 1500 + slope * 1500)
        src(ctx, CYAN, 0.6)
        ctx.set_line_width(3)
        ctx.stroke()
        for k in range(12):  # road dashes moving
            x = (k * 140 - lt * 160) % 1680 - 200
            ctx.move_to(x, 1500 + 60 + slope * (x + 200))
            ctx.line_to(x + 60, 1500 + 60 + slope * (x + 260))
        src(ctx, WHITE, 0.35)
        ctx.set_line_width(4)
        ctx.stroke()
        # hills silhouette
        ctx.move_to(-100, 900)
        for i in range(12):
            ctx.line_to(-100 + i * 120, 760 + 90 * math.sin(i * 1.3) + 40 * math.cos(i * 2.1))
        ctx.line_to(1300, 1300)
        ctx.line_to(-100, 1300)
        ctx.close_path()
        src(ctx, c("15212C"), 0.9)
        ctx.fill()
        bob = 3 * math.sin(lt * 9)
        truck(ctx, 560, 1500 + slope * 760 - 30 + bob, 1.35, math.atan(slope), lt, 0.6 + 0.4 * math.sin(lt * 7))
        ctx.restore()
        fade = prog(lt, T_IN + 0.2, T_IN + 1.0)
        if fade > 0:
            src(ctx, BG_B, fade)
            ctx.paint()
        title_card(ov, "లారీ డీజిల్ ఇంజిన్", "లోపల ఏం జరుగుతుంది?", lt, 0.4, T_IN - 0.4)
    if lt > T_IN + 0.2:
        op = prog(lt, T_IN + 0.2, T_IN + 1.0)
        z = 0.92 + 0.08 * eio(prog(lt, T_IN, d))
        phi = (lt - T_IN) * 300
        layer = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        lc = cairo.Context(layer)
        lc.set_source_surface(cached("bg", background), 0, 0)
        lc.paint()
        cam(lc, z, 540, 980)
        A = inline4(lc, 500, 1230, 72, phi, lt)
        ctx.set_source_surface(layer, 0, 0)
        ctx.paint_with_alpha(op)
        t0 = T_IN + 1.2
        callout(ctx, ov, "సిలిండర్ బ్లాక్", "కాస్ట్ ఐరన్ / అల్లాయ్ బాడీ", A["block"], (300, 380), lt, wt(0, "కాస్ట్", t0))
        callout(ctx, ov, "వాటర్ జాకెట్లు", "కూలెంట్ తిరిగే దారులు", A["jacket"], (330, 1500), lt, wt(0, "జాకెట్ల", t0 + 1.2), accent=COOL)
        callout(ctx, ov, "4 సిలిండర్లు", "ఫైరింగ్ ఆర్డర్ 1-3-4-2", A["p2"], (790, 380), lt, wt(0, "జాకెట్ల", t0 + 1.2) + 1.0,
                accent=FLAME_O)
        callout(ctx, ov, "ఫ్లైవీల్", None, A["flywheel"], (900, 1500), lt, wt(0, "కట్", t0 + 3.0))


# ================================================================== scene 2: turbocharger + intercooler -> intake stroke
def turbo_wheel(ctx, x, y, r, ang, n, col):
    ctx.arc(x, y, r, 0, 2 * PI)
    src(ctx, CAVITY)
    ctx.fill()
    for i in range(n):
        a = ang + 2 * PI * i / n
        ctx.move_to(x + math.cos(a) * r * 0.22, y + math.sin(a) * r * 0.22)
        ctx.curve_to(x + math.cos(a + 0.25) * r * 0.5, y + math.sin(a + 0.25) * r * 0.5,
                     x + math.cos(a + 0.45) * r * 0.8, y + math.sin(a + 0.45) * r * 0.8,
                     x + math.cos(a + 0.65) * r * 0.95, y + math.sin(a + 0.65) * r * 0.95)
        src(ctx, col)
        ctx.set_line_width(6)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    ctx.arc(x, y, r * 0.2, 0, 2 * PI)
    metal(ctx, x - r * 0.2, y - r * 0.2, x + r * 0.2, y + r * 0.2, STEEL_L)


def volute(ctx, x, y, r, outlet_dir, col, hot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.move_to(r * 1.32, 0)
    for i in range(1, 41):
        a = 2 * PI * i / 40
        rad = r * (1.05 + 0.27 * (1 - i / 40))
        ctx.line_to(math.cos(a) * rad, math.sin(a) * rad)
    ctx.line_to(r * 1.32, 0)
    ctx.close_path()
    metal(ctx, -r, -r, r, r, col, elw=2)
    if hot > 0:
        g = cairo.RadialGradient(0, 0, r * 0.4, 0, 0, r * 1.4)
        g.add_color_stop_rgba(0, *HOT, 0.0)
        g.add_color_stop_rgba(1, *HOT, 0.45 * hot)
        ctx.set_source(g)
        ctx.arc(0, 0, r * 1.35, 0, 2 * PI)
        ctx.fill()
    ctx.restore()


TX, TY, TR = 560, 520, 105  # compressor centre; turbine at TX+300


def s2(ctx, lt, d, ov):
    ctx.set_source_surface(cached("bg", background), 0, 0)
    ctx.paint()
    t_inl = wt(1, "ఇంటేక్", d * 0.75)
    keys = [(0, 300), (t_inl - 2.6, 720 + 120), (t_inl - 0.5, 720 + 720), (d, 720 + 720 + 175)]
    phi = keyed(lt, keys)
    z = 1.0 + 0.03 * eio(lt / d)
    ctx.save()
    cam(ctx, z, 540, 960)
    cx, cy, S = 560, 1520, 64
    # pipes (drawn before the components)
    p_in = Path([(TX, 120), (TX, TY - TR * 0.15)])
    p_hot = Path([(TX - TR * 1.3, TY), (250, TY), (190, TY + 60), (190, 700)])
    p_cold = Path([(190, 1090), (190, 1130), (250, 1165), (cx - 2.6 * S, cy - 6.68 * S)])
    p_exh = Path([(cx + 2.6 * S, cy - 6.68 * S), (TX + 300 + 30, cy - 6.68 * S), (TX + 300 + 30, TY + TR * 1.2)])
    p_out = Path([(TX + 300 + TR * 0.1, TY - TR * 0.2), (TX + 300 + 140, TY - 200), (1100, TY - 260)])
    for pth in (p_in, p_hot, p_cold, p_exh, p_out):
        pipe(ctx, pth, 46)
    # intercooler (cross-flow)
    icx0, icy0, icx1, icy1 = 95, 700, 285, 1090
    rr(ctx, icx0, icy0, icx1 - icx0, icy1 - icy0, 12)
    metal(ctx, icx0, icy0, icx1, icy1, ALU, elw=2)
    for k in range(int((icy1 - icy0 - 40) / 12)):
        yy = icy0 + 20 + k * 12
        ctx.move_to(icx0 + 14, yy)
        ctx.line_to(icx1 - 14, yy)
    src(ctx, c("2D3A47"))
    ctx.set_line_width(4)
    ctx.stroke()
    for k in range(5):  # outside cooling air sweeping across
        yy = icy0 + 50 + k * 75
        xx = icx0 - 80 + ((lt * 140 + k * 37) % 360)
        ctx.move_to(xx, yy)
        ctx.line_to(xx + 50, yy)
        src(ctx, CYAN_L, 0.5)
        ctx.set_line_width(3)
        ctx.stroke()
        arrow_head(ctx, xx + 56, yy, 0, 9, CYAN_L, 0.6)
    p_ic = Path([(190, 700), (190, 1090)])
    # flows
    spin = lt * 7.0
    flow(ctx, p_in, lt, 260, 46, CYAN_L, 7)
    flow(ctx, p_hot, lt, 300, 42, c("FFC48A"), 7)
    flow(ctx, p_ic, lt, 240, 34, mix(c("FFC48A"), CYAN, 0.6), 6, jitter=40, seed=2)
    flow(ctx, p_cold, lt, 300, 40, CYAN, 7)
    ex_on = 1.0
    flow(ctx, p_exh, lt, 330, 44, c("FF9A5A"), 8, a=ex_on)
    flow(ctx, p_out, lt, 300, 48, SMOKE, 10, a=ex_on)
    # turbo: compressor (cold, aluminium) + turbine (hot) on one shaft
    volute(ctx, TX, TY, TR, 0, ALU)
    volute(ctx, TX + 300, TY, TR, 0, CAST, hot=0.7 + 0.2 * math.sin(lt * 3))
    rr(ctx, TX + TR * 0.9, TY - 34, 300 - TR * 1.8, 68, 10)
    metal(ctx, TX, TY - 34, TX + 300, TY + 34, STEEL)
    ctx.rectangle(TX, TY - 8, 300, 16)
    metal(ctx, TX, TY - 8, TX + 300, TY + 8, STEEL_L, elw=1)
    turbo_wheel(ctx, TX, TY, TR * 0.88, spin, 9, ALU_L)
    turbo_wheel(ctx, TX + 300, TY, TR * 0.88, -spin, 11, c("D99A6A"))
    for k in range(3):  # spin arcs
        a = spin * 0.3 + k * 2.1
        ctx.arc(TX, TY, TR * 1.45, a, a + 0.6)
        src(ctx, CYAN, 0.5)
        ctx.set_line_width(4)
        ctx.stroke()
        ctx.arc(TX + 300, TY, TR * 1.45, -a, -a + 0.6)
        src(ctx, FLAME_O, 0.5)
        ctx.stroke()
    A = cylinder(ctx, cx, cy, S, phi, lt, hl={"valve_in": True})
    ctx.restore()
    dev = lambda x, y: ctx.user_to_device(*_cam_pt(z, 540, 960, x, y))  # noqa: E731
    t_turbo = wt(1, "టర్బో", 1.0)
    callout(ctx, ov, "టర్బైన్", "పొగ వేడితో తిరుగుతుంది", dev(TX + 300, TY + 40), (880, 790), lt, wt(1, "టర్బైన్", t_turbo + 3.5),
            accent=FLAME_O)
    callout(ctx, ov, "కంప్రెసర్ ఇంపెల్లర్", "గాలిని నొక్కుతుంది", dev(TX, TY + 40), (560, 790), lt, wt(1, "ఇంపెల్లర్", t_turbo + 4.5))
    callout(ctx, ov, "ఒకే షాఫ్ట్", None, dev(TX + 150, TY), (730, 300), lt, wt(1, "షాఫ్ట్", t_turbo + 6.0), accent=AMBER)
    callout(ctx, ov, "ఇంటర్‌కూలర్", "గాలిని చల్లబరుస్తుంది", dev(240, 900), (480, 1010), lt, wt(1, "ఇంటర్", t_turbo + 7.5))
    callout(ctx, ov, "ఇంటేక్ వాల్వ్", None, A["valve_in"], (250, 1420), lt, t_inl - 0.3)
    callout(ctx, ov, "బయటి గాలి", None, dev(TX, 160), (300, 150), lt, t_turbo + 0.3, t_turbo + 3.2, accent=CYAN_L)
    stroke_hud(ctx, ov, phi, op=prog(lt, t_inl - 0.6, t_inl), x=120, y=1180)


def _cam_pt(z, cx, cy, x, y):
    return (W / 2 + (x - cx) * z, H / 2 + (y - cy) * z)


# ================================================================== scene 3: compression + injection (close-up)
def gauge(ctx, x, y, r, val, label_col=CYAN):
    ctx.arc(x, y, r, 0, 2 * PI)
    src(ctx, c("0A1219"), 0.9)
    ctx.fill_preserve()
    src(ctx, EDGE, 0.8)
    ctx.set_line_width(3)
    ctx.stroke()
    a0, a1 = PI * 0.75, PI * 2.25
    for i in range(11):
        a = a0 + (a1 - a0) * i / 10
        ctx.move_to(x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78)
        ctx.line_to(x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9)
    src(ctx, WHITE, 0.7)
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.arc(x, y, r * 0.84, a0 + (a1 - a0) * 0.75, a1)
    src(ctx, HOT, 0.8)
    ctx.set_line_width(6)
    ctx.stroke()
    a = a0 + (a1 - a0) * min(1, max(0, val))
    ctx.move_to(x, y)
    ctx.line_to(x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75)
    src(ctx, label_col)
    ctx.set_line_width(5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    ctx.arc(x, y, 8, 0, 2 * PI)
    ctx.fill()


def s3(ctx, lt, d, ov):
    ctx.set_source_surface(cached("bg", background), 0, 0)
    ctx.paint()
    t_inj = wt(2, "ఇంజెక్టర్", d * 0.72)
    t_close = wt(2, "మూసుకున్న", 1.0)
    keys = [(0, 150), (t_close + 0.4, 182), (t_inj - 0.3, 342), (t_inj + 2.0, 359), (d, 360.5)]
    phi = keyed(lt, keys)
    z = 1.0 + 0.04 * eio(lt / d)
    cx, cy, S = 560, 1400, 128
    ctx.save()
    cam(ctx, z, 540, 960)
    # high-pressure fuel line from the pump to the injector
    pump = (120, 230)
    rr(ctx, pump[0] - 70, pump[1] - 55, 140, 110, 14)
    metal(ctx, pump[0] - 70, pump[1] - 55, pump[0] + 70, pump[1] + 55, CAST_L, elw=2)
    ctx.arc(pump[0], pump[1], 30, 0, 2 * PI)
    metal(ctx, pump[0] - 30, pump[1] - 30, pump[0] + 30, pump[1] + 30, STEEL_L)
    ex, ey = cx, cy - 8.9 * S
    fl = Path([(pump[0] + 70, pump[1]), (cx - 120, pump[1]), (cx - 120, ey - 70), (ex, ey - 70), (ex, ey)])
    fl.stroke(ctx, 16, STEEL_L, edge=EDGE)
    fl.stroke(ctx, 7, mix(AMBER, (0, 0, 0), 0.3))
    pulse = prog(lt, t_inj - 1.6, t_inj)
    flow(ctx, fl, lt, 220 + 500 * pulse, 30, AMBER, 4.5, a=0.5 + 0.5 * pulse)
    A = cylinder(ctx, cx, cy, S, phi, lt, hl={"piston": True, "injector": lt > t_inj - 1.0},
                 rings_glow=0.6 * prog(lt, wt(2, "రింగ్స్", d * 0.4), wt(2, "రింగ్స్", d * 0.4) + 0.6))
    ctx.restore()
    # gauges: pressure + temperature follow the compression (V ~ chamber height)
    th = math.radians(phi % 360)
    hgt = (piston_pin(th) - 0.95) - DECK
    hmax = (piston_pin(PI) - 0.95) - DECK
    v = (hmax / max(hgt, 0.1) - 1) / (hmax / 0.1 - 1)
    pval = min(1, (max(0, v)) ** 0.55 * 1.05)
    gauge(ctx, 930, 300, 95, pval)
    gauge(ctx, 930, 560, 95, pval ** 0.8, label_col=HOT)
    ov.append((sprite_text("ప్రెషర్", 34, (200, 240, 255), sw=4, fpath=F_SUB), 930, 420, 1, 1))
    ov.append((sprite_text("వేడి", 34, (255, 190, 160), sw=4, fpath=F_SUB), 930, 680, 1, 1))
    callout(ctx, ov, "ఇంటేక్ వాల్వ్ మూసుకుంది", None, A["valve_in"], (300, 560), lt, t_close - 0.2, t_close + 3.0)
    callout(ctx, ov, "పిస్టన్", "అల్యూమినియం అల్లాయ్ క్రౌన్", A["piston"], (250, 1330), lt, wt(2, "పిస్టన్", 2.0), accent=ALU_L)
    callout(ctx, ov, "కంప్రెషన్ రింగ్స్", "గాలి లీక్ కాకుండా సీల్", A["rings"], (870, 1180), lt, wt(2, "రింగ్స్", d * 0.4),
            accent=COPPER)
    callout(ctx, ov, "హై-ప్రెషర్ పంప్", None, (120, 300), (300, 410), lt, wt(2, "హై", t_inj - 2.0), accent=AMBER)
    callout(ctx, ov, "మల్టీ-హోల్ ఇంజెక్టర్", "ఫైన్ మిస్ట్ స్ప్రే", A["injector"], (300, 700), lt, wt(2, "మల్టీ", t_inj - 0.8),
            accent=AMBER)
    stroke_hud(ctx, ov, phi, x=120, y=1000)


# ================================================================== scene 4: power stroke -> crankshaft
def s4(ctx, lt, d, ov):
    ctx.set_source_surface(cached("bg", background), 0, 0)
    ctx.paint()
    t_rod = wt(3, "కనెక్టింగ్", d * 0.45)
    t_cw = wt(3, "కౌంటర్", d * 0.78)
    T2 = t_cw - 1.2
    TI = wt(3, "మండి", 2.6)  # ignition synced to the word
    keys = [(0, 345), (TI, 361), (TI + 0.25, 366), (t_rod + 1.0, 535), (T2, 560), (T2 + 1.0, 600), (d, 600 + (d - T2 - 1) * 330)]
    phi = keyed(lt, keys)
    if lt < T2 + 0.6:
        z = 1.0 + 0.04 * eio(lt / T2)
        shake = 8 * math.exp(-max(0, lt - TI) * 6) * math.sin(lt * 70) if lt > TI else 0
        ctx.save()
        cam(ctx, z, 540 + shake, 960)
        A = cylinder(ctx, 560, 1380, 120, phi, lt, hl={"rod": lt > t_rod - 0.3}, cw_arcs=prog(lt, t_rod, t_rod + 0.5))
        ctx.restore()
        # flash
        fl = math.exp(-max(0, lt - TI - 0.08) * 5) * (lt > TI)
        if fl > 0.01:
            ctx.save()
            ctx.identity_matrix()
            g = cairo.RadialGradient(A["chamber"][0], A["chamber"][1], 10, A["chamber"][0], A["chamber"][1], 700)
            g.add_color_stop_rgba(0, *FLAME_Y, 0.55 * fl)
            g.add_color_stop_rgba(1, *FLAME_O, 0)
            ctx.set_source(g)
            ctx.paint()
            ctx.restore()
        # downward force arrows on the crown during the power stroke
        if 365 < phi % 720 < 520:
            fa = 1 - prog(phi % 720, 470, 520)
            px, py = A["piston"]
            for dx in (-90, 0, 90):
                ctx.move_to(px + dx, py - 150)
                ctx.line_to(px + dx, py - 60)
                src(ctx, FLAME_Y, 0.9 * fa)
                ctx.set_line_width(8)
                ctx.stroke()
                arrow_head(ctx, px + dx, py - 52, PI / 2, 18, FLAME_Y, 0.9 * fa)
        callout(ctx, ov, "సెల్ఫ్-ఇగ్నిషన్", "స్పార్క్ ప్లగ్ లేదు", A["chamber"], (300, 300), lt, TI + 0.2, t_rod - 0.5,
                accent=FLAME_O)
        callout(ctx, ov, "కనెక్టింగ్ రాడ్", "ఫోర్జ్డ్ స్టీల్", A["rod"], (250, 1250), lt, t_rod)
        callout(ctx, ov, "క్రాంక్‌షాఫ్ట్", "పైకి-కిందికి కదలిక • రొటేషన్", A["crankc"], (850, 1650), lt, wt(3, "రొటేషన్", t_rod + 2.0),
                accent=AMBER)
        stroke_hud(ctx, ov, phi, x=120, y=560)
        if lt > T2:
            src(ctx, BG_B, prog(lt, T2, T2 + 0.6))
            ctx.paint()
    if lt > T2:
        layer = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        lc = cairo.Context(layer)
        lc.set_source_surface(cached("bg", background), 0, 0)
        lc.paint()
        z = 1.25 - 0.1 * eio(prog(lt, T2, d))
        cam(lc, z, 520, 1150)
        A = inline4(lc, 470, 1150, 70, phi, lt)
        ctx.set_source_surface(layer, 0, 0)
        ctx.paint_with_alpha(prog(lt, T2 + 0.2, T2 + 0.8))
        callout(ctx, ov, "కౌంటర్‌వెయిట్లు", "తిరుగుడును బ్యాలెన్స్ చేస్తాయి", A["crank"], (540, 1560), lt, t_cw, accent=AMBER)
        stroke_hud(ctx, ov, phi, op=0.0)


# ================================================================== scene 5: exhaust, cooling, lubrication
def radiator(ctx, x0, y0, x1, y1, fan_ang):
    rr(ctx, x0, y0, x1 - x0, y1 - y0, 10)
    metal(ctx, x0, y0, x1, y1, ALU, elw=2)
    for k in range(int((x1 - x0 - 24) / 10)):
        xx = x0 + 12 + k * 10
        ctx.move_to(xx, y0 + 30)
        ctx.line_to(xx, y1 - 30)
    src(ctx, c("2D3A47"))
    ctx.set_line_width(3)
    ctx.stroke()
    fx, fy = (x0 + x1) / 2, (y0 + y1) / 2
    ctx.arc(fx, fy, (x1 - x0) * 0.42, 0, 2 * PI)
    src(ctx, CAVITY, 0.7)
    ctx.fill()
    for i in range(5):
        a = fan_ang + i * 2 * PI / 5
        ctx.save()
        ctx.translate(fx, fy)
        ctx.rotate(a)
        ctx.move_to(0, 0)
        ctx.curve_to(20, -14, 60, -16, (x1 - x0) * 0.38, -2)
        ctx.curve_to(60, 14, 20, 12, 0, 0)
        metal(ctx, 0, -10, 60, 10, STEEL_L, elw=1)
        ctx.restore()
    ctx.arc(fx, fy, 12, 0, 2 * PI)
    src(ctx, STEEL_D)
    ctx.fill()


def s5(ctx, lt, d, ov):
    ctx.set_source_surface(cached("bg", background), 0, 0)
    ctx.paint()
    t_oil = wt(4, "ఆయిల్", d * 0.45)
    t_cool = wt(4, "కూలెంట్", d * 0.7)
    keys = [(0, 540), (wt(4, "టర్బో", 3.0) + 0.5, 715), (t_oil, 760), (d, 760 + (d - t_oil) * 300)]
    phi = keyed(lt, keys)
    cx, cy, S = 470, 1360, 92
    z = 1.0 + 0.03 * eio(lt / d)
    ctx.save()
    cam(ctx, z, 540, 960)
    # coolant loop: jacket top -> thermostat -> radiator top ; radiator bottom -> pump -> jacket bottom
    rx0, ry0, rx1, ry1 = 870, 520, 1040, 1150
    jt = (cx + 1.85 * S, cy + (DECK + 0.4) * S)
    jb = (cx + 1.85 * S, cy + (-2.7) * S)
    top_hose = Path([jt, (jt[0] + 70, jt[1]), (jt[0] + 70, ry0 + 60), (rx0, ry0 + 60)])
    bot_hose = Path([(rx0, ry1 - 60), (jb[0] + 70, ry1 - 60), (jb[0] + 70, jb[1]), jb])
    ca = prog(lt, t_cool - 0.4, t_cool + 0.4)
    for hp in (top_hose, bot_hose):
        pipe(ctx, hp, 30)
    radiator(ctx, rx0, ry0, rx1, ry1, lt * 6 * (0.3 + 0.7 * ca))
    flow(ctx, top_hose, lt, 150, 34, COOL_L, 6, a=0.25 + 0.75 * ca)
    flow(ctx, bot_hose, lt, 150, 34, COOL, 6, a=0.25 + 0.75 * ca)
    rp = Path([(rx0 + 40, ry0 + 40), (rx0 + 40, ry1 - 40), (rx1 - 40, ry1 - 40), (rx1 - 40, ry0 + 40)])
    flow(ctx, Path([(rx0 + 85, ry0 + 50), (rx0 + 85, ry1 - 50)]), lt, 120, 40, mix(COOL_L, COOL, 0.6), 5, a=ca)
    th_x, th_y = jt[0] + 70, (jt[1] + ry0 + 60) / 2
    rr(ctx, th_x - 22, th_y - 22, 44, 44, 8)
    metal(ctx, th_x - 22, th_y - 22, th_x + 22, th_y + 22, COPPER)
    # exhaust out to the turbo
    exs = (cx + 2.4 * S, cy - 6.68 * S)
    ex_p = Path([exs, (exs[0] + 110, exs[1]), (exs[0] + 110, 260)])
    pipe(ctx, ex_p, 44)
    el = 1.0 if (phi % 720) >= 500 or (phi % 720) < 20 else 0.25
    flow(ctx, ex_p, lt, 260, 44, SMOKE, 9, a=el)
    arrow_head(ctx, exs[0] + 110, 240, -PI / 2, 22, SMOKE, 0.9)
    A = cylinder(ctx, cx, cy, S, phi, lt, hl={"valve_ex": lt < t_oil})
    # oil: pump in the sump -> gallery up the left wall -> main bearing + up to the camshaft
    oa = prog(lt, t_oil - 0.3, t_oil + 0.5)
    pump = (cx - 1.4 * S, cy + 2.2 * S)
    gal = Path([pump, (cx - 2.45 * S, cy + 1.2 * S), (cx - 2.45 * S, cy - 0.9 * S), (cx - 2.4 * S, cy - 3.5 * S),
                (cx - 2.4 * S, cy - 7.3 * S), (cx - 0.55 * S, cy - 7.3 * S)])
    bear = Path([(cx - 2.45 * S, cy + 0.15 * S), (cx - 0.5 * S, cy + 0.15 * S), (cx, cy)])
    gal.stroke(ctx, lw(ctx, 10), mix(OIL, (0, 0, 0), 0.5), a=oa)
    bear.stroke(ctx, lw(ctx, 8), mix(OIL, (0, 0, 0), 0.5), a=oa)
    flow(ctx, gal, lt, 220, 36, OIL_L, 5.5, a=oa)
    flow(ctx, bear, lt, 180, 30, OIL_L, 5, a=oa)
    gear(ctx, pump[0], pump[1], 26, 9, lt * 5, col=COPPER, hole=False)
    ctx.restore()
    dev = lambda x, y: _cam_pt(z, 540, 960, x, y)  # noqa: E731
    callout(ctx, ov, "ఎగ్జాస్ట్ వాల్వ్", None, A["valve_ex"], (820, 300), lt, 0.4, t_oil - 0.3, accent=HOT)
    callout(ctx, ov, "పొగ టర్బోకు", None, dev(exs[0] + 110, 330), (600, 170), lt, wt(4, "టర్బో", 3.0) - 0.4, t_oil, accent=SMOKE)
    callout(ctx, ov, "ఆయిల్ పంప్", "గ్యాలరీల ద్వారా ఆయిల్", dev(*pump), (250, 1720 - 140), lt, t_oil, accent=OIL)
    callout(ctx, ov, "రాపిడి తగ్గింపు", "బేరింగ్స్ • క్యామ్", dev(cx - 0.5 * S, cy - 7.3 * S), (230, 380), lt,
            wt(4, "రాపిడి", t_oil + 1.5), accent=OIL)
    callout(ctx, ov, "రేడియేటర్ + ఫ్యాన్", None, dev(rx0 + 85, ry0 + 300), (800, 1270), lt, wt(4, "రేడియేటర్", t_cool + 1.0),
            accent=COOL)
    callout(ctx, ov, "థర్మోస్టాట్", None, dev(th_x, th_y), (720, 420), lt, wt(4, "థర్మో", t_cool + 2.5),
            accent=COPPER)
    callout(ctx, ov, "కూలెంట్ లూప్", "వేడిని కంట్రోల్", A["jacket"], (250, 900), lt, t_cool, accent=COOL)
    stroke_hud(ctx, ov, phi, op=1 - prog(lt, t_oil - 0.5, t_oil), x=120, y=640)


# ================================================================== scene 6: flywheel, timing gears, closing
def flywheel_face(ctx, x, y, r, ang):
    gear(ctx, x, y, r, 72, ang, col=STEEL, tooth=r * 0.035, hole=False)
    ctx.arc(x, y, r * 0.82, 0, 2 * PI)
    metal(ctx, x - r, y - r, x + r, y + r, STEEL_D)
    ctx.arc(x, y, r * 0.62, 0, 2 * PI)
    metal(ctx, x - r, y - r, x + r, y + r, STEEL)
    for i in range(8):
        a = ang + 2 * PI * i / 8
        ctx.arc(x + math.cos(a) * r * 0.72, y + math.sin(a) * r * 0.72, r * 0.035, 0, 2 * PI)
        src(ctx, CAVITY)
        ctx.fill()
    for i in range(6):
        a = ang + 2 * PI * i / 6 + 0.3
        ctx.arc(x + math.cos(a) * r * 0.32, y + math.sin(a) * r * 0.32, r * 0.05, 0, 2 * PI)
        metal(ctx, x - 5, y - 5, x + 5, y + 5, STEEL_L, elw=1)
    ctx.arc(x, y, r * 0.18, 0, 2 * PI)
    metal(ctx, x - r * 0.2, y - r * 0.2, x + r * 0.2, y + r * 0.2, STEEL_L)
    ctx.move_to(x + math.cos(ang) * r * 0.2, y + math.sin(ang) * r * 0.2)
    ctx.line_to(x + math.cos(ang) * r * 0.6, y + math.sin(ang) * r * 0.6)
    src(ctx, AMBER, 0.9)
    ctx.set_line_width(5)
    ctx.stroke()


def driveline(ctx, y, ang, t):
    # engine block stub
    rr(ctx, 40, y - 120, 230, 240, 16)
    metal(ctx, 40, y - 120, 270, y + 120, CAST, hatch=True)
    # flywheel (side) with moving shading
    ctx.rectangle(272, y - 150, 34, 300)
    g = cairo.LinearGradient(0, y - 150, 0, y + 150)
    for k in range(13):
        f = k / 12
        v = 0.5 + 0.5 * math.sin(2 * PI * f * 3 - ang * 2)
        g.add_color_stop_rgb(f, *mix(STEEL_D, STEEL_L, v))
    ctx.set_source(g)
    ctx.fill()
    # clutch bell + gearbox
    poly(ctx, [(308, y - 140), (400, y - 110), (400, y + 110), (308, y + 140)])
    metal(ctx, 308, y - 140, 400, y + 140, ALU)
    rr(ctx, 400, y - 105, 260, 210, 14)
    metal(ctx, 400, y - 105, 660, y + 105, ALU, elw=2)
    rr(ctx, 418, y - 88, 224, 176, 10)
    src(ctx, CAVITY, 0.85)
    ctx.fill()
    gear(ctx, 480, y - 30, 38, 14, ang, col=STEEL_L, hole=False)
    gear(ctx, 480 + 76, y - 30, 38, 14, -ang + PI / 14, col=STEEL, hole=False)
    gear(ctx, 590, y + 40, 30, 11, ang * 1.3, col=COPPER, hole=False)
    # propeller shaft with rotating stripes
    ctx.rectangle(660, y - 16, 420, 32)
    g = cairo.LinearGradient(0, y - 16, 0, y + 16)
    for k in range(9):
        f = k / 8
        g.add_color_stop_rgb(f, *mix(STEEL_D, STEEL_L, 0.5 + 0.5 * math.cos(PI * f * 2 - ang * 3)))
    ctx.set_source(g)
    ctx.fill()
    for xx in range(680, 1080, 60):
        off = (ang * 25) % 60
        ctx.move_to(xx + off, y - 16)
        ctx.line_to(xx + off - 12, y + 16)
    src(ctx, WHITE, 0.25)
    ctx.set_line_width(3)
    ctx.stroke()


def s6(ctx, lt, d, ov):
    ctx.set_source_surface(cached("bg", background), 0, 0)
    ctx.paint()
    t_tim = wt(5, "క్యామ్", d * 0.4)
    t_end = wt(5, "ఇదే", d * 0.7)
    ang = lt * 2.2
    if lt < t_tim + 0.6:
        z = 1.0 + 0.04 * eio(lt / t_tim)
        ctx.save()
        cam(ctx, z, 540, 960)
        # warm rim light behind the flywheel
        g = cairo.RadialGradient(540, 700, 150, 540, 700, 520)
        g.add_color_stop_rgba(0, *AMBER, 0.0)
        g.add_color_stop_rgba(0.75, *AMBER, 0.22)
        g.add_color_stop_rgba(1, *AMBER, 0)
        ctx.set_source(g)
        ctx.paint()
        flywheel_face(ctx, 540, 700, 330, ang)
        for k in range(3):
            a = ang * 0.5 + k * 2.1
            ctx.arc(540, 700, 380, a, a + 0.7)
            src(ctx, AMBER, 0.6)
            ctx.set_line_width(5)
            ctx.stroke()
        driveline(ctx, 1330, ang, lt)
        for k in range(4):  # power arrows along the driveline
            xx = 300 + ((lt * 260 + k * 200) % 800)
            arrow_head(ctx, xx, 1500, 0, 16, AMBER, 0.8)
        ctx.restore()
        callout(ctx, ov, "ఫ్లైవీల్", "బరువైన స్టీల్ చక్రం", (540 + 230, 700 - 230), (820, 220), lt, wt(5, "ఫ్లైవీల్", 1.0), accent=AMBER)
        callout(ctx, ov, "రింగ్ గేర్", "స్టార్టర్ మోటార్ కోసం", (540 - 330 * 0.7, 700 + 330 * 0.7), (230, 1080), lt,
                wt(5, "ఫ్లైవీల్", 1.0) + 1.0)
        callout(ctx, ov, "గేర్‌బాక్స్", None, (530, 1330), (560, 1150), lt, wt(5, "గేర్‌బాక్స్", 4.0))
        callout(ctx, ov, "క్లచ్", None, (355, 1330), (230, 1560), lt, wt(5, "గేర్‌బాక్స్", 4.0) + 0.4)
        callout(ctx, ov, "ప్రొపెల్లర్ షాఫ్ట్", None, (900, 1330), (850, 1580), lt, wt(5, "గేర్‌బాక్స్", 4.0) + 0.8)
        if lt > t_tim:
            src(ctx, BG_B, prog(lt, t_tim, t_tim + 0.6))
            ctx.paint()
    if t_tim < lt < t_end + 0.6:
        layer = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        lc = cairo.Context(layer)
        lc.set_source_surface(cached("bg", background), 0, 0)
        lc.paint()
        z = 1.0 + 0.04 * eio(prog(lt, t_tim, t_end))
        cam(lc, z, 540, 960)
        # timing chain: crank sprocket (r) and cam sprocket (2r) -> cam turns at half speed
        cxs, cys, r1 = 540, 1300, 95
        cxc, cyc, r2 = 540, 620, 190
        a = ang * 1.6
        rc, rk = r2 * 1.07, r1 * 1.12
        a0 = math.asin((rc - rk) / (cys - cyc))
        loop = [(cxc + rc * math.cos(q), cyc + rc * math.sin(q)) for q in np.linspace(a0, -PI - a0, 50)]
        loop += [(cxs + rk * math.cos(q), cys + rk * math.sin(q)) for q in np.linspace(PI - a0, a0, 30)]
        lp = Path(loop + [loop[0]])
        lp.stroke(lc, 14, STEEL_D, edge=c("0A1015"))
        gear(lc, cxc, cyc, r2, 36, a / 2, col=STEEL)
        gear(lc, cxs, cys, r1, 18, a, col=STEEL_L)
        flow(lc, lp, lt, -r1 * 1.12 * 1.6 * 2.2, 24, STEEL_L, 3.5, a=0.9)
        for (gx, gy, rad, aa) in ((cxc, cyc, r2, a / 2), (cxs, cys, r1, a)):
            glow_dot(lc, gx + math.cos(aa - PI / 2) * rad * 0.82, gy + math.sin(aa - PI / 2) * rad * 0.82, 9, AMBER)
        ctx.set_source_surface(layer, 0, 0)
        ctx.paint_with_alpha(prog(lt, t_tim + 0.2, t_tim + 0.8) * (1 - prog(lt, t_end, t_end + 0.6)))
        callout(ctx, ov, "క్యామ్ గేర్", "క్రాంక్ కంటే సగం వేగం", (540 + 150, 620 - 120), (820, 250), lt, t_tim + 0.6, t_end - 0.2,
                accent=AMBER)
        callout(ctx, ov, "క్రాంక్ గేర్", None, (540 + 70, 1300 + 60), (830, 1500), lt, t_tim + 1.2, t_end - 0.2)
        if t_tim + 1.8 < lt < t_end:
            p = prog(lt, t_tim + 1.8, t_tim + 2.3)
            ov.append((sprite_text("2 : 1", 120, (255, 255, 255), glow=(255, 176, 32)), 220, 960, p, back_out(p)))
            ov.append((sprite_text("టైమింగ్", 46, (255, 210, 140), sw=4, fpath=F_SUB), 220, 1060, p, 1))
    if lt > t_end:
        layer = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        lc = cairo.Context(layer)
        lc.set_source_surface(cached("bg", background), 0, 0)
        lc.paint()
        g = cairo.RadialGradient(540, 900, 100, 540, 900, 700)
        g.add_color_stop_rgba(0, *AMBER, 0.18)
        g.add_color_stop_rgba(1, *AMBER, 0)
        lc.set_source(g)
        lc.paint()
        z = 0.85 + 0.05 * eio(prog(lt, t_end, d))
        cam(lc, z, 520, 900)
        inline4(lc, 480, 1060, 72, lt * 330, lt)
        ctx.set_source_surface(layer, 0, 0)
        ctx.paint_with_alpha(prog(lt, t_end + 0.1, t_end + 0.8))
        p = prog(lt, t_end + 0.4, t_end + 1.0)
        ov.append((sprite_text("లారీ ఇంజిన్", 92, (255, 255, 255), glow=(255, 176, 32)), W / 2, 1380, p, back_out(p)))
        p2 = prog(lt, t_end + 0.8, t_end + 1.4)
        ov.append((sprite_text("అసలు ఇంజనీరింగ్!", 80, (255, 210, 120), glow=(255, 120, 30)), W / 2, 1490, p2, back_out(p2)))
        p3 = prog(lt, t_end + 1.6, t_end + 2.2)
        ov.append((sprite_text("ఇంటేక్ • కంప్రెషన్ • పవర్ • ఎగ్జాస్ట్", 40, (170, 230, 250), sw=4, fpath=F_SUB), W / 2, 200, p3, 1))


SHOTS = [s1, s2, s3, s4, s5, s6]
XF = 0.4


# ================================================================== renderer
class Renderer:
    def __init__(self):
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
        self.vig = (1 - 0.35 * np.clip(r - 0.3, 0, 1) ** 1.4)[..., None].astype(np.float32)

    def layer(self, k, t):
        _, st, en = SCENES[k]
        ctx = cairo.Context(self.surf)
        ctx.set_source_rgb(0, 0, 0)
        ctx.paint()
        ov = []
        SHOTS[k](ctx, t - st, en - st, ov)
        self.surf.flush()
        a = np.ndarray((H, W, 4), np.uint8, self.surf.get_data())[..., [2, 1, 0]].astype(np.float32) / 255.0
        return a, ov

    def frame(self, t):
        k = max(i for i, s in enumerate(SCENES) if s[1] <= t) if t > 0 else 0
        a, ov = self.layer(k, t)
        if k > 0 and t < SCENES[k][1] + XF:
            m = eio((t - SCENES[k][1]) / XF)
            b, ovb = self.layer(k - 1, t)
            # cyan scan-line wipe from top to bottom
            ys = np.arange(H, dtype=np.float32)[:, None, None]
            edge = m * (H + 120) - 60
            mask = np.clip((edge - ys) / 60.0, 0, 1)
            a = b * (1 - mask) + a * mask
            band = np.exp(-((ys - edge) / 14.0) ** 2) * (1 - abs(2 * m - 1))
            a = a + band * np.array(CYAN, np.float32) * 0.9
            ov = ov if m > 0.5 else ovb
        a = a * self.vig
        for sp, x, y, op, sc in ov:
            a = overlay(a, sp, x, y, op, sc)
        for (t0, t1, txt) in SUBS:
            if t0 <= t < t1:
                p = prog(t, t0, t0 + 0.15)
                op = min(1, p * 2) * (1 - prog(t, t1 - 0.1, t1))
                a = overlay(a, sprite_sub(txt), W / 2, 1760, op, 0.94 + 0.06 * eout(p))
                break
        a = a * min(1.0, 0.2 + 0.8 * prog(t, 0, 0.5)) * (1 - prog(t, TOTAL - 0.8, TOTAL))
        return np.clip(a, 0, 1)


def worker(ids, bounds, outdir):
    R = Renderer()
    for i in ids:
        tmp = f"{outdir}/tmp_{i:02d}.mp4"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", tmp]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in range(bounds[i], bounds[i + 1]):
            p.stdin.write((R.frame(f / FPS) * 255 + 0.5).astype(np.uint8).tobytes())
        p.stdin.close()
        p.wait()
        os.rename(tmp, f"{outdir}/chunk_{i:02d}.mp4")
        print("chunk", i, "done", flush=True)


def write_srt(path):
    def ts(x):
        h, r = divmod(x, 3600)
        m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}"
    with open(path, "w") as fh:
        for i, (a, b, txt) in enumerate(SUBS, 1):
            fh.write(f"{i}\n{ts(a)} --> {ts(b)}\n{txt}\n\n")


if __name__ == "__main__":
    if sys.argv[1:2] == ["still"]:
        R = Renderer()
        for tt in sys.argv[2:]:
            Image.fromarray((R.frame(float(tt)) * 255).astype(np.uint8)).save(f"{SCRATCH}/e_{tt}.png")
        sys.exit()
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    NCH = 24
    outdir = f"{ROOT}/build/chunks"
    os.makedirs(outdir, exist_ok=True)
    nframes = int(round(TOTAL * FPS))
    bounds = np.linspace(0, nframes, NCH + 1).astype(int)
    todo = [i for i in range(NCH) if not os.path.exists(f"{outdir}/chunk_{i:02d}.mp4")]
    procs = [Process(target=worker, args=(todo[k::nw], bounds, outdir)) for k in range(nw)]
    for p in procs:
        p.start()
    for p in procs:
        p.join()
    with open(f"{outdir}/list.txt", "w") as fh:
        for i in range(NCH):
            fh.write(f"file 'chunk_{i:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{outdir}/list.txt", "-c", "copy",
                    f"{ROOT}/build/video_noaudio.mp4"], check=True)
    write_srt(f"{ROOT}/Lorry_Engine_Telugu.srt")
    print("done", TOTAL)
