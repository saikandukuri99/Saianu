"""Mothugudem power house: 2D editorial explainer reel (9:16, 135 s). Vector drawing with cairo, Telugu text with PIL."""
import math
import os
import subprocess
import sys
from multiprocessing import Process

import cairo
import numpy as np

sys.path.insert(0, "/home/user/Saianu/maredumilli_reel/build")
from common import font, text_sprite, overlay  # noqa: E402

W, H, FPS = 1080, 1920, 30
ROOT = "/home/user/Saianu/mothugudem_reel"
FONTS = "/home/user/Saianu/maredumilli_reel/fonts"
F_SUB = f"{FONTS}/NotoSansTelugu%5Bwdth,wght%5D.ttf"
F_HEAD = f"{FONTS}/Ramabhadra-Regular.ttf"


def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


SLATE = hx("162620")
OFF = hx("EEF3F0")
CYAN = hx("2A9D8F")
AMBER = hx("F4A226")
SAGE = hx("6E8C78")
SAGE2 = hx("4E6B5A")
SLATE2 = hx("22382F")
SLATE3 = hx("2E4A3E")
DEEP = hx("0E1A15")
COPPER = hx("C8783A")
OFF255 = tuple(int(c * 255) for c in OFF)
AMB255 = tuple(int(c * 255) for c in AMBER)
CYA255 = tuple(int(c * 255) for c in CYAN)

# ------------------------------------------------------------------ timeline
# tight timeline: each scene = VO length + 0.65 s (no gaps); S7 keeps ~1.8 s for the end card
PLAN = [("S1", 12.85, "m1"), ("S2", 16.4, "m2"), ("S3", 16.15, "m3"), ("S4", 17.3, "m4"),
        ("S5", 15.1, "m5"), ("S6", 14.2, "m6"), ("S7", 12.55, "m7")]
SCENES = []
_t = 0.0
for n, d, vo in PLAN:
    SCENES.append((n, _t, _t + d, vo))
    _t += d
TOTAL = _t
VO_OFF = 0.7   # VO start in scene-internal time
SHIFT = 0.35   # scene-internal time = local time + SHIFT, so the VO starts 0.35 s into each scene
XF = 0.4

SUBS_REL = {
    "m1": [(0.15, "మనం ఇంట్లో స్విచ్ వేయగానే లైట్ వెలుగుతుంది."), (2.96, "కానీ ఏజెన్సీ కొండల మధ్య ఉన్న మోతుగూడం పవర్ హౌస్‌లో"),
           (6.56, "ఆ కరెంట్ ఎలా పుడుతుందో, ఎలా మొదలైందో మీకు తెలుసా?"), (10.24, "రెండు నిమిషాల్లో పూర్తి కథ చూద్దాం."), (12.25, None)],
    "m2": [(0.07, "తూర్పు కనుమలలోని ఎత్తైన కొండలు, దట్టమైన అడవులు,"), (3.88, "వాటి మధ్య ప్రవహించే నది వ్యవస్థ..."),
           (6.32, "ఇవే ఈ కథకు పునాది."), (8.1, "ఎత్తులో ఉన్న నీటిని శక్తిగా మార్చగల సహజ అవకాశం ఉండటంతో,"),
           (12.0, "ఈ ప్రాంతంలో హైడ్రోపవర్ ప్రాజెక్టుల ఆలోచన రూపుదిద్దుకుంది."), (15.55, None)],
    "m3": [(0.24, "మొదటి దశ... నీరు."), (2.28, "వర్షాకాలంలో కొండవాగుల ద్వారా చేరే నీటిని"), (5.24, "రిజర్వాయర్‌లలో నిల్వ చేస్తారు."),
           (7.2, "ఇక్కడ ముఖ్యమైన విషయం ఎత్తు."), (9.36, "ఎంత ఎత్తులో నీరు ఉంటే, కిందకు పడేటప్పుడు"),
           (12.08, "అంత శక్తి, అంటే పొటెన్షియల్ ఎనర్జీ, తయారవుతుంది."), (15.55, None)],
    "m4": [(0.16, "రెండో దశ... ప్రెషర్."), (2.0, "ఆ నీటిని పెద్ద పైపుల ద్వారా, అంటే పెన్‌స్టాక్ ద్వారా,"), (5.76, "వేగంగా కిందకు పంపిస్తారు."),
           (7.44, "ఆ వేగంతో పవర్ హౌస్‌లోని టర్బైన్ బ్లేడ్లు వేగంగా తిరుగుతాయి."), (11.28, "ఇది పూర్తిగా మెకానికల్ మ్యాజిక్."),
           (13.52, "నీటి బరువు, వేగం కలిసి రొటేషన్‌గా మారుతాయి."), (16.75, None)],
    "m5": [(1.04, "మూడో దశ... విద్యుత్ ఉత్పత్తి."), (3.46, "తిరుగుతున్న టర్బైన్‌కు అనుసంధానమైన జనరేటర్ లోపల,"),
           (6.83, "అయస్కాంత క్షేత్రం ద్వారా ఆ కదలిక ఎలక్ట్రికల్ ఎనర్జీగా మారుతుంది."), (11.09, "ఇక్కడే... నీటి కథ కరెంట్ కథగా మారుతుంది."),
           (14.5, None)],
    "m6": [(0.16, "చివరి దశ... ప్రయాణం."), (2.4, "జనరేటర్ నుండి వచ్చిన పవర్‌ను ట్రాన్స్‌ఫార్మర్ ద్వారా హై వోల్టేజ్‌గా మార్చి,"),
           (7.04, "టవర్లు, లైన్ల గ్రిడ్ ద్వారా సబ్‌స్టేషన్లకు పంపుతారు."), (10.56, "అక్కడి నుండి మన ఊళ్లకు, ఇళ్లకు చేరుతుంది."), (13.6, None)],
    "m7": [(0.15, "కొండల ఎత్తు, నీటి ప్రవాహం, ఇంజనీరింగ్..."), (3.52, "ఈ మూడింటి కలయికే మోతుగూడం పవర్ కథ."),
           (6.8, "ఇలాంటి ఇంకా క్లియర్ ఎక్స్‌ప్లెయినర్స్ కావాలంటే ఫాలో అవ్వండి."), (10.4, None)],
}
SUBS = []
for n, st, en, vo in SCENES:
    L = SUBS_REL[vo]
    for (a, txt), (b, _) in zip(L[:-1], L[1:]):
        SUBS.append((st + VO_OFF - SHIFT + a, st + VO_OFF - SHIFT + b - 0.04, txt))

# card switches inside scenes (local times) -> soft click
CARD_SWITCH = {"S1": [7.6], "S2": [8.6], "S4": [8.0], "S6": [], "S5": [], "S3": [7.8], "S7": []}


def vo(scene, x):
    """local scene time of VO word time x"""
    return VO_OFF + x


# ------------------------------------------------------------------ helpers
def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, a, b):
    return cl((t - a) / (b - a)) if b > a else float(t >= a)


def eo(x):  # ease out cubic
    x = cl(x)
    return 1 - (1 - x) ** 3


def eio(x):
    x = cl(x)
    return x * x * (3 - 2 * x)


def back(x):
    x = cl(x)
    c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def glow_stroke(ctx, path_fn, col, width, alpha=1.0, glow=1.0):
    for k, (wm, am) in enumerate([(7.0, 0.06), (4.0, 0.10), (2.2, 0.18)]):
        path_fn()
        rgba(ctx, col, am * alpha * glow)
        ctx.set_line_width(width * wm)
        ctx.stroke()
    path_fn()
    rgba(ctx, col, alpha)
    ctx.set_line_width(width)
    ctx.stroke()


def radial_glow(ctx, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def background(ctx, t):
    rgba(ctx, SLATE)
    ctx.paint()
    g = cairo.RadialGradient(540, 820, 60, 540, 900, 1250)
    g.add_color_stop_rgba(0, 0.16, 0.25, 0.21, 0.55)
    g.add_color_stop_rgba(1, 0.03, 0.06, 0.05, 0.0)
    ctx.set_source(g)
    ctx.paint()
    # faint editorial dot grid
    rgba(ctx, OFF, 0.035)
    for yy in range(80, H, 60):
        for xx in range(30, W, 60):
            ctx.rectangle(xx, yy, 2, 2)
    ctx.fill()


def hill_path(ctx, pts, base=H):
    ctx.move_to(pts[0][0], base)
    ctx.line_to(*pts[0])
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        mx = (x0 + x1) / 2
        ctx.curve_to(mx, y0, mx, y1, x1, y1)
    ctx.line_to(pts[-1][0], base)
    ctx.close_path()


def smooth_line(ctx, pts):
    ctx.move_to(*pts[0])
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        mx = (x0 + x1) / 2
        ctx.curve_to(mx, y0, mx, y1, x1, y1)


def pin(ctx, x, y, s, col, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(0, 0)
    ctx.curve_to(-14, -20, -26, -34, -26, -50)
    ctx.arc(0, -50, 26, math.pi, 0)
    ctx.curve_to(26, -34, 14, -20, 0, 0)
    ctx.close_path()
    rgba(ctx, col, a)
    ctx.fill()
    ctx.arc(0, -50, 10, 0, 2 * math.pi)
    rgba(ctx, SLATE, a)
    ctx.fill()
    ctx.restore()


def powerhouse_icon(ctx, x, y, s, a=1.0, lit=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rgba(ctx, SLATE3, a)
    ctx.rectangle(-70, -60, 140, 60)
    ctx.fill()
    ctx.move_to(-80, -60)
    ctx.line_to(0, -95)
    ctx.line_to(80, -60)
    ctx.close_path()
    rgba(ctx, OFF, 0.85 * a)
    ctx.fill()
    for i in range(3):
        ctx.rectangle(-52 + i * 40, -44, 24, 26)
        rgba(ctx, AMBER, (0.25 + 0.75 * lit) * a)
        ctx.fill()
    ctx.restore()


def drop_icon(ctx, x, y, s, col, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(0, -60)
    ctx.curve_to(18, -30, 40, -6, 40, 18)
    ctx.arc(0, 18, 40, 0, math.pi)
    ctx.curve_to(-40, -6, -18, -30, 0, -60)
    ctx.close_path()
    rgba(ctx, col, a)
    ctx.fill()
    ctx.restore()


def bolt_icon(ctx, x, y, s, col, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    pts = [(10, -62), (-30, 6), (-4, 6), (-14, 62), (30, -10), (4, -10), (16, -62)]
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    rgba(ctx, col, a)
    ctx.fill()
    ctx.restore()


def gear_icon(ctx, x, y, s, col, a, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.rotate(ang)
    n = 10
    for i in range(n * 2):
        r = 50 if i % 2 == 0 else 40
        a0 = i * math.pi / n
        a1 = (i + 1) * math.pi / n
        if i == 0:
            ctx.move_to(r * math.cos(a0), r * math.sin(a0))
        ctx.line_to(r * math.cos(a0), r * math.sin(a0))
        ctx.line_to(r * math.cos(a1), r * math.sin(a1))
    ctx.close_path()
    ctx.new_sub_path()
    ctx.arc_negative(0, 0, 16, 2 * math.pi, 0)
    rgba(ctx, col, a)
    ctx.fill()
    ctx.restore()


def mountain_icon(ctx, x, y, s, col, a):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(-60, 40)
    ctx.line_to(-15, -45)
    ctx.line_to(8, -8)
    ctx.line_to(25, -28)
    ctx.line_to(60, 40)
    ctx.close_path()
    rgba(ctx, col, a)
    ctx.fill()
    ctx.move_to(-15, -45)
    ctx.line_to(-28, -20)
    ctx.line_to(-15, -26)
    ctx.line_to(-4, -22)
    ctx.close_path()
    rgba(ctx, OFF, a)
    ctx.fill()
    ctx.restore()


def tree(ctx, x, y, s, col, a):
    ctx.move_to(x, y - 34 * s)
    ctx.line_to(x - 13 * s, y)
    ctx.line_to(x + 13 * s, y)
    ctx.close_path()
    rgba(ctx, col, a)
    ctx.fill()


def tower(ctx, x, y, h, a=1.0):
    """Lattice transmission tower with feet at (x,y), height h. Returns cross-arm tip points."""
    w = h * 0.28
    rgba(ctx, OFF, 0.8 * a)
    ctx.set_line_width(max(1.2, h * 0.012))
    top = y - h
    ctx.move_to(x - w / 2, y)
    ctx.line_to(x - w * 0.08, top + h * 0.08)
    ctx.line_to(x + w * 0.08, top + h * 0.08)
    ctx.line_to(x + w / 2, y)
    # cross bracing
    n = 6
    for i in range(n):
        f0, f1 = i / n, (i + 1) / n
        yl0, yl1 = y - f0 * h * 0.92, y - f1 * h * 0.92
        hw0 = w / 2 * (1 - f0 * 0.84)
        hw1 = w / 2 * (1 - f1 * 0.84)
        ctx.move_to(x - hw0, yl0)
        ctx.line_to(x + hw1, yl1)
        ctx.move_to(x + hw0, yl0)
        ctx.line_to(x - hw1, yl1)
    arms = []
    for k, (fy, aw) in enumerate([(0.12, 0.55), (0.28, 0.75)]):
        yy = top + h * fy
        ctx.move_to(x - h * aw * 0.5, yy)
        ctx.line_to(x + h * aw * 0.5, yy)
        arms += [(x - h * aw * 0.5, yy), (x + h * aw * 0.5, yy)]
    ctx.stroke()
    return arms


# ------------------------------------------------------------------ text assets
class Text:
    def __init__(self):
        fs = font(F_SUB, 52, bold=True)
        self.subs = [(a, b, text_sprite(t, fs, fill=OFF255, max_w=920, shadow=0.85)) for a, b, t in SUBS]
        self.cache = {}

    def get(self, key, txt, kind="label", fill=OFF255, size=None, max_w=900, glow=None):
        if key not in self.cache:
            if kind == "head":
                f = font(F_HEAD, size or 92)
            else:
                f = font(F_SUB, size or 44, bold=True)
            self.cache[key] = text_sprite(txt, f, fill=fill, max_w=max_w, shadow=0.6, glow=glow)
        return self.cache[key]


# ------------------------------------------------------------------ scenes
class Scenes:
    def __init__(self):
        self.tx = Text()
        rng = np.random.default_rng(3)
        self.trees = [(rng.uniform(60, 1020), rng.uniform(0, 1), rng.uniform(0.7, 1.3)) for _ in range(90)]
        self.rain = [(rng.uniform(80, 1000), rng.uniform(0, 1), rng.uniform(0.8, 1.2)) for _ in range(120)]
        self.houses = [(x, rng.uniform(0, 1)) for x in np.linspace(130, 950, 9)]
        self.lights = [(rng.uniform(640, 1040), rng.uniform(1085, 1135), rng.uniform(0, 1)) for _ in range(70)]

    # each draw_* gets ctx and local time t; returns list of text overlays (sprite, x, y, opacity, scale)
    def S1(self, ctx, t):
        ov = []
        A = 1 - prog(t, 7.4, 7.9)
        B = prog(t, 7.6, 8.1)
        on = prog(t, 1.05, 1.25)
        if A > 0:
            ctx.save()
            ctx.translate(540, 980)
            s = 1 + 0.03 * eo(prog(t, 0, 7))
            ctx.scale(s, s)
            ctx.translate(-540, -980)
            # glow + rays
            if on > 0:
                radial_glow(ctx, 540, 560, 520, AMBER, 0.35 * on * A)
                ctx.save()
                ctx.translate(540, 560)
                ctx.rotate(t * 0.15)
                for i in range(16):
                    ang = i * 2 * math.pi / 16
                    r0, r1 = 160, 160 + (60 + 25 * math.sin(t * 3 + i)) * on
                    ctx.move_to(r0 * math.cos(ang), r0 * math.sin(ang))
                    ctx.line_to(r1 * math.cos(ang), r1 * math.sin(ang))
                rgba(ctx, AMBER, 0.8 * on * A)
                ctx.set_line_width(7)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.stroke()
                ctx.restore()
            # bulb
            ctx.arc(540, 540, 115, math.pi * 0.78, math.pi * 2.22)
            ctx.line_to(590, 690)
            ctx.line_to(490, 690)
            ctx.close_path()
            fillc = tuple(SLATE2[i] * (1 - on) + AMBER[i] * on for i in range(3))
            rgba(ctx, fillc, A)
            ctx.fill_preserve()
            rgba(ctx, OFF, A)
            ctx.set_line_width(6)
            ctx.stroke()
            for k in range(3):
                rrect(ctx, 492, 700 + k * 22, 96, 16, 7)
                rgba(ctx, OFF, 0.85 * A)
                ctx.fill()
            ctx.move_to(510, 600)
            ctx.curve_to(520, 520, 540, 520, 540, 560)
            ctx.curve_to(540, 520, 560, 520, 570, 600)
            rgba(ctx, SLATE if on > 0.5 else OFF, 0.9 * A)
            ctx.set_line_width(5)
            ctx.stroke()
            # wire from bulb to switch
            ctx.move_to(540, 766)
            ctx.line_to(540, 900)
            rgba(ctx, AMBER if on > 0.5 else SAGE, A)
            ctx.set_line_width(5)
            ctx.stroke()
            # switch plate
            rrect(ctx, 400, 900, 280, 420, 40)
            rgba(ctx, SLATE2, A)
            ctx.fill_preserve()
            rgba(ctx, OFF, A)
            ctx.set_line_width(6)
            ctx.stroke()
            rrect(ctx, 470, 980, 140, 260, 26)
            rgba(ctx, DEEP, A)
            ctx.fill()
            ty = 1000 if on > 0.5 else 1110
            rrect(ctx, 482, ty, 116, 120, 20)
            rgba(ctx, AMBER if on > 0.5 else OFF, A)
            ctx.fill()
            # tiny hand-cursor tap ring
            if 0.7 < t < 1.6:
                rr = 40 + 120 * prog(t, 0.9, 1.6)
                ctx.arc(540, 1060, rr, 0, 2 * math.pi)
                rgba(ctx, OFF, 0.5 * (1 - prog(t, 0.9, 1.6)) * A)
                ctx.set_line_width(4)
                ctx.stroke()
            ov.append((self.tx.get("s1q", "కరెంట్ ఎక్కడి నుండి వస్తుంది?", "head", AMB255, 76), 540, 260, prog(t, 2.6, 3.2) * A, 1))
        if B > 0:
            ctx.save()
            ctx.push_group()
            background(ctx, t)
            p = eo(prog(t, 7.6, 9.0))
            off = 120 * (1 - p)
            hills = [
                ([(0, 980), (200, 900), (420, 960), (640, 860), (860, 930), (1080, 880)], SLATE3, 0.6),
                ([(0, 1060), (260, 980), (520, 1080), (760, 990), (1080, 1050)], SAGE2, 0.85),
                ([(0, 1180), (300, 1100), (540, 1190), (800, 1110), (1080, 1170)], SAGE, 1.0),
            ]
            for k, (pts, col, a) in enumerate(hills):
                hill_path(ctx, [(x, y + off * (k + 1) * 0.6) for x, y in pts], base=1400)
                rgba(ctx, col, a)
                ctx.fill()
            rgba(ctx, SLATE)
            ctx.rectangle(0, 1395, W, H)
            ctx.fill()
            # river glint in valley
            ctx.move_to(420, 1400)
            ctx.curve_to(480, 1300, 600, 1260, 560, 1190)
            rgba(ctx, CYAN, 0.9 * p)
            ctx.set_line_width(10)
            ctx.stroke()
            lit = prog(t, 9.5, 10.5)
            powerhouse_icon(ctx, 560, 1190, 0.9, p, lit)
            pb = back(prog(t, 8.4, 9.1))
            pin(ctx, 560, 1080, pb * 1.6, AMBER, prog(t, 8.4, 8.6))
            # energy wire from powerhouse up to a home icon
            wp = eio(prog(t, 10.4, 12.4))
            if wp > 0:
                def wire():
                    ctx.move_to(620, 1150)
                    ctx.curve_to(820, 1000, 860, 820, 860, 760 + (1 - wp) * 380)
                glow_stroke(ctx, wire, AMBER, 4, wp)
            if wp > 0.95:
                ctx.move_to(800, 760)
                ctx.line_to(860, 700)
                ctx.line_to(920, 760)
                ctx.close_path()
                rgba(ctx, OFF)
                ctx.fill()
                ctx.rectangle(812, 760, 96, 70)
                ctx.fill()
                ctx.rectangle(846, 780, 28, 30)
                rgba(ctx, AMBER)
                ctx.fill()
            # 2-minute timer ring
            tp = prog(t, vo("S1", 10.24), vo("S1", 10.24) + 0.4)
            if tp > 0:
                cx, cy = 260, 720
                ctx.arc(cx, cy, 72, 0, 2 * math.pi)
                rgba(ctx, OFF, 0.15 * tp)
                ctx.set_line_width(10)
                ctx.stroke()
                ctx.arc(cx, cy, 72, -math.pi / 2, -math.pi / 2 + 2 * math.pi * eio(prog(t, 11.0, 15.5)))
                rgba(ctx, CYAN, tp)
                ctx.stroke()
                ov.append((self.tx.get("s1t", "2 ని.", "head", OFF255, 54), cx, cy + 4, tp, 1))
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(B)
            ctx.restore()
            ov.append((self.tx.get("s1title", "మోతుగూడం పవర్ హౌస్", "head", OFF255, 96), 540, 330, prog(t, 8.6, 9.2), 1))
            ov.append((self.tx.get("s1sub", "అల్లూరి సీతారామరాజు జిల్లా  |  సీలేరు నది", "label", CYA255, 40), 540, 440, prog(t, 9.0, 9.6), 1))
        return ov

    def S2(self, ctx, t):
        ov = []
        B = prog(t, 8.6, 9.6)
        rev = eio(prog(t, 0.2, 3.0))
        lift = 0
        # elevation profile (Eastern Ghats -> valley)
        prof = [(0, 720), (130, 640), (260, 700), (380, 600), (500, 760), (640, 900), (780, 1010), (900, 1080), (1080, 1110)]
        prof = [(x, y + lift) for x, y in prof]
        ctx.save()
        ctx.rectangle(0, 0, W * rev + 2, H)
        ctx.clip()
        hill_path(ctx, prof, base=1300)
        g = cairo.LinearGradient(0, 600, 0, 1300)
        g.add_color_stop_rgb(0, *SAGE)
        g.add_color_stop_rgb(1, *SLATE2)
        ctx.set_source(g)
        ctx.fill()
        # contour lines
        for k in range(1, 7):
            pts = [(x, y + k * 32 + 6 * math.sin(x / 90 + k)) for x, y in prof]
            smooth_line(ctx, pts)
            rgba(ctx, OFF, 0.10)
            ctx.set_line_width(2)
            ctx.stroke()
        smooth_line(ctx, prof)
        rgba(ctx, OFF, 0.9)
        ctx.set_line_width(4)
        ctx.stroke()
        ctx.restore()
        rgba(ctx, SLATE)
        ctx.rectangle(0, 1300, W, H)
        ctx.fill()
        # axis + scale
        ctx.move_to(60, 1300)
        ctx.line_to(1020, 1300)
        rgba(ctx, OFF, 0.35 * rev)
        ctx.set_line_width(2)
        ctx.stroke()
        ov.append((self.tx.get("s2ax", "ఎత్తు", "label", OFF255, 34), 90, 560, 0.7 * rev * (1 - B), 1))
        # forests
        fp = prog(t, vo("S2", 2.4), vo("S2", 3.6))
        for i, (x, u, s) in enumerate(self.trees[:60]):
            k = int(x / 1080 * (len(prof) - 1))
            x0, y0 = prof[k]
            x1, y1 = prof[min(k + 1, len(prof) - 1)]
            f = (x - x0) / max(1, (x1 - x0))
            yb = y0 + (y1 - y0) * eio(f) + 18 + u * 120
            a = cl(fp * 3 - i / 25)
            if a > 0:
                tree(ctx, x, yb, s * (0.6 + 0.4 * back(a)), DEEP, 0.75 * a)
        # river
        rp = eio(prog(t, vo("S2", 3.9), vo("S2", 6.0)))
        if rp > 0:
            riv = [(380, 610), (430, 700), (520, 790), (610, 880), (720, 980), (840, 1050), (960, 1085), (1080, 1100)]

            def rpath():
                n = max(2, int(len(riv) * rp))
                smooth_line(ctx, riv[:n])
            glow_stroke(ctx, rpath, CYAN, 9, 1.0, 0.8)
            ctx.save()
            rpath()
            ctx.set_dash([18, 26], -t * 90)
            rgba(ctx, OFF, 0.7)
            ctx.set_line_width(3)
            ctx.stroke()
            ctx.restore()
        # labels
        ov.append((self.tx.get("s2a", "తూర్పు కనుమలు", "label", OFF255, 46), 330, 500, prog(t, 0.8, 1.4) * (1 - B), 1))
        if prog(t, 0.8, 1.2) > 0 and B < 1:
            ctx.move_to(380, 540)
            ctx.line_to(380, 590)
            rgba(ctx, OFF, 0.6 * (1 - B))
            ctx.set_line_width(2)
            ctx.stroke()
        ov.append((self.tx.get("s2b", "దట్టమైన అడవులు", "label", OFF255, 40), 200, 900, fp * (1 - B), 1))
        ov.append((self.tx.get("s2c", "సీలేరు నది", "label", CYA255, 46), 760, 900, rp * (1 - B), 1))
        pp = back(prog(t, vo("S2", 6.3), vo("S2", 7.0)))
        if pp > 0:
            pin(ctx, 900, 1075, 1.3 * pp, AMBER)
            ov.append((self.tx.get("s2d", "మోతుగూడం", "head", AMB255, 60), 900, 900, prog(t, vo("S2", 6.4), vo("S2", 7.0)) * (1 - prog(t, vo("S2", 11.4), vo("S2", 11.9))), 1))
        # card B: height = energy
        if B > 0:
            dp = eio(prog(t, 9.0, 10.6))
            drop_icon(ctx, 380, 520, 0.9 * back(prog(t, 8.8, 9.6)), CYAN, B)
            # big arrow from peak to valley
            y0, y1 = 600, 600 + 470 * dp
            ctx.move_to(250, y0)
            ctx.line_to(250, y1)
            rgba(ctx, AMBER, B)
            ctx.set_line_width(8)
            ctx.stroke()
            if dp > 0.1:
                ctx.move_to(220, y1 - 30)
                ctx.line_to(250, y1 + 6)
                ctx.line_to(280, y1 - 30)
                ctx.close_path()
                ctx.fill()
            ov.append((self.tx.get("s2e", "ఎత్తు  =  శక్తి", "head", AMB255, 84), 560, 400, prog(t, 9.4, 10.0), 1))
            hp = back(prog(t, vo("S2", 12.0), vo("S2", 12.8)))
            if hp > 0:
                radial_glow(ctx, 900, 1060, 220, AMBER, 0.4 * hp)
                gear_icon(ctx, 900, 1000, 1.0 * hp, AMBER, 1.0, t * 1.5)
                ov.append((self.tx.get("s2f", "హైడ్రోపవర్", "label", OFF255, 46), 900, 880, prog(t, vo("S2", 12.2), vo("S2", 12.8)), 1))
        return ov

    def _section(self, ctx, t, level, show_dam=True, off=(0, 0), sc=1.0):
        """Cross-section: mountain, reservoir, dam, drop to valley. Returns geometry dict."""
        ctx.save()
        ctx.translate(540 + off[0], 960 + off[1])
        ctx.scale(sc, sc)
        ctx.translate(-540, -960)
        ground = [(0, 560), (120, 600), (230, 760), (330, 1000), (520, 1020), (640, 1010), (660, 960)]
        # water polygon (behind dam), clipped to basin
        ctx.move_to(0, 560)
        for p in ground[1:6]:
            ctx.line_to(*p)
        ctx.line_to(680, 1010)
        ctx.line_to(680, level)
        ctx.line_to(0, level)
        ctx.close_path()
        ctx.save()
        ctx.clip()
        g = cairo.LinearGradient(0, level, 0, 1030)
        g.add_color_stop_rgb(0, *CYAN)
        g.add_color_stop_rgb(1, 0.08, 0.36, 0.34)
        ctx.set_source(g)
        ctx.rectangle(0, level, 700, 1100 - level)
        ctx.fill()
        # surface ripples
        for k in range(5):
            yy = level + 10 + k * 34
            ctx.move_to(0, yy)
            for xx in range(0, 700, 20):
                ctx.line_to(xx, yy + 3 * math.sin(xx / 30 + t * 2 + k))
            rgba(ctx, OFF, 0.12)
            ctx.set_line_width(2)
            ctx.stroke()
        ctx.restore()
        # ground (terrain) as solid
        ctx.move_to(0, 560)
        for p in ground[1:]:
            ctx.line_to(*p)
        ctx.line_to(700, 1010)
        ctx.line_to(760, 1060)
        ctx.line_to(860, 1230)
        ctx.line_to(1080, 1260)
        ctx.line_to(1080, 1500)
        ctx.line_to(0, 1500)
        ctx.close_path()
        g = cairo.LinearGradient(0, 560, 0, 1500)
        g.add_color_stop_rgb(0, *SAGE2)
        g.add_color_stop_rgb(1, *SLATE2)
        ctx.set_source(g)
        ctx.fill_preserve()
        rgba(ctx, OFF, 0.55)
        ctx.set_line_width(3)
        ctx.stroke()
        # strata lines
        for k in range(1, 5):
            ctx.move_to(0, 600 + k * 120)
            ctx.line_to(1080, 640 + k * 130)
            rgba(ctx, OFF, 0.05)
            ctx.set_line_width(2)
            ctx.stroke()
        if show_dam:
            ctx.move_to(660, 1012)
            ctx.line_to(660, 700)
            ctx.line_to(700, 700)
            ctx.line_to(780, 1012)
            ctx.close_path()
            rgba(ctx, hx("B9C4BE"))
            ctx.fill_preserve()
            rgba(ctx, OFF)
            ctx.set_line_width(3)
            ctx.stroke()
            for k in range(1, 6):
                yy = 700 + k * 52
                xr = 700 + (yy - 700) * 80 / 312
                ctx.move_to(660, yy)
                ctx.line_to(xr, yy)
                rgba(ctx, SLATE, 0.18)
                ctx.set_line_width(2)
                ctx.stroke()
        ctx.restore()

    def S3(self, ctx, t):
        ov = []
        lp = eio(prog(t, vo("S3", 2.3), vo("S3", 7.6)))
        level = 1000 - 260 * lp
        # clouds + rain
        cp = eo(prog(t, 0.3, 1.5))
        for (cx, cy, s) in [(200, 330, 1.0), (470, 300, 1.25), (760, 340, 0.95)]:
            cx = cx + 18 * math.sin(t * 0.4 + cx)
            for dx, dy, r in [(-70, 10, 50), (-20, -20, 64), (40, -6, 58), (90, 14, 44), (0, 22, 60)]:
                ctx.arc(cx + dx * s, cy + dy * s - 80 * (1 - cp), r * s, 0, 2 * math.pi)
                rgba(ctx, OFF, 0.88 * cp)
                ctx.fill()
        rainp = prog(t, 1.0, 2.0) * (1 - prog(t, 13.5, 15.0))
        if rainp > 0:
            for (x, u, s) in self.rain:
                if x > 700:
                    continue
                y = 380 + ((u + t * 0.9 * s) % 1.0) * 520
                ctx.move_to(x, y)
                ctx.line_to(x - 6, y + 30)
            rgba(ctx, CYAN, 0.8 * rainp)
            ctx.set_line_width(3)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()
        self._section(ctx, t, level)
        # streams (కొండవాగులు) running down the slope
        sp = prog(t, vo("S3", 2.3), vo("S3", 3.3))
        if sp > 0:
            for k, pts in enumerate([[(20, 570), (90, 600), (160, 680), (220, 760)], [(110, 610), (170, 700), (240, 820), (290, 920)]]):
                ctx.save()
                smooth_line(ctx, pts)
                ctx.set_dash([20, 16], -t * 120)
                rgba(ctx, CYAN, sp)
                ctx.set_line_width(6)
                ctx.stroke()
                ctx.restore()
            ov.append((self.tx.get("s3a", "కొండవాగులు", "label", CYA255, 38), 150, 520, sp * (1 - prog(t, 9, 9.6)), 1))
        ov.append((self.tx.get("s3b", "రిజర్వాయర్", "label", OFF255, 46), 420, level + 70, prog(t, vo("S3", 5.2), vo("S3", 5.8)), 1))
        ov.append((self.tx.get("s3c", "డ్యామ్", "label", OFF255, 38), 720, 650, prog(t, vo("S3", 5.6), vo("S3", 6.2)), 1))
        # height arrow
        hp = eio(prog(t, vo("S3", 7.2), vo("S3", 8.6)))
        if hp > 0:
            x = 960
            y0, y1 = level, level + (1240 - level) * hp
            ctx.move_to(700, level)
            ctx.line_to(x + 30, level)
            ctx.move_to(860, 1240)
            ctx.line_to(x + 30, 1240)
            ctx.save()
            ctx.set_dash([8, 8])
            rgba(ctx, OFF, 0.5 * hp)
            ctx.set_line_width(2)
            ctx.stroke()
            ctx.restore()
            ctx.move_to(x, y0)
            ctx.line_to(x, y1)
            rgba(ctx, AMBER)
            ctx.set_line_width(7)
            ctx.stroke()
            for yy, d in ((y0, -1), (y1, 1)):
                ctx.move_to(x - 22, yy - d * 26)
                ctx.line_to(x, yy)
                ctx.line_to(x + 22, yy - d * 26)
                ctx.stroke()
            ov.append((self.tx.get("s3d", "ఎత్తు (Head)", "label", AMB255, 42), 900, (y0 + y1) / 2, hp, 1))
        # potential energy meter
        ep = prog(t, vo("S3", 12.0), vo("S3", 12.6))
        if ep > 0:
            mx, my, mh = 110, 1110, 300
            rrect(ctx, mx - 26, my - mh, 52, mh, 26)
            rgba(ctx, OFF, 0.18 * ep)
            ctx.fill()
            f = eio(prog(t, vo("S3", 12.3), vo("S3", 14.6)))
            rrect(ctx, mx - 20, my - 6 - (mh - 12) * f, 40, (mh - 12) * f, 20)
            rgba(ctx, AMBER, ep)
            ctx.fill()
            radial_glow(ctx, mx, my - mh * f, 90, AMBER, 0.4 * f)
            ov.append((self.tx.get("s3e", "పొటెన్షియల్ ఎనర్జీ", "label", AMB255, 38), 270, 1160, ep, 1))
        return ov

    def S4(self, ctx, t):
        ov = []
        B = prog(t, 7.9, 8.7)
        A = 1 - B
        if A > 0:
            ctx.push_group()
            sc = 1.0 + 0.12 * eio(prog(t, 0, 7.5))
            self._section(ctx, t, 740, off=(-60, -40), sc=sc)
            # penstock from dam base down to powerhouse
            ctx.save()
            ctx.translate(480, 920)
            ctx.scale(sc, sc)
            ctx.translate(-540, -960)
            pts = [(700, 960), (760, 1020), (840, 1140), (930, 1250)]
            pp = eio(prog(t, vo("S4", 2.0), vo("S4", 3.6)))
            if pp > 0:
                def pipe():
                    smooth_line(ctx, pts)
                pipe()
                rgba(ctx, OFF, 1)
                ctx.set_line_width(46)
                ctx.stroke()
                pipe()
                rgba(ctx, hx("3E5A4E"))
                ctx.set_line_width(36)
                ctx.stroke()
                # water dashes accelerating
                if t > vo("S4", 3.0):
                    for k, (dash, gap, spd) in enumerate([(14, 40, 160), (22, 34, 320)]):
                        ctx.save()
                        pipe()
                        ctx.set_dash([dash, gap], -t * spd * (1 + prog(t, vo("S4", 5.7), vo("S4", 7.4))))
                        rgba(ctx, CYAN if k == 0 else OFF, 0.95 if k == 0 else 0.6)
                        ctx.set_line_width(14 if k == 0 else 4)
                        ctx.stroke()
                        ctx.restore()
                # gauge
                gx, gy = 900, 1060
                ctx.arc(gx, gy, 48, 0, 2 * math.pi)
                rgba(ctx, OFF)
                ctx.fill()
                ctx.arc(gx, gy, 38, math.pi * 0.8, math.pi * 2.2)
                rgba(ctx, SLATE, 0.3)
                ctx.set_line_width(6)
                ctx.stroke()
                ang = math.pi * (0.8 + 1.3 * eio(prog(t, vo("S4", 3.0), vo("S4", 7.0))) + 0.03 * math.sin(t * 20))
                ctx.move_to(gx, gy)
                ctx.line_to(gx + 34 * math.cos(ang), gy + 34 * math.sin(ang))
                rgba(ctx, AMBER)
                ctx.set_line_width(5)
                ctx.stroke()
                powerhouse_icon(ctx, 960, 1255, 0.9, 1, prog(t, 6.0, 7.0))
            ctx.restore()
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(A)
            ov.append((self.tx.get("s4a", "పెన్‌స్టాక్", "label", OFF255, 46), 780, 820, prog(t, vo("S4", 4.2), vo("S4", 4.8)) * A, 1))
            ov.append((self.tx.get("s4p", "ప్రెషర్ ↑", "head", AMB255, 44), 900, 1140, prog(t, vo("S4", 4.6), vo("S4", 5.2)) * A, 1))
        if B > 0:
            ctx.push_group()
            cx, cy = 540, 930
            spin = prog(t, 8.2, 12.0)
            ang = 0.0
            # integrate angle: speed ramps 0.5 -> 9 rad/s
            tt = max(0.0, t - 8.2)
            ang = 0.5 * tt + 0.5 * (8.5 / 3.8) * min(tt, 3.8) ** 2 / 2 * 1.0 + max(0, tt - 3.8) * 8.5
            # spiral casing
            ctx.save()
            ctx.translate(cx, cy)
            ctx.move_to(0, -400)
            for i in range(1, 80):
                a_ = -math.pi / 2 + i / 79 * 2 * math.pi * 0.95
                r = 400 - 120 * i / 79
                ctx.line_to(r * math.cos(a_), r * math.sin(a_))
            ctx.line_to(-460, -280)
            ctx.line_to(-460, -400)
            ctx.close_path()
            rgba(ctx, SLATE3)
            ctx.fill_preserve()
            rgba(ctx, OFF, 0.8)
            ctx.set_line_width(4)
            ctx.stroke()
            # water arcs flowing inward
            for k in range(4):
                ctx.save()
                ctx.new_path()
                for i in range(70):
                    a_ = -math.pi / 2 + i / 69 * 2 * math.pi * 0.9
                    r = 370 - 100 * i / 69 - k * 14
                    (ctx.move_to if i == 0 else ctx.line_to)(r * math.cos(a_), r * math.sin(a_))
                ctx.set_dash([30, 30], -t * (200 + 300 * spin))
                rgba(ctx, CYAN, 0.9)
                ctx.set_line_width(6)
                ctx.stroke()
                ctx.restore()
            # runner
            ctx.arc(0, 0, 250, 0, 2 * math.pi)
            rgba(ctx, DEEP)
            ctx.fill()
            ctx.rotate(ang)
            for i in range(13):
                ctx.save()
                ctx.rotate(i * 2 * math.pi / 13)
                ctx.move_to(60, 0)
                ctx.curve_to(120, -30, 190, -40, 240, -110)
                ctx.curve_to(200, -40, 140, 10, 66, 22)
                ctx.close_path()
                rgba(ctx, OFF)
                ctx.fill()
                ctx.restore()
            ctx.arc(0, 0, 66, 0, 2 * math.pi)
            rgba(ctx, AMBER)
            ctx.fill()
            ctx.arc(0, 0, 22, 0, 2 * math.pi)
            rgba(ctx, SLATE)
            ctx.fill()
            ctx.restore()
            # motion arcs
            for k in range(3):
                a0 = -t * 4 * spin + k * 2.1
                ctx.arc(cx, cy, 290 + k * 16, a0, a0 + 0.9)
                rgba(ctx, AMBER, 0.6 * spin)
                ctx.set_line_width(4)
                ctx.stroke()
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(B)
            ov.append((self.tx.get("s4b", "టర్బైన్", "head", OFF255, 80), 540, 380, B, 1))
            fp = prog(t, vo("S4", 13.5), vo("S4", 14.1))
            ov.append((self.tx.get("s4c", "బరువు + వేగం → రొటేషన్", "head", AMB255, 66), 540, 1420 - 0, fp * 0, 1))
            ov.append((self.tx.get("s4c2", "బరువు + వేగం → రొటేషన్", "head", AMB255, 62), 540, 1340, fp, 1))
        return ov

    def S5(self, ctx, t):
        ov = []
        tt = t
        speed = 6.0
        ang = tt * speed * 0.5
        cx, gy, tyb = 540, 760, 1240
        # shaft
        sp = eio(prog(t, 0.2, 1.4))
        ctx.rectangle(cx - 16, gy, 32, (tyb - gy) * sp)
        rgba(ctx, OFF, 0.9)
        ctx.fill()
        for k in range(8):
            yy = gy + 40 + ((k * 60 + t * 300) % (tyb - gy - 60))
            ctx.rectangle(cx - 16, yy, 32, 6)
        rgba(ctx, SLATE, 0.35)
        ctx.fill()
        # small turbine at bottom
        ctx.save()
        ctx.translate(cx, tyb + 40)
        ctx.scale(1, 0.38)
        ctx.arc(0, 0, 170, 0, 2 * math.pi)
        rgba(ctx, SLATE3)
        ctx.fill()
        ctx.rotate(ang)
        for i in range(10):
            ctx.save()
            ctx.rotate(i * 2 * math.pi / 10)
            ctx.move_to(30, 0)
            ctx.curve_to(80, -20, 130, -30, 160, -70)
            ctx.curve_to(130, -20, 90, 8, 34, 14)
            ctx.close_path()
            rgba(ctx, CYAN)
            ctx.fill()
            ctx.restore()
        ctx.restore()
        ov.append((self.tx.get("s5t", "టర్బైన్", "label", CYA255, 38), 820, tyb + 40, prog(t, 0.5, 1.0), 1))
        # generator: stator ring with copper coils
        gp = back(prog(t, 0.4, 1.4))
        ctx.save()
        ctx.translate(cx, gy - 40)
        ctx.scale(gp, gp)
        ctx.arc(0, 0, 300, 0, 2 * math.pi)
        rgba(ctx, SLATE3)
        ctx.fill()
        ctx.arc(0, 0, 300, 0, 2 * math.pi)
        rgba(ctx, OFF, 0.8)
        ctx.set_line_width(5)
        ctx.stroke()
        coil_glow = prog(t, vo("S5", 6.8), vo("S5", 8.0))
        for i in range(24):
            a_ = i * 2 * math.pi / 24
            ctx.save()
            ctx.rotate(a_)
            rrect(ctx, 214, -14, 70, 28, 8)
            pulse = 0.5 + 0.5 * math.sin(t * 12 - i * 2 * math.pi / 6)
            c = tuple(COPPER[j] * (1 - coil_glow * pulse) + AMBER[j] * coil_glow * pulse for j in range(3))
            rgba(ctx, c)
            ctx.fill()
            ctx.restore()
        if coil_glow > 0:
            radial_glow(ctx, 0, 0, 380, AMBER, 0.25 * coil_glow)
        # rotor with magnet poles
        ctx.arc(0, 0, 200, 0, 2 * math.pi)
        rgba(ctx, DEEP)
        ctx.fill()
        ctx.rotate(ang)
        for i in range(8):
            a0 = i * 2 * math.pi / 8
            ctx.move_to(0, 0)
            ctx.arc(0, 0, 190, a0 + 0.06, a0 + 2 * math.pi / 8 - 0.06)
            ctx.close_path()
            rgba(ctx, AMBER if i % 2 == 0 else CYAN, 0.95)
            ctx.fill()
        ctx.arc(0, 0, 70, 0, 2 * math.pi)
        rgba(ctx, SLATE)
        ctx.fill()
        ctx.rotate(-ang)
        # field arcs between rotor and stator
        fp = prog(t, vo("S5", 6.8), vo("S5", 7.6))
        if fp > 0:
            for i in range(8):
                a0 = ang + i * 2 * math.pi / 8 + math.pi / 8
                def arc(a0=a0):
                    ctx.new_path()
                    ctx.arc(0, 0, 205 + 4 * math.sin(t * 8 + i), a0 - 0.32, a0 + 0.32)
                glow_stroke(ctx, arc, AMBER if i % 2 == 0 else CYAN, 3, fp, 1.2)
        ctx.restore()
        # labels
        ov.append((self.tx.get("s5g", "జనరేటర్", "head", OFF255, 76), 540, 300, prog(t, vo("S5", 5.6), vo("S5", 6.2)), 1))
        ov.append((self.tx.get("s5n", "N", "head", AMB255, 44), 540 - 380, gy - 40 - 120, fp, 1))
        ov.append((self.tx.get("s5s", "S", "head", CYA255, 44), 540 + 380, gy - 40 - 120, fp, 1))
        ov.append((self.tx.get("s5m", "అయస్కాంత క్షేత్రం", "label", OFF255, 40), 540, 1050, fp * (1 - prog(t, vo("S5", 11.0), vo("S5", 11.4))), 1))
        # output sine wave + water -> current morph
        wp = prog(t, vo("S5", 9.0), vo("S5", 10.0))
        if wp > 0:
            ctx.save()
            ctx.move_to(60, 1110)
            for x in range(60, 1021, 6):
                y = 1110 - 34 * math.sin((x - t * 400) / 55) * wp
                ctx.line_to(x, y)
            rgba(ctx, AMBER, wp)
            ctx.set_line_width(5)
            ctx.stroke()
            ctx.restore()
        mp = prog(t, vo("S5", 11.1), vo("S5", 12.6))
        if mp > 0:
            a = prog(t, vo("S5", 11.1), vo("S5", 11.5))
            drop_icon(ctx, 330, 460, 0.8, CYAN, a)
            ctx.move_to(420, 450)
            ctx.line_to(420 + 220 * eio(prog(t, vo("S5", 11.4), vo("S5", 12.4))), 450)
            rgba(ctx, OFF, a)
            ctx.set_line_width(6)
            ctx.stroke()
            bp = back(prog(t, vo("S5", 12.2), vo("S5", 12.9)))
            if bp > 0:
                radial_glow(ctx, 740, 450, 160, AMBER, 0.5 * bp)
                bolt_icon(ctx, 740, 450, 1.0 * bp, AMBER)
        return ov

    def S6(self, ctx, t):
        ov = []
        horizon = 1150
        # hills
        hill_path(ctx, [(0, 1080), (250, 1010), (520, 1070), (780, 990), (1080, 1060)], base=1400)
        rgba(ctx, SLATE3)
        ctx.fill()
        hill_path(ctx, [(0, 1170), (300, 1120), (600, 1180), (900, 1130), (1080, 1160)], base=1400)
        rgba(ctx, SAGE2)
        ctx.fill()
        rgba(ctx, SLATE)
        ctx.rectangle(0, 1395, W, H)
        ctx.fill()
        # city lights at the far right horizon
        cl_ = prog(t, vo("S6", 10.5), vo("S6", 12.5))
        if cl_ > 0:
            radial_glow(ctx, 900, 1060, 300, AMBER, 0.35 * cl_)
            for (x, y, u) in self.lights:
                if u < cl_:
                    ctx.arc(x, y - 60, 3.5, 0, 2 * math.pi)
                    rgba(ctx, AMBER, 0.9)
                    ctx.fill()
        # powerhouse + transformer
        powerhouse_icon(ctx, 130, 1225, 0.8, 1, 1)
        tp = back(prog(t, vo("S6", 2.4), vo("S6", 3.2)))
        if tp > 0:
            ctx.save()
            ctx.translate(270, 1180)
            ctx.scale(tp, tp)
            rrect(ctx, -60, -110, 120, 140, 12)
            rgba(ctx, OFF)
            ctx.fill()
            for k in range(2):
                ctx.new_path()
                for i in range(60):
                    yy = -90 + i * 1.8
                    xx = (-22 if k == 0 else 22) + 10 * math.sin(i * 0.9)
                    (ctx.move_to if i == 0 else ctx.line_to)(xx, yy)
                rgba(ctx, COPPER)
                ctx.set_line_width(5)
                ctx.stroke()
            ctx.restore()
            ov.append((self.tx.get("s6tr", "ట్రాన్స్‌ఫార్మర్", "label", OFF255, 38), 270, 1300, prog(t, vo("S6", 3.0), vo("S6", 3.6)), 1))
        # voltage meter: low -> high
        vp = prog(t, vo("S6", 5.4), vo("S6", 6.8))
        if vp > 0:
            ov.append((self.tx.get("s6v", "తక్కువ వోల్టేజ్  →  హై వోల్టేజ్", "head", AMB255, 56), 540, 470, prog(t, vo("S6", 5.2), vo("S6", 5.8)), 1))
            rrect(ctx, 240, 540, 600, 26, 13)
            rgba(ctx, OFF, 0.15)
            ctx.fill()
            rrect(ctx, 243, 543, 594 * eio(vp), 20, 10)
            g = cairo.LinearGradient(240, 0, 840, 0)
            g.add_color_stop_rgb(0, *CYAN)
            g.add_color_stop_rgb(1, *AMBER)
            ctx.set_source(g)
            ctx.fill()
        # towers
        twp = prog(t, vo("S6", 7.0), vo("S6", 8.4))
        towers = [(420, 1210, 330), (620, 1150, 250), (780, 1110, 190), (900, 1090, 140)]
        arms_all = []
        for i, (x, y, h) in enumerate(towers):
            a = cl(twp * 4 - i)
            if a > 0:
                arms_all.append(tower(ctx, x, y, h * back(a) if a < 1 else h, a))
        if len(arms_all) >= 2 or (tp > 0 and arms_all):
            starts = [(300, 1080)] * 4
            chain = [starts] + [arms for arms in arms_all]
            for k in range(4):
                for j in range(len(chain) - 1):
                    p0 = chain[j][k]
                    p1 = chain[j + 1][k]
                    mx = (p0[0] + p1[0]) / 2
                    my = max(p0[1], p1[1]) + 22
                    ctx.move_to(*p0)
                    ctx.curve_to(mx, my, mx, my, *p1)
            rgba(ctx, OFF, 0.55)
            ctx.set_line_width(2)
            ctx.stroke()
            # amber pulses along the lines
            if twp >= 1:
                for k in (1, 3):
                    for j in range(len(chain) - 1):
                        p0 = chain[j][k]
                        p1 = chain[j + 1][k]
                        for q in range(2):
                            u = (t * 0.9 + q * 0.5 + j * 0.25) % 1.0
                            mx = (p0[0] + p1[0]) / 2
                            my = max(p0[1], p1[1]) + 22
                            # quadratic-ish bezier point
                            x = (1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * mx + 3 * (1 - u) * u * u * mx + u ** 3 * p1[0]
                            y = (1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * my + 3 * (1 - u) * u * u * my + u ** 3 * p1[1]
                            radial_glow(ctx, x, y, 22, AMBER, 0.8)
                            ctx.arc(x, y, 5, 0, 2 * math.pi)
                            rgba(ctx, AMBER)
                            ctx.fill()
        ss = back(prog(t, vo("S6", 9.0), vo("S6", 9.7)))
        if ss > 0:
            ctx.save()
            ctx.translate(990, 1080)
            ctx.scale(ss, ss)
            ctx.rectangle(-46, -40, 92, 40)
            rgba(ctx, OFF)
            ctx.fill()
            for k in range(3):
                ctx.rectangle(-36 + k * 28, -62, 14, 22)
            ctx.fill()
            ctx.restore()
            ov.append((self.tx.get("s6ss", "సబ్‌స్టేషన్", "label", OFF255, 34), 960, 1000, prog(t, vo("S6", 9.3), vo("S6", 9.9)), 1))
        # village houses light up
        hp = prog(t, vo("S6", 10.6), vo("S6", 13.0))
        for i, (x, u) in enumerate(self.houses):
            y = 1350 - (i % 2) * 24
            ctx.move_to(x - 44, y)
            ctx.line_to(x, y - 40)
            ctx.line_to(x + 44, y)
            ctx.close_path()
            rgba(ctx, SAGE)
            ctx.fill()
            ctx.rectangle(x - 34, y, 68, 54)
            rgba(ctx, SLATE3)
            ctx.fill()
            lit = cl((hp - i / 12) * 4)
            ctx.rectangle(x - 12, y + 14, 24, 24)
            rgba(ctx, AMBER, 0.15 + 0.85 * lit)
            ctx.fill()
            if lit > 0:
                radial_glow(ctx, x, y + 26, 70, AMBER, 0.35 * lit)
        return ov

    def S7(self, ctx, t):
        ov = []
        hill_path(ctx, [(0, 1180), (180, 1110), (380, 1170), (600, 1080), (820, 1150), (1080, 1100)], base=1500)
        rgba(ctx, DEEP)
        ctx.fill()
        lp = eio(prog(t, 0.2, 2.4))
        pts = [(0, 1180), (180, 1110), (380, 1170), (600, 1080), (820, 1150), (1080, 1100)]

        def ln():
            ctx.save()
            ctx.rectangle(0, 0, W * lp, H)
            ctx.clip()
            ctx.new_path()
            smooth_line(ctx, pts)
            ctx.restore()
        ctx.save()
        ctx.rectangle(0, 0, W * lp, H)
        ctx.clip()
        glow_stroke(ctx, lambda: smooth_line(ctx, pts), AMBER, 3, 1.0, 1.3)
        ctx.restore()
        rgba(ctx, SLATE)
        ctx.rectangle(0, 1495, W, H)
        ctx.fill()
        items = [(220, "ఎత్తు", 0.15, "m"), (540, "నీరు", 1.3, "d"), (860, "ఇంజనీరింగ్", 2.5, "g")]
        for x, lab, at, kind in items:
            a = back(prog(t, vo("S7", at), vo("S7", at) + 0.6))
            if a <= 0:
                continue
            ctx.arc(x, 600, 95 * a, 0, 2 * math.pi)
            rgba(ctx, SLATE3)
            ctx.fill()
            if kind == "m":
                mountain_icon(ctx, x, 610, 0.95 * a, SAGE, 1)
            elif kind == "d":
                drop_icon(ctx, x, 605, 0.85 * a, CYAN, 1)
            else:
                gear_icon(ctx, x, 600, 1.05 * a, AMBER, 1, t)
            ov.append((self.tx.get("s7" + kind, lab, "label", OFF255, 40), x, 740, prog(t, vo("S7", at), vo("S7", at) + 0.5), 1))
        for x, at in ((380, 1.0), (700, 2.2)):
            ov.append((self.tx.get("s7plus", "+", "head", AMB255, 80), x, 600, prog(t, vo("S7", at), vo("S7", at) + 0.4), 1))
        tp = prog(t, vo("S7", 3.5), vo("S7", 4.2))
        ov.append((self.tx.get("s7title", "మోతుగూడం పవర్ కథ", "head", AMB255, 100, glow=AMB255), 540, 900, tp, 0.96 + 0.04 * eo(tp)))
        ov.append((self.tx.get("s7cap", "లోయర్ సీలేరు జల విద్యుత్ కేంద్రం  |  మోతుగూడం", "label", OFF255, 36), 540, 1000, prog(t, vo("S7", 4.2), vo("S7", 4.8)), 1))
        fp = prog(t, vo("S7", 6.8), vo("S7", 7.3))
        if fp > 0:
            pulse = 1 + 0.04 * math.sin(t * 5)
            ctx.save()
            ctx.translate(540, 1300)
            ctx.scale(back(fp) * pulse, back(fp) * pulse)
            rrect(ctx, -230, -55, 460, 110, 55)
            rgba(ctx, CYAN)
            ctx.fill()
            ctx.restore()
            ov.append((self.tx.get("s7f", "ఫాలో అవ్వండి", "head", OFF255, 66), 540, 1302, fp, back(fp) * pulse))
        return ov


# ------------------------------------------------------------------ chrome (progress, chips, tracker)
STEP_OF = {"S3": 0, "S4": 1, "S5": 2, "S6": 3}
STEP_LAB = ["నీరు", "ప్రెషర్", "ఉత్పత్తి", "ప్రయాణం"]
CHIP = {"S2": "చరిత్ర & భౌగోళికం", "S3": "దశ 1 · నీరు", "S4": "దశ 2 · ప్రెషర్", "S5": "దశ 3 · ఉత్పత్తి",
        "S6": "దశ 4 · ప్రయాణం"}


class Renderer:
    def __init__(self):
        self.sc = Scenes()
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.tx = self.sc.tx
        self.tracker_lab = [text_sprite(s, font(F_SUB, 30, bold=True), fill=OFF255, max_w=None, shadow=0.0) for s in STEP_LAB]
        self.chips = {k: text_sprite(v, font(F_SUB, 38, bold=True), fill=(22, 38, 32), max_w=None, shadow=0.0) for k, v in CHIP.items()}

    def scene_layer(self, idx, t):
        name, st, en, _ = SCENES[idx]
        lt = t - st + SHIFT
        ctx = cairo.Context(self.surf)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        background(ctx, t)
        ov = getattr(self.sc, name)(ctx, lt)
        self.surf.flush()
        buf = np.ndarray((H, W, 4), np.uint8, self.surf.get_data()).copy()
        a = buf[..., [2, 1, 0]].astype(np.float32) / 255.0
        for sp, x, y, op, s in ov:
            if op > 0.003:
                a = overlay(a, sp, x, y, op, s)
        return a

    def chrome(self, a, t, idx):
        name, st, en, _ = SCENES[idx]
        lt = t - st
        ctx_s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, 140)
        # progress bar (top)
        bar = int(W * t / TOTAL)
        a[0:5, :] = a[0:5, :] * 0.6 + np.array(OFF) * 0.4 * 0.3
        a[0:5, :bar] = np.array(AMBER)
        if bar > 2:
            a[5:9, max(0, bar - 60):bar] = a[5:9, max(0, bar - 60):bar] * 0.6 + np.array(AMBER) * 0.4
        # chip
        if name in self.chips:
            op = prog(lt, 0.2, 0.7) * (1 - prog(lt, en - st - 0.5, en - st))
            sp = self.chips[name]
            cw, ch = sp.width - 40, 70
            x0, y0 = int(540 - cw / 2 - 30), 150
            if op > 0:
                yy, xx = np.mgrid[y0:y0 + ch, x0:x0 + cw + 60]
                r = ch / 2
                cxl, cxr = x0 + r, x0 + cw + 60 - r
                dx = np.maximum(0, np.maximum(cxl - xx, xx - cxr))
                dy = yy - (y0 + r)
                m = np.clip(r - np.sqrt(dx * dx + dy * dy) + 0.5, 0, 1)[..., None] * op
                col = np.array(CYAN if name != "S2" else SAGE)
                a[y0:y0 + ch, x0:x0 + cw + 60] = a[y0:y0 + ch, x0:x0 + cw + 60] * (1 - m) + col * m
                a = overlay(a, sp, 540, y0 + ch / 2 + 2, op)
        # step tracker
        if name in STEP_OF:
            cur = STEP_OF[name]
            op = 1.0
            if name == "S3":
                op = prog(lt, 0.2, 0.8)
            if name == "S6":
                op = 1 - prog(lt, en - st - 0.6, en - st)
            xs = [210, 430, 650, 870]
            y = 1760
            ctx = cairo.Context(self.surf)
            # draw tracker into a small RGBA layer via numpy for speed
            layer = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, 120)
            c2 = cairo.Context(layer)
            c2.move_to(xs[0], 30)
            c2.line_to(xs[-1], 30)
            c2.set_source_rgba(*OFF, 0.25)
            c2.set_line_width(3)
            c2.stroke()
            c2.move_to(xs[0], 30)
            c2.line_to(xs[0] + (xs[-1] - xs[0]) * (cur + prog(lt, 0, en - st)) / 3.0 if cur < 3 else xs[-1], 30)
            c2.set_source_rgba(*CYAN, 1)
            c2.stroke()
            for i, x in enumerate(xs):
                c2.arc(x, 30, 16 if i == cur else 11, 0, 2 * math.pi)
                col = AMBER if i == cur else (CYAN if i < cur else SLATE3)
                c2.set_source_rgba(*col, 1)
                c2.fill()
                if i > cur:
                    c2.arc(x, 30, 11, 0, 2 * math.pi)
                    c2.set_source_rgba(*OFF, 0.4)
                    c2.set_line_width(2)
                    c2.stroke()
            layer.flush()
            lb = np.ndarray((120, W, 4), np.uint8, layer.get_data()).astype(np.float32) / 255.0
            al = lb[..., 3:4] * op
            rgb = lb[..., [2, 1, 0]] / np.maximum(lb[..., 3:4], 1e-4)
            a[y - 30:y + 90] = a[y - 30:y + 90] * (1 - al) + rgb * al
            for i, x in enumerate(xs):
                a = overlay(a, self.tracker_lab[i], x, y + 52, op * (1.0 if i == cur else 0.55))
        return a

    def frame(self, t):
        idx = [i for i, s in enumerate(SCENES) if s[1] <= t < s[2]]
        idx = idx[0] if idx else len(SCENES) - 1
        name, st, en, _ = SCENES[idx]
        a = self.scene_layer(idx, t)
        if idx > 0 and t < st + XF:
            m = eio((t - st) / XF)
            b = self.scene_layer(idx - 1, min(t, st - 1e-3) if False else t)
            a = b * (1 - m) + a * m
        a = self.chrome(a, t, idx)
        # subtitles
        for (t0, t1, sp) in self.tx.subs:
            if t0 - 0.05 <= t <= t1 + 0.1:
                op = prog(t, t0 - 0.05, t0 + 0.1) * (1 - prog(t, t1 - 0.02, t1 + 0.1))
                a = overlay(a, sp, W / 2, 1560 + 10 * (1 - op), op)
        a = a * prog(t, 0, 0.4) * (1 - prog(t, TOTAL - 0.5, TOTAL))
        return np.clip(a, 0, 1)


def worker(ids, bounds, outdir):
    R = Renderer()
    for i in ids:
        tmp = f"{outdir}/tmp_{i:02d}.mp4"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", tmp]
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
        from PIL import Image
        for tt in sys.argv[2:]:
            Image.fromarray((R.frame(float(tt)) * 255).astype(np.uint8)).save(f"/tmp/claude-0/s/343804824573/scratchpad/m_{tt}.png")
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
    write_srt(f"{ROOT}/Mothugudem_Power_Explainer_Telugu.srt")
    print("done")
