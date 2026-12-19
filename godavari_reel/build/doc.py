"""Godavari / Sabari / Sileru river-belt documentary reel (9:16).
Semi-realistic editorial painting style: layered hazy agency hills, forest canopy texture, crystal river water,
concrete bridges, country boats and riverside people. One visual cut per scene (12-14 s), continuous camera moves,
small place labels and clean Telugu subtitles."""
import math
import zlib
import os
import subprocess
import sys
from multiprocessing import Process

import cairo
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/home/user/Saianu/maredumilli_reel/build")
from common import font, text_sprite, overlay  # noqa: E402

W, H, FPS = 1080, 1920, 30
ROOT = "/home/user/Saianu/godavari_reel"
FONTS = "/home/user/Saianu/maredumilli_reel/fonts"
F_SUB = f"{FONTS}/NotoSansTelugu%5Bwdth,wght%5D.ttf"
F_HEAD = f"{FONTS}/Ramabhadra-Regular.ttf"
PI = math.pi


def c(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, a, b):
    return cl((t - a) / (b - a)) if b > a else float(t >= a)


def eio(x):
    x = cl(x)
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ timeline
VO_LEN = [12.28, 13.09, 10.37, 11.39, 11.81, 12.36, 13.24]
LEAD, TAIL = 0.25, 0.35
SCENES = []
_t = 0.0
for _k, _d in enumerate(VO_LEN):
    SCENES.append((_k, _t, _t + _d + LEAD + TAIL))
    _t += _d + LEAD + TAIL
TOTAL = _t

SENT = [
    [(0.08, "ఒక నది కొండల్లో పుడితే... సరిహద్దులు ఆపుతాయా?"), (3.52, "లేదు! ఆంధ్ర, ఛత్తీస్‌గఢ్, ఒడిశా..."), (6.48, "పక్కనే తెలంగాణ కనెక్టివిటీ."),
     (8.48, "ఈ బెల్ట్‌లోని వంతెనలు, నీటి ప్రవాహం..."), (11.04, "మూడు నిమిషాల్లో చూద్దాం."), (12.32, None)],
    [(0.14, "చింతూరు, ఛట్టి పరిసరాల్లో"), (2.16, "నదుల మీద కట్టిన వంతెనలు దూరాలను తగ్గించాయి."), (5.36, "ఛత్తీస్‌గఢ్ వైపు, ఒడిశా వైపు కనెక్టివిటీ పెరగడంతో..."),
     (8.88, "సంతలు, వాహనాలు, మనుషుల రాకపోకలు వేగంగా మారాయి."), (12.9, None)],
    [(0.16, "భద్రాచలం వంతెన కింద నుండి సాగే గోదావరి ప్రవాహం ఒకవైపు."), (4.32, "ఆ నీరు ఊళ్లకు ఆధారం, రవాణాకు దారి..."),
     (7.56, "కిందకు సాగే కొద్దీ మరింత బలపడుతుంది."), (10.35, None)],
    [(0.08, "ఇక్కడే అసలు వింత!"), (1.84, "కొండల మధ్య నుండి వచ్చే సీలేరు,"), (4.08, "మరోవైపు నుండి సాగే శబరి..."),
     (6.08, "కలిసే చోట నీటి రంగు, వేగం మారుతూ..."), (9.12, "రెండు ధారలు ఒక్కటిగా కలుస్తాయి."), (11.45, None)],
    [(0.08, "ఈ నీటిని ఒడ్డున ఉన్న ఊళ్లు రోజూ వాడుకుంటాయి."), (3.48, "తాగునీరు, బిందెలతో మోసుకురావడం,"), (6.0, "రాళ్ల మీద బట్టలు ఉతుక్కోవడం,"),
     (7.81, "పక్కనే ఉన్న పొలాల్లో పంటలు..."), (9.84, "నది జీవనాడిగా మారుతుంది."), (11.85, None)],
    [(0.16, "నీటి మీదే ప్రయాణం కూడా."), (2.32, "చిన్న పడవలు ఒడ్డు నుండి ఒడ్డుకు"), (4.56, "మనుషులను, సరుకులను దాటిస్తాయి."),
     (6.96, "అక్కడి నుండి శబరి... కూనవరం వద్ద గోదావరిలో కలిసి,"), (10.64, "పోచవరం వైపు సాగుతుంది."), (12.33, None)],
    [(0.08, "పోచవరం దాటిన తర్వాత పాపికొండల కొండల మధ్య బోటింగ్..."), (4.12, "రెండు వైపులా పచ్చని గోడలు, మధ్యలో నిశ్శబ్ద ప్రవాహం."),
     (8.37, "అక్కడి నుండి ప్రాజెక్టులు, రాజమండ్రి దాటి..."), (11.15, "చివరికి సముద్రంలో కలుస్తుంది."), (13.3, None)],
]
SUBS = []
for _k, _st, _en in SCENES:
    L = SENT[_k]
    for (a, txt), (b, _) in zip(L[:-1], L[1:]):
        SUBS.append((_st + LEAD + a, _st + LEAD + b - 0.05, txt))


def V(x):
    """VO time -> scene-local time"""
    return LEAD + x


# ------------------------------------------------------------------ palette
SKY_T, SKY_H = c("8FBEDD"), c("F4E3BE")
HAZE = c("C9DCD6")
FAR1, FAR2 = c("9DB9B0"), c("7FA596")
MID, MID_L, MID_D = c("4E8A49"), c("6EA35A"), c("356B37")
NEAR, NEAR_L, NEAR_D = c("2E6A33"), c("5C9A47"), c("1F4C26")
CANOPY = [c("2F6B33"), c("3B7A3A"), c("467F3C"), c("2A5E30"), c("5A9346"), c("4C8A43"), c("6A9F4E")]
W_SKY, W_FAR, W_DEEP = c("9ED6E2"), c("5FBCD0"), c("1D7891")
SILERU, SILERU_D = c("33AFC0"), c("1E8496")
SABARI, SABARI_D = c("7E9A62"), c("5D7A4A")
SAND, SAND_D = c("D8C49A"), c("B8A276")
CONC, CONC_D, CONC_L = c("C9CCC8"), c("8E948F"), c("E6E7E2")
SKIN, SKIN_D = c("9A6646"), c("744A31")
HAIR = c("1B1411")
WOOD, WOOD_D, WOOD_L = c("6E4B2C"), c("3F2A18"), c("94693F")
BRASS, BRASS_D, BRASS_L = c("C99A3A"), c("8A6420"), c("F3D27A")
WHITE = (1, 1, 1)
CYAN = c("4FF0FF")
AMBER = c("F4A226")


# ------------------------------------------------------------------ primitives
def qto(ctx, cx, cy, x, y):
    x0, y0 = ctx.get_current_point()
    ctx.curve_to(x0 + 2 / 3 * (cx - x0), y0 + 2 / 3 * (cy - y0), x + 2 / 3 * (cx - x), y + 2 / 3 * (cy - y), x, y)


def src(ctx, col, a=1.0):
    ctx.set_source_rgba(col[0], col[1], col[2], a)


def ell(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, 2 * PI)
    ctx.restore()


def rr(ctx, x, y, w, h, r):
    r = max(0.1, min(r, w / 2, h / 2))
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


def vgrad(ctx, y0, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, col, *a in stops:
        g.add_color_stop_rgba(o, col[0], col[1], col[2], a[0] if a else 1.0)
    return g


def glow(ctx, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * PI)
    ctx.fill()


def catmull(pts, n=24):
    P = np.array(pts, float)
    P = np.vstack([P[0], P, P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return np.array(out)


class Path:
    def __init__(self, pts, w0, w1, n=30, wfn=None):
        self.p = catmull(pts, n)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(self.p, axis=0).T))]
        self.L = d[-1]
        self.d = d / d[-1]
        tg = np.gradient(self.p, axis=0)
        tg /= np.linalg.norm(tg, axis=1)[:, None]
        self.t = tg
        self.n = np.c_[-tg[:, 1], tg[:, 0]]
        self.w = wfn(self.d) if wfn else w0 + (w1 - w0) * self.d

    def at(self, f):
        i = int(np.clip(np.searchsorted(self.d, f), 0, len(self.d) - 1))
        return self.p[i], self.t[i], self.n[i], self.w[i]

    def poly(self, ctx, k=1.0, f0=0.0, f1=1.0, side=0):
        m = (self.d >= f0) & (self.d <= f1)
        p, nn, w = self.p[m], self.n[m], self.w[m] * k / 2
        if side == 0:
            Lp, Rp = p + nn * w[:, None], p - nn * w[:, None]
        elif side < 0:
            Lp, Rp = p + nn * w[:, None], p
        else:
            Lp, Rp = p, p - nn * w[:, None]
        ctx.move_to(*Lp[0])
        for q in Lp[1:]:
            ctx.line_to(*q)
        for q in Rp[::-1]:
            ctx.line_to(*q)
        ctx.close_path()

    def line(self, ctx, f0=0.0, f1=1.0, off=0.0):
        m = (self.d >= f0) & (self.d <= f1)
        p = self.p[m] + self.n[m] * (off * self.w[m] / 2)[:, None]
        if len(p) < 2:
            return False
        ctx.move_to(*p[0])
        for q in p[1:]:
            ctx.line_to(*q)
        return True


def ridge(xs, y0, amp, seed, rough=1.0):
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 2 * PI, 5)
    u = xs / W
    v = (0.55 * np.sin(u * 2 * PI * 0.8 + ph[0]) + 0.28 * np.sin(u * 2 * PI * 1.9 + ph[1]) +
         0.14 * rough * np.sin(u * 2 * PI * 4.3 + ph[2]) + 0.07 * rough * np.sin(u * 2 * PI * 9.7 + ph[3]) +
         0.035 * rough * np.sin(u * 2 * PI * 21 + ph[4]))
    return y0 - amp * v


def dabs(ctx, rng, n, xr, yfn, rfn, cols, light=0.45, shade=0.35):
    """forest canopy texture: n soft round crowns. yfn(x)->(ymin,ymax) sampling band; rfn(y)->radius"""
    xs = rng.uniform(xr[0], xr[1], n)
    ys = np.empty(n)
    for i, x in enumerate(xs):
        a, b = yfn(x)
        ys[i] = rng.uniform(a, b)
    order = np.argsort(ys)
    ci = rng.integers(0, len(cols), n)
    jit = rng.uniform(-0.05, 0.05, n)
    for i in order:
        x, y = xs[i], ys[i]
        r = rfn(y) * rng.uniform(0.65, 1.35)
        col = tuple(cl(v + jit[i]) for v in cols[ci[i]])
        ctx.arc(x + r * 0.3, y + r * 0.35, r, 0, 2 * PI)
        ctx.set_source_rgba(0.05, 0.12, 0.06, shade)
        ctx.fill()
        ctx.arc(x, y, r, 0, 2 * PI)
        src(ctx, col)
        ctx.fill()
        ctx.arc(x - r * 0.3, y - r * 0.35, r * 0.55, 0, 2 * PI)
        src(ctx, mix(col, c("D9E8A0"), 0.35), light)
        ctx.fill()


def hill(ctx, rng, y0, amp, seed, base, tex, haze=0.0, hazecol=HAZE, ybot=H + 60, r=(8, 14), n=2500, rough=1.0,
         x0=-120, x1=W + 120):
    xs = np.linspace(x0, x1, 240)
    ys = ridge(xs, y0, amp, seed, rough)
    ctx.move_to(xs[0], ybot)
    for x, y in zip(xs, ys):
        ctx.line_to(x, y)
    ctx.line_to(xs[-1], ybot)
    ctx.close_path()
    ctx.save()
    src(ctx, base)
    ctx.fill_preserve()
    ctx.clip()
    if n:
        dabs(ctx, rng, n, (x0, x1), lambda x: (np.interp(x, xs, ys) - 4, ybot),
             lambda y: r[0] + (r[1] - r[0]) * cl((y - y0 + amp) / max(1, ybot - y0 + amp)), tex)
    if haze > 0:
        ctx.rectangle(x0, y0 - amp * 1.2, x1 - x0, ybot)
        ctx.set_source(vgrad(ctx, y0 - amp, ybot, [(0, hazecol, haze), (1, hazecol, haze * 0.55)]))
        ctx.fill()
    ctx.restore()
    return xs, ys


def sky(ctx, top, hor, y1, sun=None, sun_r=60, sun_a=0.9):
    ctx.rectangle(0, 0, W, y1 + 20)
    ctx.set_source(vgrad(ctx, 0, y1, [(0, top), (1, hor)]))
    ctx.fill()
    if sun:
        glow(ctx, sun[0], sun[1], 520, c("FFE9B8"), 0.55 * sun_a)
        glow(ctx, sun[0], sun[1], 170, c("FFF4D6"), 0.9 * sun_a)
        ctx.arc(sun[0], sun[1], sun_r, 0, 2 * PI)
        src(ctx, c("FFF8E6"), sun_a)
        ctx.fill()


def clouds(ctx, rng, n, y0, y1, a=0.55):
    for _ in range(n):
        x, y, s = rng.uniform(-100, W + 100), rng.uniform(y0, y1), rng.uniform(0.6, 1.4)
        for k in range(9):
            ell(ctx, x + rng.uniform(-120, 120) * s, y + rng.uniform(-14, 14) * s, rng.uniform(50, 110) * s, rng.uniform(14, 26) * s)
            src(ctx, WHITE, a * rng.uniform(0.3, 0.7))
            ctx.fill()


def mist(ctx, u, y, a=0.25, speed=8, seed=0):
    rng = np.random.default_rng(seed)
    for k in range(6):
        x = (rng.uniform(0, W) + u * speed * rng.uniform(0.6, 1.4)) % (W + 600) - 300
        g = cairo.RadialGradient(x, y + rng.uniform(-40, 40), 0, x, y, 1)
        ctx.save()
        ctx.translate(x, y + rng.uniform(-40, 40))
        ctx.scale(rng.uniform(260, 420), rng.uniform(30, 60))
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
        g.add_color_stop_rgba(0, 1, 1, 1, a)
        g.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.set_source(g)
        ctx.arc(0, 0, 1, 0, 2 * PI)
        ctx.fill()
        ctx.restore()


def birds(ctx, u, n, x0, y0, seed=3, s=1.0, col=(0.15, 0.17, 0.16)):
    rng = np.random.default_rng(seed)
    for k in range(n):
        x = x0 + rng.uniform(-120, 120) + u * 40 * s
        y = y0 + rng.uniform(-60, 60) + math.sin(u * 1.5 + k) * 6
        f = math.sin(u * 9 + k * 1.7)
        w = 13 * s * rng.uniform(0.7, 1.2)
        ctx.move_to(x - w, y - 4 * f * s)
        qto(ctx, x - w * 0.4, y - 6 * s, x, y)
        qto(ctx, x + w * 0.4, y - 6 * s, x + w, y - 4 * f * s)
        ctx.set_source_rgba(*col, 0.85)
        ctx.set_line_width(2.4 * s)
        ctx.stroke()


def palm(ctx, x, y, h, lean=0.1, col=c("2E5A2A"), trunk=c("6A5236"), a=1.0, sway=0.0):
    tx, ty = x + lean * h, y - h
    ctx.move_to(x - 6, y)
    ctx.curve_to(x, y - h * 0.5, tx - 4 + lean * 10, ty + h * 0.3, tx - 3, ty)
    ctx.line_to(tx + 3, ty)
    ctx.curve_to(tx + 4 + lean * 10, ty + h * 0.3, x + 6, y - h * 0.5, x + 6, y)
    ctx.close_path()
    src(ctx, trunk, a)
    ctx.fill()
    for i in range(9):
        ang = -PI / 2 + (i - 4) * 0.42 + sway
        L = h * 0.42
        ex, ey = tx + L * math.cos(ang), ty + L * math.sin(ang) * 0.6 + abs(i - 4) * 9
        ctx.move_to(tx, ty)
        qto(ctx, tx + L * 0.6 * math.cos(ang), ty + L * 0.6 * math.sin(ang) - 18, ex, ey + 18)
        qto(ctx, tx + L * 0.5 * math.cos(ang), ty + L * 0.5 * math.sin(ang) - 6, tx, ty + 4)
        src(ctx, mix(col, c("4E7E3A"), (i % 3) / 3), a)
        ctx.fill()


# ------------------------------------------------------------------ vehicles (aerial oblique)
VCOLS = [c("D94A3A"), c("F2F2EE"), c("3C6FB4"), c("E8B23A"), c("2F3A44"), c("9AA3A8"), c("2E8A5A")]


def vehicle_top(ctx, x, y, ang, kind, col, s=1.0):
    L, Wd = {"car": (34, 17), "truck": (62, 22), "bus": (78, 22), "auto": (20, 14), "bike": (14, 6)}[kind]
    L *= s
    Wd *= s
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    rr(ctx, -L / 2 + 3 * s, -Wd / 2 + 5 * s, L, Wd, 4 * s)
    ctx.set_source_rgba(0, 0, 0, 0.3)
    ctx.fill()
    if kind == "truck":
        rr(ctx, -L / 2, -Wd / 2, L * 0.68, Wd, 3 * s)
        src(ctx, col)
        ctx.fill()
        ctx.rectangle(-L / 2 + 3 * s, -Wd / 2 + 3 * s, L * 0.68 - 6 * s, Wd - 6 * s)
        src(ctx, mix(col, (0, 0, 0), 0.2))
        ctx.fill()
        rr(ctx, L * 0.2, -Wd / 2 + 1, L * 0.3, Wd - 2, 3 * s)
        src(ctx, c("E9E6DD"))
        ctx.fill()
        ctx.rectangle(L * 0.38, -Wd / 2 + 3, 5 * s, Wd - 6)
        src(ctx, c("2A3640"))
        ctx.fill()
    else:
        rr(ctx, -L / 2, -Wd / 2, L, Wd, 5 * s)
        src(ctx, col)
        ctx.fill()
        if kind in ("car", "bus"):
            rr(ctx, -L * 0.18, -Wd / 2 + 2.5 * s, L * 0.44, Wd - 5 * s, 3 * s)
            src(ctx, mix(col, WHITE, 0.25))
            ctx.fill()
            ctx.rectangle(L * 0.22, -Wd / 2 + 2.5 * s, 5 * s, Wd - 5 * s)
            src(ctx, c("23303A"))
            ctx.fill()
            if kind == "bus":
                for k in range(5):
                    ctx.rectangle(-L / 2 + 6 * s + k * 11 * s, -Wd / 2, 7 * s, 2.2 * s)
                    ctx.rectangle(-L / 2 + 6 * s + k * 11 * s, Wd / 2 - 2.2 * s, 7 * s, 2.2 * s)
                src(ctx, c("23303A"))
                ctx.fill()
        if kind == "auto":
            rr(ctx, -L / 2 + 2, -Wd / 2 + 2, L * 0.6, Wd - 4, 3)
            src(ctx, c("222222"), 0.8)
            ctx.fill()
    ctx.restore()


def vehicle_side(ctx, x, y, kind, col, s=1.0, d=1):
    L, Hh = {"car": (40, 16), "truck": (62, 28), "bus": (80, 26)}[kind]
    L *= s
    Hh *= s
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(d, 1)
    if kind == "truck":
        rr(ctx, -L / 2, -Hh, L * 0.68, Hh * 0.92, 2 * s)
        src(ctx, col)
        ctx.fill()
        rr(ctx, L * 0.2, -Hh * 0.75, L * 0.3, Hh * 0.68, 3 * s)
        src(ctx, c("E9E6DD"))
        ctx.fill()
        ctx.rectangle(L * 0.36, -Hh * 0.68, L * 0.12, Hh * 0.28)
        src(ctx, c("2A3640"))
        ctx.fill()
    else:
        rr(ctx, -L / 2, -Hh, L, Hh * 0.85, 4 * s)
        src(ctx, col)
        ctx.fill()
        n = 2 if kind == "car" else 6
        for k in range(n):
            ctx.rectangle(-L / 2 + (6 + k * (L - 12) / n) * 1, -Hh * 0.9, (L - 12) / n - 3 * s, Hh * 0.33)
        src(ctx, c("2A3640"))
        ctx.fill()
    for wx in (-L * 0.32, L * 0.32):
        ctx.arc(wx, -2 * s, 4 * s, 0, 2 * PI)
        src(ctx, c("151515"))
        ctx.fill()
    ctx.restore()


# ------------------------------------------------------------------ boats & people
def person_seated(ctx, x, y, s, shirt, head=SKIN):
    rr(ctx, x - 6 * s, y - 16 * s, 12 * s, 16 * s, 4 * s)
    src(ctx, shirt)
    ctx.fill()
    ctx.arc(x, y - 21 * s, 5 * s, 0, 2 * PI)
    src(ctx, head)
    ctx.fill()
    ctx.arc(x, y - 23 * s, 5 * s, PI, 2 * PI)
    src(ctx, HAIR)
    ctx.fill()


def country_boat(ctx, x, y, s, d, u, people=(), sacks=0, pole=True, canopy=False, wake=0.8, water=W_FAR):
    """long narrow wooden boat seen from the side; (x,y) = waterline centre; d = +1 moving right"""
    L, Hh = 300 * s, 30 * s
    # wake
    if wake > 0:
        for k in range(7):
            f = k / 7
            xx = x - d * (L * 0.45 + f * 380 * s)
            ww = (30 + f * 120) * s
            ctx.move_to(xx - ww * 0.5, y + (4 + f * 14) * s)
            ctx.line_to(xx + ww * 0.5, y + (3 + f * 10) * s)
            ctx.set_source_rgba(1, 1, 1, wake * (1 - f) * (0.5 + 0.3 * math.sin(u * 6 + k)))
            ctx.set_line_width(3 * s)
            ctx.stroke()
    # reflection
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, -0.45)
    ctx.move_to(-L / 2, -Hh * 1.2)
    ctx.curve_to(-L * 0.3, 0, L * 0.3, 0, L / 2, -Hh * 1.2)
    ctx.line_to(L / 2 - 10 * s, -Hh)
    ctx.line_to(-L / 2 + 10 * s, -Hh)
    ctx.close_path()
    ctx.set_source_rgba(0.12, 0.08, 0.05, 0.28)
    ctx.fill()
    ctx.restore()
    bob = math.sin(u * 2.2 + x * 0.01) * 2 * s
    ctx.save()
    ctx.translate(x, y + bob)
    ctx.rotate(math.sin(u * 1.7 + x) * 0.012)
    # cargo / people behind the gunwale
    if canopy:
        ctx.move_to(-L * 0.18, -Hh)
        ctx.curve_to(-L * 0.18, -Hh - 70 * s, L * 0.18, -Hh - 70 * s, L * 0.18, -Hh)
        ctx.close_path()
        src(ctx, c("4B5E7A"))
        ctx.fill()
    for k in range(sacks):
        rr(ctx, -L * 0.25 + k * 30 * s, -Hh - 22 * s - (k % 2) * 8 * s, 34 * s, 26 * s, 9 * s)
        src(ctx, mix(c("D8C9A2"), c("B39C6E"), (k * 37 % 10) / 10))
        ctx.fill()
    for (px, col) in people:
        person_seated(ctx, px * L / 2, -Hh + 2 * s, s * 1.5, col)
    # hull
    ctx.move_to(-L / 2 - 18 * s * d, -Hh * 1.35)
    ctx.curve_to(-L * 0.35, Hh * 0.9, L * 0.35, Hh * 0.9, L / 2 + 18 * s * d, -Hh * 1.35)
    ctx.curve_to(L * 0.3, -Hh * 0.95, -L * 0.3, -Hh * 0.95, -L / 2 - 18 * s * d, -Hh * 1.35)
    ctx.close_path()
    g = cairo.LinearGradient(0, -Hh, 0, Hh)
    g.add_color_stop_rgb(0, *WOOD_L)
    g.add_color_stop_rgb(0.45, *WOOD)
    g.add_color_stop_rgb(1, *WOOD_D)
    ctx.set_source(g)
    ctx.fill()
    ctx.move_to(-L / 2, -Hh * 1.15)
    ctx.curve_to(-L * 0.3, -Hh * 0.75, L * 0.3, -Hh * 0.75, L / 2, -Hh * 1.15)
    src(ctx, c("B88B55"), 0.9)
    ctx.set_line_width(3 * s)
    ctx.stroke()
    # boatman with pole at the stern
    if pole:
        bx = -d * L * 0.4
        sw = math.sin(u * 1.6) * 0.25
        ctx.move_to(bx, -Hh - 70 * s)
        ctx.line_to(bx + d * 40 * s + math.sin(sw) * 120 * s, Hh * 3.5)
        src(ctx, c("8C7450"))
        ctx.set_line_width(4 * s)
        ctx.stroke()
        rr(ctx, bx - 8 * s, -Hh - 62 * s, 16 * s, 46 * s, 5 * s)
        src(ctx, c("E8E2D2"))
        ctx.fill()
        ctx.rectangle(bx - 8 * s, -Hh - 22 * s, 16 * s, 20 * s)
        src(ctx, c("3F6FA0"))
        ctx.fill()
        ctx.arc(bx, -Hh - 70 * s, 8 * s, 0, 2 * PI)
        src(ctx, SKIN)
        ctx.fill()
        ctx.arc(bx, -Hh - 73 * s, 8 * s, PI, 2 * PI)
        src(ctx, c("F2EFE6"))
        ctx.fill()
    ctx.restore()
    # waterline lap
    ell(ctx, x, y + 6 * s, L * 0.48, 7 * s)
    src(ctx, water, 0.55)
    ctx.fill()


def launch(ctx, x, y, s, u):
    """tourist double-deck launch seen 3/4 from behind-right"""
    L = 330 * s
    for k in range(8):
        f = k / 8
        ww = (60 + f * 260) * s
        yy = y + (8 + f * 160) * s
        ctx.move_to(x - ww / 2 - 20 * s, yy)
        ctx.line_to(x - ww / 2 + 40 * s, yy - 6 * s)
        ctx.move_to(x + ww / 2 + 20 * s, yy)
        ctx.line_to(x + ww / 2 - 40 * s, yy - 6 * s)
        ctx.set_source_rgba(1, 1, 1, 0.55 * (1 - f))
        ctx.set_line_width(4 * s)
        ctx.stroke()
    ell(ctx, x, y + 10 * s, L * 0.55, 26 * s)
    ctx.set_source_rgba(1, 1, 1, 0.5)
    ctx.fill()
    bob = math.sin(u * 1.8) * 2 * s
    ctx.save()
    ctx.translate(x, y + bob)
    # hull
    poly(ctx, [(-L / 2, -60 * s), (L / 2, -60 * s), (L * 0.42, 0), (-L * 0.42, 0)])
    ctx.set_source(vgrad(ctx, -60 * s, 0, [(0, c("F4F4F0")), (1, c("C7CCD0"))]))
    ctx.fill()
    ctx.rectangle(-L / 2 + 6 * s, -40 * s, L - 12 * s, 9 * s)
    src(ctx, c("2F6FB0"))
    ctx.fill()
    # lower deck
    ctx.rectangle(-L * 0.46, -128 * s, L * 0.92, 68 * s)
    src(ctx, c("EEF0EC"))
    ctx.fill()
    for k in range(9):
        rr(ctx, -L * 0.43 + k * L * 0.096, -118 * s, L * 0.07, 34 * s, 4 * s)
        src(ctx, c("27465C"))
        ctx.fill()
    # upper deck
    ctx.rectangle(-L * 0.44, -150 * s, L * 0.88, 22 * s)
    src(ctx, c("DADFDC"))
    ctx.fill()
    for k in range(12):
        person_seated(ctx, -L * 0.4 + k * L * 0.07, -150 * s, s * 1.4, VCOLS[k % len(VCOLS)])
    poly(ctx, [(-L * 0.48, -215 * s), (L * 0.48, -215 * s), (L * 0.44, -200 * s), (-L * 0.44, -200 * s)])
    src(ctx, c("C9473A"))
    ctx.fill()
    for k in range(7):
        ctx.rectangle(-L * 0.42 + k * L * 0.14, -202 * s, 4 * s, 52 * s)
    src(ctx, c("8A8F8C"))
    ctx.fill()
    ctx.move_to(L * 0.4, -215 * s)
    ctx.line_to(L * 0.4, -265 * s)
    src(ctx, c("6A6A6A"))
    ctx.set_line_width(3 * s)
    ctx.stroke()
    poly(ctx, [(L * 0.4, -265 * s), (L * 0.4 + 34 * s + math.sin(u * 5) * 4 * s, -256 * s), (L * 0.4, -246 * s)])
    src(ctx, c("F08A24"))
    ctx.fill()
    ctx.restore()


def limb(ctx, pts, w, col):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    src(ctx, col)
    ctx.set_line_width(w)
    ctx.stroke()


def head(ctx, x, y, s, face_dir=1):
    ell(ctx, x, y, 13 * s, 16 * s)
    g = cairo.RadialGradient(x - 4 * s * face_dir, y - 5 * s, 2, x, y, 17 * s)
    g.add_color_stop_rgb(0, *mix(SKIN, WHITE, 0.15))
    g.add_color_stop_rgb(1, *SKIN_D)
    ctx.set_source(g)
    ctx.fill()
    ctx.move_to(x - 13 * s, y - 1 * s)
    ctx.curve_to(x - 14 * s, y - 22 * s, x + 14 * s, y - 22 * s, x + 13 * s, y - 2 * s)
    ctx.curve_to(x + 6 * s, y - 10 * s, x - 6 * s, y - 10 * s, x - 13 * s, y - 1 * s)
    src(ctx, HAIR)
    ctx.fill()
    ctx.arc(x - 12 * s * face_dir, y - 2 * s, 8 * s, 0, 2 * PI)
    src(ctx, HAIR)
    ctx.fill()
    ctx.arc(x - 16 * s * face_dir, y - 6 * s, 3 * s, 0, 2 * PI)
    src(ctx, c("F5F0E0"))
    ctx.fill()


def pot(ctx, x, y, s):
    ell(ctx, x, y, 20 * s, 17 * s)
    g = cairo.RadialGradient(x - 7 * s, y - 6 * s, 1, x, y, 22 * s)
    g.add_color_stop_rgb(0, *BRASS_L)
    g.add_color_stop_rgb(0.5, *BRASS)
    g.add_color_stop_rgb(1, *BRASS_D)
    ctx.set_source(g)
    ctx.fill()
    ctx.rectangle(x - 7 * s, y - 24 * s, 14 * s, 9 * s)
    src(ctx, BRASS)
    ctx.fill()
    ell(ctx, x, y - 24 * s, 11 * s, 4 * s)
    src(ctx, BRASS_L)
    ctx.fill()


def saree_body(ctx, x, y, s, col, hem_sway=0.0, crouch=0.0):
    top = y - 172 * s * (1 - 0.45 * crouch)
    hw = 24 * s * (1 + 0.6 * crouch)
    ctx.move_to(x - hw, top)
    ctx.curve_to(x - hw - 6 * s, y - 90 * s, x - 36 * s - hem_sway, y - 30 * s, x - 34 * s - hem_sway, y - 4 * s)
    ctx.line_to(x + 34 * s - hem_sway, y - 4 * s)
    ctx.curve_to(x + 36 * s - hem_sway, y - 30 * s, x + hw + 6 * s, y - 90 * s, x + hw, top)
    ctx.close_path()
    g = cairo.LinearGradient(x - 40 * s, 0, x + 40 * s, 0)
    g.add_color_stop_rgb(0, *mix(col, (0, 0, 0), 0.3))
    g.add_color_stop_rgb(0.45, *col)
    g.add_color_stop_rgb(1, *mix(col, (0, 0, 0), 0.4))
    ctx.set_source(g)
    ctx.fill()
    ctx.rectangle(x - 36 * s - hem_sway, y - 16 * s, 72 * s, 10 * s)
    src(ctx, mix(col, c("E8B83A"), 0.6))
    ctx.fill()
    for k in (-8, 2, 12):
        ctx.move_to(x + k * s, top + 30 * s)
        ctx.line_to(x + k * 1.3 * s - hem_sway * 0.8, y - 16 * s)
    src(ctx, mix(col, (0, 0, 0), 0.25), 0.6)
    ctx.set_line_width(2 * s)
    ctx.stroke()
    return top


def woman_walk_pot(ctx, x, y, s, u, saree, blouse, d=1):
    ell(ctx, x + 10 * s, y, 42 * s, 8 * s)
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()
    ph = u * 5.0
    sway = math.sin(ph) * 5 * s
    bob = abs(math.sin(ph)) * 3 * s
    for k, fx in enumerate((-12, 12)):
        lift = max(0.0, math.sin(ph + k * PI)) * 6 * s
        ell(ctx, x + fx * s + d * 6 * s, y - 3 * s - lift, 11 * s, 5 * s)
        src(ctx, SKIN_D)
        ctx.fill()
    yy = y - bob
    top = saree_body(ctx, x, yy, s, saree, sway)
    # torso
    rr(ctx, x - 22 * s, top - 68 * s, 44 * s, 60 * s, 14 * s)
    src(ctx, blouse)
    ctx.fill()
    rr(ctx, x - 20 * s, top - 14 * s, 40 * s, 16 * s, 5 * s)
    src(ctx, SKIN)
    ctx.fill()
    poly(ctx, [(x - 22 * s, top - 64 * s), (x - 6 * s, top - 68 * s), (x + 26 * s, top + 6 * s), (x + 8 * s, top + 10 * s)])
    src(ctx, saree)
    ctx.fill()
    hx, hy = x + 2 * s, top - 92 * s
    # arm up to the pot
    limb(ctx, [(x + 18 * s, top - 60 * s), (x + 32 * s, top - 92 * s), (x + 18 * s, hy - 36 * s)], 10 * s, SKIN)
    # swinging arm
    sw = math.sin(ph + PI) * 0.3
    limb(ctx, [(x - 18 * s, top - 58 * s), (x - 22 * s + math.sin(sw) * 30 * s, top - 10 * s)], 10 * s, SKIN)
    ctx.rectangle(x - 5 * s, top - 78 * s, 10 * s, 12 * s)
    src(ctx, SKIN_D)
    ctx.fill()
    head(ctx, hx, hy, s, d)
    ell(ctx, hx, hy - 17 * s, 15 * s, 4 * s)
    src(ctx, c("D8CDB4"))
    ctx.fill()
    pot(ctx, hx, hy - 36 * s, s * 1.05)


def bent_woman(ctx, x, y, s, lean, saree, blouse, hand, crouch=0.0, shadow=True):
    if shadow:
        ell(ctx, x, y, 44 * s, 8 * s)
        ctx.set_source_rgba(0, 0, 0, 0.22)
        ctx.fill()
    top = saree_body(ctx, x, y, s, saree, 0, crouch)
    dx, dy = math.sin(lean), -math.cos(lean)
    wx, wy = x, top + 6 * s
    shx, shy = wx + dx * 58 * s, wy + dy * 58 * s
    ctx.arc(wx, wy, 14 * s, 0, 2 * PI)
    src(ctx, SKIN)
    ctx.fill()
    limb(ctx, [(wx + dx * 8 * s, wy + dy * 8 * s), (shx, shy)], 40 * s, blouse)
    limb(ctx, [(shx - dy * 14 * s, shy + dx * 14 * s), (wx + dy * 16 * s, wy - dx * 16 * s)], 13 * s, saree)
    hx_, hy_ = wx + dx * 92 * s, wy + dy * 92 * s
    limb(ctx, [(shx, shy), (wx + dx * 74 * s, wy + dy * 74 * s)], 11 * s, SKIN_D)
    head(ctx, hx_, hy_, s, 1)
    ex = (shx + hand[0]) / 2 + 10 * s
    ey = (shy + hand[1]) / 2 + 14 * s
    limb(ctx, [(shx + dx * 4 * s, shy), (ex, ey), hand], 10 * s, SKIN)
    return top


def woman_wash(ctx, x, y, s, u, saree, blouse, cloth):
    poly(ctx, [(x + 50 * s, y + 4 * s), (x + 190 * s, y - 8 * s), (x + 210 * s, y + 18 * s), (x + 60 * s, y + 28 * s)])
    ctx.set_source(vgrad(ctx, y - 8 * s, y + 28 * s, [(0, c("B3AEA2")), (1, c("6E6A62"))]))
    ctx.fill()
    cyc = (u * 0.8) % 1.0
    up = math.sin(cyc / 0.75 * PI) if cyc < 0.75 else 0.0
    slam = math.sin(cl((cyc - 0.75) / 0.25) * PI)
    hand = (x + (70 + 40 * (1 - up)) * s, y - (40 + 130 * up) * s)
    bent_woman(ctx, x, y, s, 0.75, saree, blouse, hand, crouch=1.0)
    ang = -0.3 + 2.2 * up
    ex, ey = hand[0] + 80 * s * math.cos(ang), hand[1] + 80 * s * math.sin(ang)
    ctx.move_to(*hand)
    ctx.curve_to(hand[0] + 30 * s, hand[1] + 10 * s, ex - 20 * s, ey - 10 * s, ex, ey)
    src(ctx, cloth)
    ctx.set_line_width(18 * s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    if slam > 0.05:
        for k in range(9):
            a = -PI * (0.1 + 0.8 * k / 8)
            r = (24 + 46 * slam) * s
            ctx.arc(x + 140 * s + r * math.cos(a), y - 6 * s + r * math.sin(a) * 0.8, 3.2 * s, 0, 2 * PI)
            ctx.set_source_rgba(0.88, 0.96, 1, 0.9 * slam)
            ctx.fill()


def woman_dip(ctx, x, y, s, u, saree, blouse):
    dip = math.sin(u * 1.3) * 8 * s
    px, py = x + 110 * s, y + 10 * s + dip
    for k in range(3):
        r = ((u * 0.7 + k / 3) % 1.0)
        ell(ctx, px, py + 10 * s, (22 + 100 * r) * s, (6 + 24 * r) * s)
        ctx.set_source_rgba(1, 1, 1, 0.55 * (1 - r))
        ctx.set_line_width(2.5 * s)
        ctx.stroke()
    bent_woman(ctx, x, y, s, 1.05, saree, blouse, (px - 8 * s, py - 26 * s), crouch=0.35)
    pot(ctx, px, py - 4 * s, s)
    ctx.rectangle(px - 30 * s, py + 6 * s, 60 * s, 14 * s)
    src(ctx, c("4E9CA6"), 0.6)
    ctx.fill()


# ------------------------------------------------------------------ text sprites
class TX:
    cache = {}

    @classmethod
    def sub(cls, text):
        key = ("sub", text)
        if key not in cls.cache:
            cls.cache[key] = text_sprite(text, font(F_SUB, 52, bold=True), fill=(255, 255, 255), stroke=0, max_w=920, shadow=0.9)
        return cls.cache[key]

    @classmethod
    def label(cls, text, size=38, dot=AMBER):
        key = ("lab", text, size)
        if key not in cls.cache:
            f = font(F_SUB, size, bold=True)
            d = ImageDraw.Draw(Image.new("L", (10, 10)))
            b = d.textbbox((0, 0), text, font=f)
            tw, th = b[2] - b[0], b[3] - b[1]
            pw, ph, dr_ = 22, 14, 9
            wdt, hgt = tw + 2 * pw + 2 * dr_ + 12, th + 2 * ph
            im = Image.new("RGBA", (wdt + 8, hgt + 8), (0, 0, 0, 0))
            dr = ImageDraw.Draw(im)
            dr.rounded_rectangle((4, 4, wdt + 4, hgt + 4), hgt // 2, fill=(14, 22, 20, 175), outline=(255, 255, 255, 70), width=2)
            cy = 4 + hgt // 2
            dr.ellipse((4 + pw - 2, cy - dr_, 4 + pw - 2 + 2 * dr_, cy + dr_), fill=tuple(int(v * 255) for v in dot) + (255,))
            dr.text((4 + pw + 2 * dr_ + 10 - b[0], 4 + ph - b[1]), text, font=f, fill=(255, 255, 255, 255))
            cls.cache[key] = im
        return cls.cache[key]

    @classmethod
    def title(cls, text, size=74):
        key = ("title", text, size)
        if key not in cls.cache:
            cls.cache[key] = text_sprite(text, font(F_HEAD, size), fill=(255, 255, 255), stroke=0, max_w=980, shadow=0.85)
        return cls.cache[key]


def label(ov, text, x, y, lt, t0, t1=99.0, size=38):
    if lt < t0 or lt > t1 + 0.4:
        return
    op = prog(lt, t0, t0 + 0.35) * (1 - prog(lt, t1, t1 + 0.4))
    ov.append((TX.label(text, size), x, y + 14 * (1 - eio(prog(lt, t0, t0 + 0.45))), op, 1.0))


def pin(ctx, x, y, lt, t0, col=AMBER):
    if lt < t0:
        return
    a = prog(lt, t0, t0 + 0.3)
    r = ((lt - t0) * 0.8) % 1.0
    ctx.arc(x, y, 12 + 40 * r, 0, 2 * PI)
    ctx.set_source_rgba(*col, 0.7 * (1 - r) * a)
    ctx.set_line_width(3)
    ctx.stroke()
    glow(ctx, x, y, 40, col, 0.5 * a)
    ctx.arc(x, y, 9, 0, 2 * PI)
    src(ctx, WHITE, a)
    ctx.fill()
    ctx.arc(x, y, 6, 0, 2 * PI)
    src(ctx, col, a)
    ctx.fill()


# ------------------------------------------------------------------ cached static backgrounds
_BG = {}


def cached(name, builder, w=W, h=H):
    if name not in _BG:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        ctx = cairo.Context(s)
        builder(ctx, np.random.default_rng(zlib.crc32(name.encode())))
        s.flush()
        _BG[name] = s
    return _BG[name]


def paint(ctx, surf, ox=0, oy=0):
    ctx.set_source_surface(surf, ox, oy)
    ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint()


def cam(ctx, z, cx, cy, dx=0.0, dy=0.0):
    ctx.translate(W / 2 + dx, H / 2 + dy)
    ctx.scale(z, z)
    ctx.translate(-cx, -cy)


def shimmer(ctx, path, u, n, speed, seed, col=WHITE, a=0.5, lw=3, ln=0.012, spread=0.85):
    rng = np.random.default_rng(seed)
    s0 = rng.uniform(0, 1, n)
    off = rng.uniform(-spread, spread, n)
    sp = rng.uniform(0.7, 1.3, n)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        f = (s0[i] + u * speed * sp[i]) % 1.0
        f1 = min(1.0, f + ln * (0.5 + path.w[min(len(path.w) - 1, int(f * (len(path.w) - 1)))] / 300))
        if path.line(ctx, f, f1, off[i]):
            fade = math.sin(PI * ((u * 0.7 + s0[i] * 7) % 1.0))
            src(ctx, col, a * fade)
            ctx.set_line_width(lw)
            ctx.stroke()
        ctx.new_path()


# ================================================================== SCENE 1: hook, sunrise valley
P1 = Path([(560, 700), (610, 760), (500, 850), (640, 960), (420, 1100), (620, 1290), (300, 1520), (520, 1760), (380, 2000)], 14, 260)
MARK1 = [("ఆంధ్రప్రదేశ్", 300, 1430, 4.40), ("ఛత్తీస్‌గఢ్", 760, 900, 4.96), ("ఒడిశా", 820, 1220, 5.76), ("తెలంగాణ", 250, 1010, 6.98)]


def bg1(ctx, rng):
    sky(ctx, c("7FB2D9"), c("FBE2B4"), 760, sun=(720, 600), sun_r=46)
    clouds(ctx, rng, 7, 160, 480, 0.5)
    hill(ctx, rng, 640, 70, 11, FAR1, [FAR1, FAR2], haze=0.55, hazecol=c("F2DCC0"), n=900, r=(4, 7))
    hill(ctx, rng, 700, 60, 12, FAR2, [c("7FA596"), c("6F9988"), c("88AE9A")], haze=0.35, hazecol=c("EED8BE"), n=1400, r=(5, 8))
    hill(ctx, rng, 760, 50, 13, MID, CANOPY, haze=0.18, hazecol=c("EAD6BC"), n=3000, r=(6, 10))
    # valley floor (fields + forest patches)
    ctx.rectangle(0, 760, W, H)
    ctx.set_source(vgrad(ctx, 760, H, [(0, c("7FA75A")), (1, c("3E7436"))]))
    ctx.fill()
    for k in range(60):
        y = 790 + (k / 60) ** 1.6 * 1150
        h = 6 + (y - 760) * 0.035
        x = rng.uniform(-100, W)
        ctx.rectangle(x, y, rng.uniform(60, 260) * (0.4 + (y - 760) / 900), h)
        src(ctx, mix(c("9BBE5E"), c("5E9044"), rng.uniform()), 0.55)
        ctx.fill()
    ctx.save()
    ctx.rectangle(0, 770, W, H)
    ctx.clip()
    dabs(ctx, rng, 5000, (-50, W + 50), lambda x: (780, H + 40), lambda y: 5 + (y - 760) * 0.022, CANOPY)
    ctx.restore()
    # river with banks
    P1.poly(ctx, 1.25)
    src(ctx, SAND_D, 0.8)
    ctx.fill()
    P1.poly(ctx, 1.0)
    ctx.set_source(vgrad(ctx, 700, H, [(0, c("CFEFF2")), (0.4, W_FAR), (1, W_DEEP)]))
    ctx.fill()
    P1.poly(ctx, 0.35)
    src(ctx, c("BFEAF0"), 0.25)
    ctx.fill()
    # warm sunlight wash
    glow(ctx, 720, 600, 900, c("FFD9A0"), 0.18)


def shot1(ctx, u, d, ov):
    z = 1.12 - 0.1 * eio(u / d)
    cam(ctx, z, 540, 960 + 60 * eio(u / d))
    paint(ctx, cached("bg1", bg1))
    shimmer(ctx, P1, u, 70, 0.025, 1, a=0.55, lw=2.5)
    mist(ctx, u, 790, 0.35, 10, 1)
    mist(ctx, u, 980, 0.18, 14, 2)
    birds(ctx, u, 5, 300, 420, s=1.1)
    # glowing water ribbon tying the four regions
    f = eio(prog(u, V(0.4), V(4.2)))
    if f > 0:
        for lw, a in ((46, 0.10), (24, 0.22), (10, 0.5), (4, 0.95)):
            if P1.line(ctx, 0, f):
                src(ctx, CYAN, a)
                ctx.set_line_width(lw)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.stroke()
        p, _, _, _ = P1.at(f)
        glow(ctx, p[0], p[1], 60, CYAN, 0.8)
    for (name, x, y, t0) in MARK1:
        if u >= V(t0):
            q = P1.at(np.argmin(np.hypot(*(P1.p - [x, y]).T)) / len(P1.p))[0]
            ctx.move_to(x, y)
            ctx.line_to(*q)
            ctx.set_source_rgba(*CYAN, 0.6 * prog(u, V(t0), V(t0) + 0.4))
            ctx.set_line_width(2.5)
            ctx.set_dash([8, 8], -u * 20)
            ctx.stroke()
            ctx.set_dash([])
        pin(ctx, x, y, u, V(t0))
        label(ov, name, x * z + (W / 2 - 540 * z), (y - 60) * z + (H / 2 - (960 + 60 * eio(u / d)) * z), u, V(t0) + 0.05)


# ================================================================== SCENE 2: Chintur / Chatti new bridges (aerial)
P2 = Path([(700, -60), (640, 300), (720, 620), (560, 980), (430, 1350), (520, 1700), (380, 2000)], 120, 330)
BR2 = [((-60, 1010), (1140, 960), 34), ((180, 520), (1000, 498), 20)]   # (left end, right end, deck width)


def bg2(ctx, rng):
    ctx.rectangle(0, 0, W, H)
    src(ctx, c("3E7A3A"))
    ctx.fill()
    dabs(ctx, rng, 9000, (-40, W + 40), lambda x: (-40, H + 40), lambda y: 9 + y * 0.006, CANOPY, light=0.4)
    # clearings / fields near the road ends
    for (cx, cy, rx, ry) in ((140, 1180, 150, 90), (930, 1180, 170, 110), (960, 700, 130, 70), (120, 650, 120, 60)):
        ell(ctx, cx, cy, rx, ry)
        src(ctx, c("A9B86A"), 0.9)
        ctx.fill()
        for k in range(5):
            ell(ctx, cx + rng.uniform(-rx, rx) * 0.6, cy + rng.uniform(-ry, ry) * 0.6, rx * 0.4, ry * 0.25)
            src(ctx, c("8FA458"), 0.6)
            ctx.fill()
    # river: sand banks, water
    P2.poly(ctx, 1.35)
    src(ctx, SAND, 0.95)
    ctx.fill()
    P2.poly(ctx, 1.0)
    ctx.set_source(vgrad(ctx, 0, H, [(0, c("7FCAD3")), (0.5, c("3FA4B5")), (1, c("247F90"))]))
    ctx.fill()
    P2.poly(ctx, 0.45)
    src(ctx, c("9FDCE2"), 0.18)
    ctx.fill()
    # roads leading to bridges
    for (a, b, w) in BR2:
        for (p, q) in (((a[0] - 400, a[1] + 60), a), (b, (b[0] + 400, b[1] - 40))):
            ctx.move_to(*p)
            ctx.line_to(*q)
            src(ctx, c("7A7468"))
            ctx.set_line_width(w * 0.95)
            ctx.stroke()
    # market (santa) by the near road: tarps
    for k in range(14):
        x, y = 820 + (k % 5) * 44 + rng.uniform(-6, 6), 1080 + (k // 5) * 42 + rng.uniform(-6, 6)
        poly(ctx, [(x, y), (x + 36, y - 6), (x + 40, y + 26), (x + 4, y + 32)])
        src(ctx, [c("2F6FB0"), c("D9443A"), c("E8B23A"), c("EDEDE6"), c("3A8F5C")][k % 5], 0.95)
        ctx.fill()
    # bridges: shadow, piers, deck, rails
    for (a, b, w) in BR2:
        ax, ay = a
        bx, by = b
        for k in range(1, 10):
            f = k / 10
            px, py = ax + (bx - ax) * f, ay + (by - ay) * f
            ell(ctx, px + w * 0.6, py + w * 0.9, w * 0.35, w * 0.2)
            ctx.set_source_rgba(0.05, 0.15, 0.18, 0.45)
            ctx.fill()
        ctx.move_to(ax + w * 0.5, ay + w * 0.8)
        ctx.line_to(bx + w * 0.5, by + w * 0.8)
        ctx.set_source_rgba(0.03, 0.12, 0.14, 0.35)
        ctx.set_line_width(w * 1.1)
        ctx.stroke()
        ctx.move_to(ax, ay + w * 0.18)
        ctx.line_to(bx, by + w * 0.18)
        src(ctx, CONC_D)
        ctx.set_line_width(w * 1.0)
        ctx.stroke()
        ctx.move_to(ax, ay)
        ctx.line_to(bx, by)
        src(ctx, c("6E6D68"))
        ctx.set_line_width(w * 0.9)
        ctx.stroke()
        for off in (-w * 0.47, w * 0.47):
            ctx.move_to(ax, ay + off)
            ctx.line_to(bx, by + off)
            src(ctx, CONC_L)
            ctx.set_line_width(max(2, w * 0.1))
            ctx.stroke()
        ctx.save()
        ctx.set_dash([w * 0.6, w * 0.6])
        ctx.move_to(ax, ay)
        ctx.line_to(bx, by)
        src(ctx, c("F2F0E6"), 0.8)
        ctx.set_line_width(max(1.2, w * 0.05))
        ctx.stroke()
        ctx.restore()


TRAFFIC2 = []
_r = np.random.default_rng(5)
for _b in range(2):
    for _k in range(9 if _b == 0 else 5):
        TRAFFIC2.append((_b, _r.uniform(0, 1), _r.choice([1, -1]), _r.choice(["car", "car", "truck", "bus", "auto", "bike", "car"]),
                         VCOLS[_r.integers(len(VCOLS))], _r.uniform(0.05, 0.085)))


def shot2(ctx, u, d, ov):
    k = eio(u / d)
    z = 1.18 - 0.12 * k
    cy = 880 + 120 * k
    cam(ctx, z, 560, cy)
    paint(ctx, cached("bg2", bg2))
    shimmer(ctx, P2, u, 80, 0.03, 2, a=0.45, lw=3)
    for (b, s0, dirn, kind, col, sp) in TRAFFIC2:
        (ax, ay), (bx, by), w = BR2[b]
        f = (s0 + dirn * u * sp) % 1.0
        x0, y0 = ax - 380 + (bx + 380 - ax + 380) * 0, 0
        X = (ax - 380) + (bx - ax + 760) * f
        fr = (X - ax) / (bx - ax)
        Y = ay + (by - ay) * fr + (w * 0.22 * dirn) + (60 * (1 - cl(fr * 4 + 1)) if fr < 0 else 0)
        ang = math.atan2(by - ay, bx - ax) + (0 if dirn > 0 else PI)
        vehicle_top(ctx, X, Y, ang, kind, col, s=w / 34 * 0.95)
    # people at the santa
    rng = np.random.default_rng(9)
    for i in range(26):
        x = 830 + rng.uniform(0, 220) + math.sin(u * rng.uniform(0.4, 0.9) + i) * 18
        y = 1070 + rng.uniform(0, 150)
        ctx.arc(x, y, 4.2, 0, 2 * PI)
        src(ctx, VCOLS[i % len(VCOLS)])
        ctx.fill()
        ctx.arc(x - 1, y - 2, 2.4, 0, 2 * PI)
        src(ctx, HAIR)
        ctx.fill()
    birds(ctx, u, 4, 200, 300, s=1.0, col=(0.95, 0.95, 0.95))

    def S(x, y):
        return (x - 560) * z + W / 2, (y - cy) * z + H / 2
    label(ov, "చింతూరు", *S(210, 1110), u, V(0.14))
    label(ov, "ఛట్టి", *S(890, 600), u, V(0.88))
    label(ov, "ఛత్తీస్‌గఢ్ వైపు", *S(260, 860), u, V(5.36), V(8.6))
    label(ov, "ఒడిశా వైపు", *S(840, 860), u, V(6.48), V(8.6))
    label(ov, "సంత", *S(930, 1250), u, V(8.88))


# ================================================================== SCENE 3: Bhadrachalam bridge, Godavari (wide, low)
def bg3(ctx, rng):
    sky(ctx, c("86B8DE"), c("EAF0E6"), 860)
    clouds(ctx, rng, 8, 140, 560, 0.6)
    hill(ctx, rng, 800, 60, 31, c("A9C2BE"), [c("A9C2BE"), c("9DB8B2")], haze=0.4, hazecol=c("E4ECE6"), n=600, r=(4, 6))
    hill(ctx, rng, 850, 30, 32, c("7E9E86"), [c("7E9E86"), c("71927A")], haze=0.3, hazecol=c("E4ECE6"), n=800, r=(4, 6))
    # far bank town silhouette with temple tower
    ctx.rectangle(0, 868, W, 30)
    src(ctx, c("5D7F5B"))
    ctx.fill()
    for k in range(40):
        x = rng.uniform(0, W)
        w, h = rng.uniform(16, 44), rng.uniform(10, 34)
        ctx.rectangle(x, 872 - h, w, h)
        src(ctx, mix(c("B9C2BC"), c("8E9C96"), rng.uniform()), 0.95)
        ctx.fill()
    gx, gy = 760, 872
    for i in range(7):
        ww = 70 - i * 9
        ctx.rectangle(gx - ww / 2, gy - 22 - i * 16, ww, 17)
        src(ctx, mix(c("D9D2BF"), c("B8AE96"), i / 7))
        ctx.fill()
    ell(ctx, gx, gy - 22 - 7 * 16, 10, 7)
    src(ctx, c("C9A64A"))
    ctx.fill()
    for k in range(25):
        x = rng.uniform(0, W)
        ctx.arc(x, 868, rng.uniform(8, 18), 0, 2 * PI)
        src(ctx, mix(c("4D7346"), c("648A55"), rng.uniform()))
        ctx.fill()
    # river
    ctx.rectangle(0, 890, W, H - 890)
    ctx.set_source(vgrad(ctx, 890, H, [(0, c("D3EAEA")), (0.15, c("8CC7D0")), (0.6, c("3F97A8")), (1, c("21697A"))]))
    ctx.fill()
    for k in range(240):
        y = 900 + (rng.uniform() ** 1.8) * 1000
        w = rng.uniform(20, 160) * (0.2 + (y - 890) / 700)
        ctx.rectangle(rng.uniform(-50, W), y, w, 1.2 + (y - 890) * 0.004)
        src(ctx, WHITE, 0.12)
        ctx.fill()
    # bridge receding: near-left big, far-right small
    A, B = (-120, 1040), (1180, 905)
    def deck_at(f):
        x = A[0] + (B[0] - A[0]) * f
        y = A[1] + (B[1] - A[1]) * f
        th = 46 * (1 - f) + 9 * f
        return x, y, th
    n = 16
    for i in range(n + 1):
        f = (i / n) ** 1.25
        x, y, th = deck_at(f)
        pw = th * 0.7
        ph = (1180 - 905) * 0 + (H - y) * 0.0 + 150 * (1 - f) + 16 * f
        # reflection of pier
        ctx.rectangle(x - pw / 2, y + th + ph, pw, ph * 0.9)
        ctx.set_source(vgrad(ctx, y + th + ph, y + th + ph * 1.9, [(0, c("2A4A52"), 0.4), (1, c("2A4A52"), 0)]))
        ctx.fill()
        ctx.rectangle(x - pw / 2, y + th, pw, ph)
        ctx.set_source(vgrad(ctx, y, y + th + ph, [(0, CONC), (1, CONC_D)]))
        ctx.fill()
        ctx.rectangle(x - pw / 2, y + th, pw * 0.3, ph)
        src(ctx, CONC_L, 0.5)
        ctx.fill()
    # deck reflection
    xs = np.linspace(0, 1, 60)
    ctx.move_to(A[0], A[1] + 46 + 2 * 150)
    for f in xs:
        x, y, th = deck_at(f)
        ctx.line_to(x, y + th + 2 * (150 * (1 - f) + 16 * f))
    for f in xs[::-1]:
        x, y, th = deck_at(f)
        ctx.line_to(x, y + 2 * th + 2 * (150 * (1 - f) + 16 * f))
    ctx.close_path()
    ctx.set_source_rgba(0.12, 0.25, 0.28, 0.14)
    ctx.fill()
    # deck
    ctx.move_to(*A)
    for f in xs:
        x, y, th = deck_at(f)
        ctx.line_to(x, y)
    for f in xs[::-1]:
        x, y, th = deck_at(f)
        ctx.line_to(x, y + th)
    ctx.close_path()
    ctx.set_source(vgrad(ctx, 900, 1090, [(0, CONC_L), (1, CONC)]))
    ctx.fill()
    ctx.move_to(A[0], A[1] + 46 * 0.7)
    for f in xs:
        x, y, th = deck_at(f)
        ctx.line_to(x, y + th * 0.7)
    src(ctx, CONC_D, 0.7)
    ctx.set_line_width(3)
    ctx.stroke()
    # railing posts
    for i in range(90):
        f = (i / 90) ** 1.2
        x, y, th = deck_at(f)
        ctx.move_to(x, y)
        ctx.line_to(x, y - th * 0.45)
    src(ctx, c("E9EAE4"))
    ctx.set_line_width(1.6)
    ctx.stroke()
    ctx.move_to(A[0], A[1] - 46 * 0.45)
    for f in xs:
        x, y, th = deck_at(f)
        ctx.line_to(x, y - th * 0.45)
    src(ctx, c("F2F2EC"))
    ctx.set_line_width(2.5)
    ctx.stroke()


def shot3(ctx, u, d, ov):
    k = eio(u / d)
    z = 1.08 + 0.06 * k
    cx = 500 + 80 * k
    cam(ctx, z, cx, 980)
    paint(ctx, cached("bg3", bg3))
    # traffic on the deck
    A, B = (-120, 1040), (1180, 905)
    rng = np.random.default_rng(4)
    for i in range(10):
        dirn = 1 if i % 2 else -1
        f = (rng.uniform() + dirn * u * rng.uniform(0.02, 0.035)) % 1.0
        fe = f ** 1.25
        x = A[0] + (B[0] - A[0]) * fe
        y = A[1] + (B[1] - A[1]) * fe
        th = 46 * (1 - fe) + 9 * fe
        vehicle_side(ctx, x, y - 1, ["car", "truck", "bus", "car"][i % 4], VCOLS[(i * 3) % len(VCOLS)], s=th / 46 * 1.1, d=dirn)
    # ripples
    rng = np.random.default_rng(8)
    for i in range(140):
        y = 930 + (rng.uniform() ** 1.6) * 980
        x = (rng.uniform(-100, W + 100) + u * (10 + (y - 900) * 0.05)) % (W + 200) - 100
        w = (14 + (y - 900) * 0.09) * rng.uniform(0.6, 1.4)
        ctx.move_to(x - w, y)
        ctx.line_to(x + w, y)
        src(ctx, WHITE, 0.25 * abs(math.sin(u * 1.3 + i)))
        ctx.set_line_width(1.5 + (y - 900) * 0.003)
        ctx.stroke()
    country_boat(ctx, 160 + u * 26, 1560, 0.85, 1, u, people=[(-0.1, c("D9443A")), (0.15, c("F2F2EE")), (0.35, c("E8B23A"))], sacks=2)
    birds(ctx, u, 6, 520, 420, s=1.2)

    def S(x, y):
        return (x - cx) * z + W / 2, (y - 980) * z + H / 2
    label(ov, "భద్రాచలం", *S(760, 690), u, V(0.16))
    label(ov, "గోదావరి", *S(520, 1300), u, V(2.2))


# ================================================================== SCENE 4: Sileru + Sabari confluence (top-down)
PSIL = Path([(-80, 140), (160, 300), (260, 560), (420, 760), (530, 980)], 150, 210)
PSAB = Path([(1160, 60), (930, 300), (880, 560), (700, 800), (580, 990)], 180, 240)
PMRG = Path([(555, 985), (600, 1200), (480, 1450), (560, 1700), (470, 2020)], 380, 470)


def bg4(ctx, rng):
    ctx.rectangle(0, 0, W, H)
    src(ctx, c("3B7537"))
    ctx.fill()
    dabs(ctx, rng, 10000, (-40, W + 40), lambda x: (-40, H + 40), lambda y: 11, CANOPY, light=0.42)
    # rocky / sandy banks
    for p, k in ((PSIL, 1.4), (PSAB, 1.4), (PMRG, 1.3)):
        p.poly(ctx, k)
        src(ctx, SAND_D)
        ctx.fill()
    for p, k in ((PSIL, 1.2), (PSAB, 1.2), (PMRG, 1.15)):
        p.poly(ctx, k)
        src(ctx, SAND)
        ctx.fill()
    PSIL.poly(ctx, 1.0)
    ctx.set_source(vgrad(ctx, 100, 1000, [(0, c("5FD0D8")), (1, SILERU)]))
    ctx.fill()
    PSAB.poly(ctx, 1.0)
    ctx.set_source(vgrad(ctx, 60, 1000, [(0, c("94AE74")), (1, SABARI)]))
    ctx.fill()
    # merged: blue on the left, green on the right, blending downstream
    PMRG.poly(ctx, 1.0)
    src(ctx, mix(SILERU, SABARI, 0.5))
    ctx.fill()
    PMRG.poly(ctx, 1.0, side=-1)
    ctx.set_source(vgrad(ctx, 980, H, [(0, SILERU, 1.0), (0.55, SILERU, 0.55), (1, SILERU, 0.0)]))
    ctx.fill()
    PMRG.poly(ctx, 1.0, side=1)
    ctx.set_source(vgrad(ctx, 980, H, [(0, SABARI, 1.0), (0.55, SABARI, 0.55), (1, SABARI, 0.0)]))
    ctx.fill()
    # sandbar at the point of meeting
    ell(ctx, 560, 925, 70, 34)
    src(ctx, SAND)
    ctx.fill()
    ell(ctx, 556, 918, 44, 18)
    src(ctx, c("E8D8B0"))
    ctx.fill()
    # rocks
    for k in range(30):
        p = [PSIL, PSAB, PMRG][k % 3]
        q, _, nn, w = p.at(rng.uniform(0.1, 0.95))
        x, y = q + nn * w * rng.choice([-0.55, 0.55])
        ell(ctx, x, y, rng.uniform(6, 14), rng.uniform(4, 9))
        src(ctx, c("8C877B"))
        ctx.fill()


def shot4(ctx, u, d, ov):
    k = eio(prog(u, 0.3, d - 1.5))
    z = 1.35 - 0.38 * k
    cy = 620 + 420 * k
    cam(ctx, z, 560, cy)
    paint(ctx, cached("bg4", bg4))
    shimmer(ctx, PSIL, u, 55, 0.05, 41, col=c("E6FBFF"), a=0.6, lw=3)
    shimmer(ctx, PSAB, u, 55, 0.04, 42, col=c("F0F5DC"), a=0.5, lw=3)
    shimmer(ctx, PMRG, u, 70, 0.035, 43, col=WHITE, a=0.45, lw=3.5)
    # flow lines + mixing swirls
    for p, col, sp in ((PSIL, c("BFF6FF"), 0.06), (PSAB, c("E0E8C0"), 0.05)):
        ctx.save()
        for off in (-0.3, 0.0, 0.3):
            if p.line(ctx, 0, 1, off):
                ctx.set_dash([30, 50], -u * 120 * sp * 10)
                src(ctx, col, 0.55)
                ctx.set_line_width(3)
                ctx.stroke()
        ctx.restore()
    rng = np.random.default_rng(12)
    for i in range(16):
        f = (rng.uniform(0, 0.5) + u * 0.02) % 0.5
        q, _, nn, w = PMRG.at(f)
        x, y = q + nn * w * rng.uniform(-0.15, 0.15)
        r = 14 + 22 * f
        a0 = u * 2 + i
        ctx.arc(x, y, r, a0, a0 + 3.6)
        src(ctx, [c("BFF6FF"), c("E0E8C0")][i % 2], 0.5 * (1 - f * 1.6))
        ctx.set_line_width(2.5)
        ctx.stroke()
    birds(ctx, u, 3, 300, 500, s=1.0, col=(0.95, 0.95, 0.95))

    def S(x, y):
        return (x - 560) * z + W / 2, (y - cy) * z + H / 2
    label(ov, "సీలేరు", *S(210, 380), u, V(3.2))
    label(ov, "శబరి", *S(900, 360), u, V(5.28))
    label(ov, "సంగమం", *S(560, 860), u, V(9.12))


# ================================================================== SCENE 5: riverside life (eye level)
def bg5(ctx, rng):
    sky(ctx, c("A9CBE3"), c("F3EAD2"), 560, sun=(860, 380), sun_r=34, sun_a=0.7)
    hill(ctx, rng, 520, 50, 51, c("9DB7A9"), [c("9DB7A9")], haze=0.45, hazecol=c("F0E8D4"), n=0)
    hill(ctx, rng, 575, 30, 52, MID, CANOPY, haze=0.25, hazecol=c("F0E8D4"), n=1600, r=(4, 7))
    ctx.rectangle(0, 590, W, 26)
    src(ctx, c("5E8A4C"))
    ctx.fill()
    for x in (90, 160, 420, 700, 760, 980):
        palm(ctx, x, 606, rng.uniform(90, 130), rng.uniform(-0.15, 0.15), col=c("4C7A44"), trunk=c("7C6A52"), a=0.85)
    ctx.rectangle(0, 610, W, 560)
    ctx.set_source(vgrad(ctx, 610, 1170, [(0, c("CDE8E6")), (0.4, c("7DC0C8")), (1, c("3E8E9A"))]))
    ctx.fill()
    for k in range(160):
        y = 620 + rng.uniform() ** 1.3 * 540
        ctx.rectangle(rng.uniform(-40, W), y, rng.uniform(20, 120) * (0.3 + (y - 610) / 500), 1.5)
        src(ctx, WHITE, 0.15)
        ctx.fill()
    # near bank: stone steps (left) running down into the water
    for i in range(10):
        y = 1150 + i * 56
        ctx.rectangle(-20, y, 700, 56)
        src(ctx, mix(c("C2BAAA"), c("958D7F"), (i % 2) * 0.5))
        ctx.fill()
        ctx.rectangle(-20, y, 700, 8)
        src(ctx, c("DDD6C6"))
        ctx.fill()
    ctx.rectangle(-20, 1150, 700, 14)
    src(ctx, c("4E9CA6"), 0.45)
    ctx.fill()
    # right: grass bund + paddy field rows receding toward the river
    poly(ctx, [(640, 1140), (W + 20, 1100), (W + 20, H), (640, H)])
    src(ctx, c("6FA84A"))
    ctx.fill()
    for k in range(34):
        y0 = 1110 + (k / 34) ** 1.5 * 820
        ctx.move_to(660, y0 + 30)
        ctx.line_to(W + 20, y0)
        src(ctx, mix(c("9ACB64"), c("4F8A3A"), (k % 2) * 0.7), 0.7)
        ctx.set_line_width(3 + (y0 - 1100) * 0.025)
        ctx.stroke()
    ctx.rectangle(640, 1120, 22, H)
    ctx.set_source(vgrad(ctx, 1120, H, [(0, c("5E7A40")), (1, c("4A6634"))]))
    ctx.fill()
    palm(ctx, 1000, 1180, 330, -0.12, col=c("3C6B36"), trunk=c("6A5236"))
    palm(ctx, 870, 1130, 220, 0.08, col=c("467A3E"), trunk=c("6A5236"))
    glow(ctx, 860, 380, 1100, c("FFE2B0"), 0.12)


def shot5(ctx, u, d, ov):
    k = eio(u / d)
    z = 1.04 + 0.08 * k
    cam(ctx, z, 520 + 30 * k, 1050)
    paint(ctx, cached("bg5", bg5))
    rng = np.random.default_rng(5)
    for i in range(70):
        y = 640 + rng.uniform() ** 1.4 * 470
        x = (rng.uniform(-60, W + 60) + u * (6 + (y - 610) * 0.03)) % (W + 120) - 60
        w = (8 + (y - 610) * 0.08) * rng.uniform(0.6, 1.4)
        ctx.move_to(x - w, y)
        ctx.line_to(x + w, y)
        src(ctx, WHITE, 0.3 * abs(math.sin(u + i)))
        ctx.set_line_width(1.6)
        ctx.stroke()
    country_boat(ctx, 980 - u * 18, 820, 0.55, -1, u, people=[(0.1, c("D9443A")), (-0.2, c("F2F2EE"))], sacks=1, wake=0.5)
    # people
    woman_dip(ctx, 140, 1166, 1.0, u, c("2F7FA0"), c("E8B23A"))
    woman_wash(ctx, 370, 1215, 1.05, u, c("C2503A"), c("2E5E8A"), c("E6D35A"))
    t = u / d
    woman_walk_pot(ctx, 560 - 140 * t, 1560 - 150 * t, 1.3, u, c("3F8F5A"), c("C2503A"), d=-1)
    # a farmer in the paddy
    fx, fy = 860, 1420
    bent_woman(ctx, fx, fy, 0.8, 1.2, c("E9E2CF"), c("E9E2CF"), (fx + 80, fy + 4), crouch=0.3)
    for k in range(6):
        ctx.move_to(fx + 60 + k * 14, fy + 8)
        ctx.line_to(fx + 56 + k * 14 + math.sin(u * 2 + k) * 3, fy - 24)
    src(ctx, c("2F6A2C"))
    ctx.set_line_width(3)
    ctx.stroke()
    birds(ctx, u, 3, 600, 300, s=0.9)


# ================================================================== SCENE 6: country boats, Kunavaram -> Pochavaram
def bg6(ctx, rng):
    sky(ctx, c("7DB3DC"), c("F0EBD8"), 720, sun=(240, 300), sun_r=40, sun_a=0.75)
    clouds(ctx, rng, 7, 120, 480, 0.6)
    hill(ctx, rng, 620, 110, 61, c("8EAE9C"), [c("8EAE9C"), c("82A391")], haze=0.4, hazecol=c("EEEADA"), n=1000, r=(5, 8))
    hill(ctx, rng, 690, 70, 62, MID, CANOPY, haze=0.12, hazecol=c("EEEADA"), n=3500, r=(6, 10))
    ctx.rectangle(0, 732, W, 22)
    src(ctx, SAND_D)
    ctx.fill()
    # landing with small huts on the far bank
    for x in (760, 820, 880):
        poly(ctx, [(x, 736), (x + 26, 716), (x + 52, 736)])
        src(ctx, c("8A6A44"))
        ctx.fill()
        ctx.rectangle(x + 6, 736, 40, 14)
        src(ctx, c("D9CFB8"))
        ctx.fill()
    ctx.rectangle(0, 750, W, H - 750)
    ctx.set_source(vgrad(ctx, 750, H, [(0, c("C9E3D8")), (0.25, c("7FB7A8")), (0.7, c("3F8679")), (1, c("26605A"))]))
    ctx.fill()
    for k in range(260):
        y = 760 + rng.uniform() ** 1.7 * 1160
        ctx.rectangle(rng.uniform(-50, W), y, rng.uniform(20, 160) * (0.2 + (y - 750) / 600), 1.3 + (y - 750) * 0.003)
        src(ctx, WHITE, 0.13)
        ctx.fill()
    # hill reflection
    ctx.rectangle(0, 752, W, 120)
    ctx.set_source(vgrad(ctx, 752, 872, [(0, MID, 0.35), (1, MID, 0)]))
    ctx.fill()


def shot6(ctx, u, d, ov):
    k = eio(u / d)
    z = 1.06 + 0.05 * k
    cx = 540 - 40 * k
    cam(ctx, z, cx, 1000)
    paint(ctx, cached("bg6", bg6))
    rng = np.random.default_rng(6)
    for i in range(130):
        y = 770 + rng.uniform() ** 1.5 * 1100
        x = (rng.uniform(-100, W + 100) + u * (8 + (y - 750) * 0.04)) % (W + 200) - 100
        w = (10 + (y - 750) * 0.09) * rng.uniform(0.6, 1.4)
        ctx.move_to(x - w, y)
        ctx.line_to(x + w, y)
        src(ctx, WHITE, 0.25 * abs(math.sin(u * 1.2 + i)))
        ctx.set_line_width(1.5 + (y - 750) * 0.003)
        ctx.stroke()
    country_boat(ctx, 1000 - u * 22, 880, 0.5, -1, u, people=[(0.0, c("F2F2EE")), (0.2, c("D9443A"))], sacks=2, wake=0.5, water=c("7FB7A8"))
    country_boat(ctx, -120 + u * 52, 1290, 1.25, 1, u,
                 people=[(-0.15, c("D9443A")), (0.02, c("F2E27A")), (0.18, c("3C6FB4")), (0.32, c("F2F2EE"))], sacks=4,
                 canopy=False, water=c("3F8679"))
    birds(ctx, u, 5, 620, 380, s=1.1)

    def S(x, y):
        return (x - cx) * z + W / 2, (y - 1000) * z + H / 2
    label(ov, "కూనవరం", *S(840, 670), u, V(8.48))
    label(ov, "శబరి + గోదావరి", *S(540, 1010), u, V(9.36))
    label(ov, "పోచవరం వైపు", *S(760, 1120), u, V(10.64))


# ================================================================== SCENE 7: Papikondalu gorge -> delta and sea
VPX, VPY = 560, 780


GORGE = [  # (waterline y, left inner x, right inner x, outer peak y, haze, colour, dab radius)
    (800, 500, 640, 470, 0.5, c("93B1A0"), 3),
    (850, 430, 700, 330, 0.36, c("79A07E"), 5),
    (950, 330, 790, 120, 0.22, c("5E9060"), 8),
    (1120, 190, 930, -120, 0.1, c("467D47"), 12),
    (1420, -10, 1110, -320, 0.0, c("33693A"), 17),
]


def bg7a(ctx, rng):
    sky(ctx, c("86B7DC"), c("F2E7CF"), 820, sun=(560, 470), sun_r=30, sun_a=0.55)
    hill(ctx, rng, 760, 60, 71, c("AFC6BB"), [c("AFC6BB")], haze=0.4, hazecol=c("F0E6D2"), n=0)
    poly(ctx, [(VPX - 60, 790), (VPX + 60, 790), (W + 300, H), (-300, H)])
    ctx.rectangle(0, 790, W, H)
    ctx.set_source(vgrad(ctx, 790, H, [(0, c("E3EEE4")), (0.25, c("8FC2BC")), (1, c("2C6E6A"))]))
    ctx.fill()
    for k, (wl, li, ri, peak, hz, col, dr) in enumerate(GORGE):
        for side, inner in ((-1, li), (1, ri)):
            outer = -150 if side < 0 else W + 150
            xs = np.linspace(outer, inner, 120)
            f = (xs - outer) / (inner - outer)
            ys = peak + (wl - peak) * f ** 2.4 + ridge(xs, 0, 22 + 12 * k, 70 + k * 2 + side) * (1 - f * 0.8)
            ctx.move_to(outer, wl + 8)
            for x, y in zip(xs, ys):
                ctx.line_to(x, y)
            ctx.line_to(inner + side * 40, wl + 8)
            ctx.line_to(outer, wl + 8)
            ctx.close_path()
            ctx.save()
            src(ctx, col)
            ctx.fill_preserve()
            ctx.clip()
            dabs(ctx, rng, 700 + 600 * k, (min(outer, inner), max(outer, inner)),
                 lambda x, xs=xs, ys=ys: (np.interp(x, xs if xs[0] < xs[-1] else xs[::-1], ys if xs[0] < xs[-1] else ys[::-1]) - 3, wl + 10),
                 lambda y, dr=dr: dr, [mix(cc, col, 0.45) for cc in CANOPY])
            ctx.rectangle(-300, wl - 4, W + 600, 30)
            src(ctx, c("6E6A5C"), 0.45)
            ctx.fill()
            if hz > 0:
                ctx.rectangle(-300, -300, W + 600, H + 600)
                src(ctx, c("EDE6D2"), hz)
                ctx.fill()
            ctx.restore()


def bg7b(ctx, rng):
    ctx.rectangle(0, 0, W, 830)
    ctx.set_source(vgrad(ctx, 0, 830, [(0, c("6E95BE")), (0.55, c("E9B888")), (1, c("FAD49A"))]))
    ctx.fill()
    glow(ctx, 540, 810, 700, c("FFC982"), 0.5)
    glow(ctx, 540, 810, 220, c("FFF0C8"), 0.9)
    ctx.arc(540, 812, 70, PI, 2 * PI)
    src(ctx, c("FFF6DE"))
    ctx.fill()
    clouds(ctx, rng, 6, 200, 600, 0.35)
    # sea
    ctx.rectangle(0, 812, W, H)
    ctx.set_source(vgrad(ctx, 812, H, [(0, c("F2C88E")), (0.18, c("B79A86")), (0.5, c("4F7F92")), (1, c("2A5468"))]))
    ctx.fill()
    for k in range(200):
        y = 820 + rng.uniform() ** 1.6 * 700
        ctx.rectangle(rng.uniform(-50, W), y, rng.uniform(30, 200) * (0.2 + (y - 812) / 500), 1.4)
        src(ctx, c("FFE2B0"), 0.18)
        ctx.fill()
    # delta land: two banks with the river opening between them
    for side in (-1, 1):
        x_in = 540 + side * 90
        pts = [(x_in, 1180), (540 + side * 160, 1080), (540 + side * 420, 1000), (540 + side * 900, 980),
               (540 + side * 900, H + 50), (540 + side * 330, H + 50)]
        poly(ctx, pts)
        ctx.set_source(vgrad(ctx, 980, H, [(0, c("D9B77E")), (0.15, c("6D8A4C")), (1, c("2F5430"))]))
        ctx.fill()
        poly(ctx, [(x_in, 1180), (540 + side * 160, 1080), (540 + side * 420, 1000), (540 + side * 900, 980), (540 + side * 900, 1010),
                   (540 + side * 420, 1030), (540 + side * 170, 1110), (x_in + side * 10, 1210)])
        src(ctx, c("E9CB92"))
        ctx.fill()
    # river channel water
    poly(ctx, [(540 - 90, 1180), (540 + 90, 1180), (540 + 330, H + 50), (540 - 330, H + 50)])
    ctx.set_source(vgrad(ctx, 1180, H, [(0, c("E8C08A")), (0.3, c("7F9C98")), (1, c("3A6A70"))]))
    ctx.fill()
    for x, h, lean in ((70, 300, 0.12), (170, 240, -0.1), (900, 320, -0.12), (1010, 260, 0.08), (300, 180, 0.05), (780, 190, -0.06)):
        palm(ctx, x, 1150 + (abs(540 - x) - 200) * 0.25 + h * 0.6, h, lean, col=c("223A22"), trunk=c("2F2A20"))


def shot7(ctx, u, d, ov):
    tx = V(8.2)
    m = eio(prog(u, tx, tx + 1.2))
    if m < 1:
        ctx.save()
        z = 1.0 + 0.18 * eio(u / tx)
        cam(ctx, z, VPX, VPY + 260)
        paint(ctx, cached("bg7a", bg7a))
        mist(ctx, u, VPY - 40, 0.3, 8, 7)
        # ripple streaks toward camera
        rng = np.random.default_rng(71)
        for i in range(90):
            f = (rng.uniform() + u * 0.08) % 1.0
            y = VPY + 20 + f ** 2 * 1150
            spread = (y - VPY) * 0.55
            x = VPX + rng.uniform(-1, 1) * spread
            w = 6 + f * 50
            ctx.move_to(x - w, y)
            ctx.line_to(x + w, y)
            src(ctx, WHITE, 0.35 * math.sin(PI * f))
            ctx.set_line_width(1 + f * 2.5)
            ctx.stroke()
        bp = eio(u / tx)
        launch(ctx, VPX + 40 - 40 * bp, 1560 - 500 * bp, 1.1 - 0.62 * bp, u)
        birds(ctx, u, 4, 420, 520, s=0.9)
        ctx.restore()
        label(ov, "పాపికొండలు", 540, 640, u, V(1.8), tx)
    if m > 0:
        ctx.push_group()
        z = 1.1 - 0.08 * eio(prog(u, tx, d))
        cam(ctx, z, 540, 1000)
        paint(ctx, cached("bg7b", bg7b))
        rng = np.random.default_rng(72)
        for i in range(120):
            y = 830 + rng.uniform() ** 1.5 * 360
            x = 540 + rng.normal(0, 40 + (y - 812) * 0.5)
            w = 6 + (y - 812) * 0.08
            ctx.move_to(x - w, y)
            ctx.line_to(x + w, y)
            src(ctx, c("FFF1C8"), 0.8 * abs(math.sin(u * 3 + i * 1.7)))
            ctx.set_line_width(2)
            ctx.stroke()
        for (x0, y0, s, sp) in ((260, 900, 0.35, 8), (820, 940, 0.42, -6), (620, 870, 0.25, 5)):
            x = x0 + u * sp
            ctx.move_to(x - 60 * s, y0)
            ctx.curve_to(x - 30 * s, y0 + 16 * s, x + 30 * s, y0 + 16 * s, x + 60 * s, y0)
            ctx.close_path()
            src(ctx, c("2A2420"))
            ctx.fill()
            poly(ctx, [(x, y0 - 4), (x, y0 - 120 * s), (x + 60 * s, y0 - 10)])
            src(ctx, c("3A3028"), 0.9)
            ctx.fill()
        birds(ctx, u, 6, 300 + (u - tx) * 20, 520, s=1.0, col=(0.2, 0.15, 0.12))
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(m)
        label(ov, "రాజమండ్రి", 540, 700, u, V(9.92), V(11.6))
        label(ov, "బంగాళాఖాతం", 540, 700, u, V(11.9))


SHOTS = [shot1, shot2, shot3, shot4, shot5, shot6, shot7]
XF = 0.2


# ------------------------------------------------------------------ frame assembly
def _grade_maps():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.48) / (H * 0.62)) ** 2)
    vig = 1 - 0.38 * np.clip(r - 0.35, 0, 1) ** 1.6
    bot = 1 - 0.38 * np.clip((yy - 1380) / 540, 0, 1) ** 1.3
    return (vig * bot)[..., None]


class Renderer:
    def __init__(self):
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.gm = _grade_maps()
        self.grain = np.random.default_rng(1).normal(0, 1, (H // 2, W // 2)).astype(np.float32)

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

    def frame(self, t, fi=0):
        k = max(i for i, s in enumerate(SCENES) if s[1] <= t) if t > 0 else 0
        a, ov = self.layer(k, t)
        if k > 0 and t < SCENES[k][1] + XF:
            m = eio((t - SCENES[k][1]) / XF)
            b, ovb = self.layer(k - 1, t)
            a = b * (1 - m) + a * m
            ov = ov if m > 0.5 else ovb
        # grade: gentle contrast, warmth, vignette, grain
        a = np.clip((a - 0.5) * 1.06 + 0.5, 0, 1)
        a *= np.array([1.02, 1.0, 0.97], np.float32)
        a *= self.gm
        g = np.roll(self.grain, (fi * 37) % (H // 2), axis=0)
        g = np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]
        a = a + g * 0.012
        for sp, x, y, op, sc in ov:
            if op > 0.003:
                a = overlay(a, sp, x, y, op, sc)
        for (t0, t1, txt) in SUBS:
            if t0 <= t < t1:
                op = prog(t, t0, t0 + 0.12) * (1 - prog(t, t1 - 0.1, t1))
                a = overlay(a, TX.sub(txt), W / 2, 1640, op, 1.0)
                break
        a = a * prog(t, 0, 0.4) * (1 - prog(t, TOTAL - 0.8, TOTAL))
        return np.clip(a, 0, 1)


def worker(ids, bounds, outdir):
    R = Renderer()
    for i in ids:
        tmp = f"{outdir}/tmp_{i:02d}.mp4"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", tmp]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in range(bounds[i], bounds[i + 1]):
            p.stdin.write((R.frame(f / FPS, f) * 255 + 0.5).astype(np.uint8).tobytes())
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
            Image.fromarray((R.frame(float(tt)) * 255).astype(np.uint8)).save(f"/tmp/claude-0/s/343804824573/scratchpad/d_{tt}.png")
        sys.exit()
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    NCH = 20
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
    write_srt(f"{ROOT}/Godavari_River_Belt_Telugu.srt")
    print("done")
