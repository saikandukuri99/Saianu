"""Mothugudem power house explainer, cartoon 'simple science' style (9:16, no gaps).
Bright outlined cartoon world (cairo), Telugu karaoke-chunk captions (PIL), a new mini-shot every few seconds."""
import math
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
ROOT = "/home/user/Saianu/mothugudem_reel"
FONTS = "/home/user/Saianu/maredumilli_reel/fonts"
F_SUB = f"{FONTS}/NotoSansTelugu%5Bwdth,wght%5D.ttf"
F_HEAD = f"{FONTS}/Ramabhadra-Regular.ttf"
PI = math.pi


def c(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


OUT = c("2A1D15")
GRASS, GRASS_D, GRASS_L = c("74C24C"), c("4E9A35"), c("8FD465")
HILL1, HILL2, HILL3 = c("B5E39A"), c("97D676"), c("7DC85A")
SKY_T, SKY_B = c("BFE8F6"), c("E8F7FA")
SOIL, SOIL_D, SOIL_L = c("B06A35"), c("8C5126"), c("C98549")
WATER, WATER_D, WATER_L = c("4FB3E8"), c("2E7FB8"), c("A9DDF7")
CONC, CONC_D = c("CBD1D4"), c("9AA4A9")
ROOF, ROOF_D = c("C8553D"), c("9E3B29")
WALL, BRICK = c("F3E6C8"), c("A9433A")
BLUE, BLUE_D = c("2F7A99"), c("1F5A72")
BAMBOO, BAMBOO_D = c("CDA25C"), c("9C7838")
TREE, TREE_L, TRUNK = c("3E9A2E"), c("62B847"), c("7A4E2C")
SKIN, SKIN_D = c("8E5A3C"), c("6E432B")
HAIR = c("1E1410")
TEAL, TEAL_D = c("17897A"), c("0F6358")
YEL, ORANGE, RED = c("F3B33D"), c("E3702F"), c("DD3B30")
SHIRT, SHIRT_D, NAVY = c("7DB2E0"), c("5A8FBE"), c("26324A")
HELMET = c("F8C81C")
COPPER, MAG_R, MAG_B = c("C8783A"), c("E04B3F"), c("3B79D6")
OKG = c("3DBE5A")
BULB = c("FFD84D")
WHITE = (1, 1, 1)

# ------------------------------------------------------------------ timeline (no gaps)
PLAN = [("S1", 12.85, "m1"), ("S2", 16.4, "m2"), ("S3", 16.15, "m3"), ("S4", 17.3, "m4"),
        ("S5", 15.1, "m5"), ("S6", 14.2, "m6"), ("S7", 12.55, "m7")]
SCENES = []
_t = 0.0
for n, d, v in PLAN:
    SCENES.append((n, _t, _t + d, v))
    _t += d
TOTAL = _t
VO_OFF, SHIFT = 0.7, 0.35  # VO starts at scene-internal 0.7; internal = local + SHIFT
VO_DELAY = VO_OFF - SHIFT

WORDS = {
    "m1": "మనం .151|ఇంట్లో .562|స్విచ్ .882|వేయగానే 1.202|లైట్ 1.802|వెలుగుతుంది 2.082|కానీ 2.962|ఏజెన్సీ 3.682|కొండల 4.122|మధ్య 4.455|ఉన్న 4.722|మోతుగూడం 5.042|పవర్ 5.602|హౌస్‌లో 5.842|ఆ 6.562|కరెంట్ 6.722|ఎలా 7.122|పుడుతుందో 7.389|ఎలా 8.242|మొదలైందో 8.509|మీకు 9.218|తెలుసా? 9.422|రెండు 10.242|నిమిషాల్లో 10.482|పూర్తి 11.138|కథ 11.442|చూద్దాం! 11.682|_ 12.24",
    "m2": "తూర్పు .075|కనుమలలోని .401|ఎత్తైన 1.148|కొండలు 1.721|దట్టమైన 2.481|అడవులు 3.148|వాటి 3.881|మధ్య 4.188|ప్రవహించే 4.494|నది 5.161|వ్యవస్థ 5.361|ఇవే 6.321|ఈ 6.801|కథకు 6.961|పునాది 7.361|ఎత్తులో 8.108|ఉన్న 8.561|నీటిని 8.801|శక్తిగా 9.228|మార్చగల 9.761|సహజ 10.268|అవకాశం 10.641|ఉండటంతో 11.121|ఈ 12.001|ప్రాంతంలో 12.161|హైడ్రోపవర్ 12.828|ప్రాజెక్టుల 13.521|ఆలోచన 14.041|రూపుదిద్దుకుంది 14.601|_ 15.52",
    "m3": "మొదటి .24|దశ .56|నీరు 1.44|వర్షాకాలంలో 2.28|కొండవాగుల 3.24|ద్వారా 3.92|చేరే 4.267|నీటిని 4.64|రిజర్వాయర్‌లలో 5.24|నిల్వ 6.12|చేస్తారు 6.4|ఇక్కడ 7.2|ముఖ్యమైన 7.472|విషయం 8.0|ఎత్తు! 8.56|ఎంత 9.36|ఎత్తులో 9.68|నీరు 10.12|ఉంటే 10.347|కిందకు 10.933|పడేటప్పుడు 11.307|అంత 12.08|శక్తి 12.4|అంటే 12.96|పొటెన్షియల్ 13.392|ఎనర్జీ 13.92|తయారవుతుంది 14.48|_ 15.52",
    "m4": "రెండో .16|దశ .48|ప్రెషర్ 1.12|ఆ 2.0|నీటిని 2.2|పెద్ద 2.8|పైపుల 3.227|ద్వారా 3.6|అంటే 4.16|పెన్‌స్టాక్ 4.576|ద్వారా 5.12|వేగంగా 5.76|కిందకు 6.34|పంపిస్తారు 6.667|ఆ 7.44|వేగంతో 7.68|పవర్ 8.347|హౌస్‌లోని 8.64|టర్బైన్ 9.2|బ్లేడ్లు 9.6|వేగంగా 10.16|తిరుగుతాయి 10.64|ఇది 11.28|పూర్తిగా 11.6|మెకానికల్ 12.267|మ్యాజిక్! 12.816|నీటి 13.52|బరువు 13.92|వేగం 14.48|కలిసి 14.92|రొటేషన్‌గా 15.48|మారుతాయి 16.107|_ 16.72",
    "m5": "మూడో 1.04|దశ 1.36|విద్యుత్ 2.12|ఉత్పత్తి 2.56|తిరుగుతున్న 3.46|టర్బైన్‌కు 4.027|అనుసంధానమైన 4.747|జనరేటర్ 5.68|లోపల 6.2|అయస్కాంత 6.827|క్షేత్రం 7.44|ద్వారా 7.92|ఆ 8.4|కదలిక 8.56|ఎలక్ట్రికల్ 9.2|ఎనర్జీగా 9.76|మారుతుంది 10.32|ఇక్కడే 11.093|నీటి 11.92|కథ 12.24|కరెంట్ 12.8|కథగా 13.2|మారుతుంది! 13.6|_ 14.48",
    "m6": "చివరి .16|దశ .48|ప్రయాణం 1.28|జనరేటర్ 2.4|నుండి 2.92|వచ్చిన 3.2|పవర్‌ను 3.6|ట్రాన్స్‌ఫార్మర్ 4.24|ద్వారా 4.96|హై 5.44|వోల్టేజ్‌గా 5.68|మార్చి 6.32|టవర్లు 7.04|లైన్ల 7.84|గ్రిడ్ 8.24|ద్వారా 8.5|సబ్‌స్టేషన్లకు 8.96|పంపుతారు 9.76|అక్కడి 10.56|నుండి 10.88|మన 11.307|ఊళ్లకు 11.6|ఇళ్లకు 12.347|చేరుతుంది 12.84|_ 13.6",
    "m7": "కొండల .151|ఎత్తు .485|నీటి 1.285|ప్రవాహం 1.605|ఇంజనీరింగ్ 2.485|ఈ 3.525|మూడింటి 3.765|కలయికే 4.245|మోతుగూడం 5.045|పవర్ 5.765|కథ 6.085|ఇలాంటి 6.805|ఇంకా 7.445|క్లియర్ 7.845|ఎక్స్‌ప్లెయినర్స్ 8.165|కావాలంటే 8.725|ఫాలో 9.472|అవ్వండి! 9.765|_ 10.405",
}


def chunks_for(vo):
    ws = [(w.rsplit(" ", 1)[0], float(w.rsplit(" ", 1)[1])) for w in WORDS[vo].split("|")]
    out, cur = [], []
    for i, (w, s) in enumerate(ws[:-1]):
        if cur and (len(cur) >= 2 or s - cur[0][1] > 0.75 or len(cur[0][0]) > 9 or len(w) > 9):
            out.append(cur)
            cur = []
        cur.append((w, s))
        if w.endswith(("?", "!")):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    res = []
    for k, ch in enumerate(out):
        st = ch[0][1]
        en = out[k + 1][0][1] if k + 1 < len(out) else ws[-1][1]
        res.append((st, en, " ".join(w for w, _ in ch)))
    return res


CAPS = []
for n, st, en, v in SCENES:
    for a, b, txt in chunks_for(v):
        CAPS.append((st + VO_DELAY + a, st + VO_DELAY + b, txt))

# full-sentence subtitles for the SRT file
SENT = {
    "m1": [(0.15, "మనం ఇంట్లో స్విచ్ వేయగానే లైట్ వెలుగుతుంది."), (2.96, "కానీ ఏజెన్సీ కొండల మధ్య ఉన్న మోతుగూడం పవర్ హౌస్‌లో"), (6.56, "ఆ కరెంట్ ఎలా పుడుతుందో, ఎలా మొదలైందో మీకు తెలుసా?"), (10.24, "రెండు నిమిషాల్లో పూర్తి కథ చూద్దాం."), (12.25, None)],
    "m2": [(0.07, "తూర్పు కనుమలలోని ఎత్తైన కొండలు, దట్టమైన అడవులు,"), (3.88, "వాటి మధ్య ప్రవహించే నది వ్యవస్థ..."), (6.32, "ఇవే ఈ కథకు పునాది."), (8.1, "ఎత్తులో ఉన్న నీటిని శక్తిగా మార్చగల సహజ అవకాశం ఉండటంతో,"), (12.0, "ఈ ప్రాంతంలో హైడ్రోపవర్ ప్రాజెక్టుల ఆలోచన రూపుదిద్దుకుంది."), (15.55, None)],
    "m3": [(0.24, "మొదటి దశ... నీరు."), (2.28, "వర్షాకాలంలో కొండవాగుల ద్వారా చేరే నీటిని"), (5.24, "రిజర్వాయర్‌లలో నిల్వ చేస్తారు."), (7.2, "ఇక్కడ ముఖ్యమైన విషయం ఎత్తు."), (9.36, "ఎంత ఎత్తులో నీరు ఉంటే, కిందకు పడేటప్పుడు"), (12.08, "అంత శక్తి, అంటే పొటెన్షియల్ ఎనర్జీ, తయారవుతుంది."), (15.55, None)],
    "m4": [(0.16, "రెండో దశ... ప్రెషర్."), (2.0, "ఆ నీటిని పెద్ద పైపుల ద్వారా, అంటే పెన్‌స్టాక్ ద్వారా,"), (5.76, "వేగంగా కిందకు పంపిస్తారు."), (7.44, "ఆ వేగంతో పవర్ హౌస్‌లోని టర్బైన్ బ్లేడ్లు వేగంగా తిరుగుతాయి."), (11.28, "ఇది పూర్తిగా మెకానికల్ మ్యాజిక్."), (13.52, "నీటి బరువు, వేగం కలిసి రొటేషన్‌గా మారుతాయి."), (16.75, None)],
    "m5": [(1.04, "మూడో దశ... విద్యుత్ ఉత్పత్తి."), (3.46, "తిరుగుతున్న టర్బైన్‌కు అనుసంధానమైన జనరేటర్ లోపల,"), (6.83, "అయస్కాంత క్షేత్రం ద్వారా ఆ కదలిక ఎలక్ట్రికల్ ఎనర్జీగా మారుతుంది."), (11.09, "ఇక్కడే... నీటి కథ కరెంట్ కథగా మారుతుంది."), (14.5, None)],
    "m6": [(0.16, "చివరి దశ... ప్రయాణం."), (2.4, "జనరేటర్ నుండి వచ్చిన పవర్‌ను ట్రాన్స్‌ఫార్మర్ ద్వారా హై వోల్టేజ్‌గా మార్చి,"), (7.04, "టవర్లు, లైన్ల గ్రిడ్ ద్వారా సబ్‌స్టేషన్లకు పంపుతారు."), (10.56, "అక్కడి నుండి మన ఊళ్లకు, ఇళ్లకు చేరుతుంది."), (13.6, None)],
    "m7": [(0.15, "కొండల ఎత్తు, నీటి ప్రవాహం, ఇంజనీరింగ్..."), (3.52, "ఈ మూడింటి కలయికే మోతుగూడం పవర్ కథ."), (6.8, "ఇలాంటి ఇంకా క్లియర్ ఎక్స్‌ప్లెయినర్స్ కావాలంటే ఫాలో అవ్వండి."), (10.4, None)],
}


# ------------------------------------------------------------------ math helpers
def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, a, b):
    return cl((t - a) / (b - a)) if b > a else float(t >= a)


def eio(x):
    x = cl(x)
    return x * x * (3 - 2 * x)


def back(x):
    x = cl(x)
    k = 1.9
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


# ------------------------------------------------------------------ cairo drawing primitives
def src(ctx, col, a=1.0):
    ctx.set_source_rgba(col[0], col[1], col[2], a)


def fs(ctx, col, lw=4.0, a=1.0):
    src(ctx, col, a)
    ctx.fill_preserve()
    src(ctx, OUT, a)
    ctx.set_line_width(lw)
    ctx.stroke()


def ell(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, 2 * PI)
    ctx.restore()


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


def limb(ctx, pts, w, col, a=1.0, ow=7):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw, cc in ((w + ow, OUT), (w, col)):
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        src(ctx, cc, a)
        ctx.set_line_width(lw)
        ctx.stroke()


def smooth(ctx, pts):
    ctx.move_to(*pts[0])
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        mx = (x0 + x1) / 2
        ctx.curve_to(mx, y0, mx, y1, x1, y1)


def glow(ctx, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * PI)
    ctx.fill()


def shadow(ctx, x, y, rx, ry=None, a=0.22):
    ell(ctx, x, y, rx, ry or rx * 0.22)
    ctx.set_source_rgba(0.12, 0.30, 0.08, a)
    ctx.fill()


RNG = np.random.default_rng(11)
TUFTS = [(RNG.uniform(0, W), RNG.uniform(0, H), RNG.uniform(0.7, 1.3)) for _ in range(260)]
STONES = [(RNG.uniform(0, W), RNG.uniform(1800, 1915), RNG.uniform(5, 14)) for _ in range(40)]
PATCHES = [(RNG.uniform(0, W), RNG.uniform(0, H), RNG.uniform(80, 220)) for _ in range(14)]
CLOUDS = [(RNG.uniform(0, W), RNG.uniform(80, 420), RNG.uniform(0.7, 1.3)) for _ in range(5)]


def ground(ctx, top=0.0, soil=True):
    ctx.rectangle(0, top, W, H - top)
    src(ctx, GRASS)
    ctx.fill()
    for (x, y, r) in PATCHES:
        if y > top + r * 0.3:
            ell(ctx, x, y, r, r * 0.35)
            src(ctx, GRASS_L, 0.35)
            ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    src(ctx, GRASS_D)
    ctx.set_line_width(3)
    for (x, y, s) in TUFTS:
        if y > top + 20 and y < 1770:
            for dx, ang in ((-6, -0.5), (0, 0.0), (6, 0.5)):
                ctx.move_to(x + dx * s, y)
                ctx.line_to(x + dx * s + math.sin(ang) * 12 * s, y - 16 * s)
    ctx.stroke()
    if soil:
        ctx.rectangle(0, 1772, W, 10)
        src(ctx, GRASS_D)
        ctx.fill()
        ctx.rectangle(0, 1782, W, H - 1782)
        src(ctx, SOIL)
        ctx.fill()
        for (x, y, r) in STONES:
            ell(ctx, x, y, r, r * 0.6)
            src(ctx, SOIL_D if r < 10 else SOIL_L)
            ctx.fill()


def sky_hills(ctx, t, horizon=820, far=True):
    g = cairo.LinearGradient(0, 0, 0, horizon)
    g.add_color_stop_rgb(0, *SKY_T)
    g.add_color_stop_rgb(1, *SKY_B)
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, horizon + 10)
    ctx.fill()
    for (x, y, s) in CLOUDS:
        xx = (x + t * 14 * s) % (W + 300) - 150
        for dx, dy, r in ((-60, 8, 42), (-15, -18, 56), (40, -6, 48), (85, 12, 36)):
            ell(ctx, xx + dx * s, y + dy * s, r * s, r * s * 0.9)
        src(ctx, WHITE, 0.95)
        ctx.fill()
    if far:
        smooth(ctx, [(-50, horizon - 230), (200, horizon - 330), (430, horizon - 250), (700, horizon - 360), (1130, horizon - 240)])
        ctx.line_to(1130, horizon + 50)
        ctx.line_to(-50, horizon + 50)
        ctx.close_path()
        src(ctx, HILL1)
        ctx.fill()
    smooth(ctx, [(-50, horizon - 110), (260, horizon - 200), (560, horizon - 120), (860, horizon - 210), (1130, horizon - 130)])
    ctx.line_to(1130, horizon + 50)
    ctx.line_to(-50, horizon + 50)
    ctx.close_path()
    src(ctx, HILL2)
    ctx.fill()
    ground(ctx, horizon)


def river_path(ctx, pts, w, t):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, col in ((w + 12, OUT), (w, WATER)):
        smooth(ctx, pts)
        src(ctx, col)
        ctx.set_line_width(lw)
        ctx.stroke()
    smooth(ctx, pts)
    src(ctx, WATER_L, 0.6)
    ctx.set_line_width(w * 0.3)
    ctx.stroke()
    ctx.save()
    smooth(ctx, pts)
    ctx.set_dash([40, 70], -t * 150)
    src(ctx, WHITE, 0.9)
    ctx.set_line_width(6)
    ctx.stroke()
    ctx.restore()


def tree(ctx, x, y, s=1.0, a=1.0):
    shadow(ctx, x, y, 80 * s, 18 * s)
    poly(ctx, [(x - 12 * s, y), (x - 8 * s, y - 120 * s), (x + 8 * s, y - 120 * s), (x + 12 * s, y)])
    fs(ctx, TRUNK, 4 * s ** 0.5, a)
    blobs = [(0, -170, 72), (-58, -135, 56), (58, -135, 56), (-32, -215, 52), (34, -212, 50), (0, -120, 50)]
    for bx, by, r in blobs:
        ctx.new_sub_path()
        ctx.arc(x + bx * s, y + by * s, r * s, 0, 2 * PI)
    src(ctx, OUT, a)
    ctx.set_line_width(9 * s ** 0.6)
    ctx.stroke()
    for bx, by, r in blobs:
        ctx.new_sub_path()
        ctx.arc(x + bx * s, y + by * s, r * s, 0, 2 * PI)
    src(ctx, TREE, a)
    ctx.fill()
    for bx, by, r in blobs[:5]:
        ell(ctx, x + (bx - r * 0.25) * s, y + (by - r * 0.3) * s, r * 0.45 * s, r * 0.32 * s)
        src(ctx, TREE_L, a)
        ctx.fill()


def bush(ctx, x, y, s=1.0):
    blobs = [(-30, -26, 30), (0, -40, 36), (32, -24, 28)]
    for bx, by, r in blobs:
        ctx.new_sub_path()
        ctx.arc(x + bx * s, y + by * s, r * s, 0, 2 * PI)
    src(ctx, OUT)
    ctx.set_line_width(7 * s ** 0.6)
    ctx.stroke()
    for bx, by, r in blobs:
        ctx.new_sub_path()
        ctx.arc(x + bx * s, y + by * s, r * s, 0, 2 * PI)
    src(ctx, TREE)
    ctx.fill()
    ell(ctx, x - 6 * s, y - 52 * s, 14 * s, 9 * s)
    src(ctx, TREE_L)
    ctx.fill()


def fence(ctx, x0, x1, y, s=1.0, gap=None):
    for ry in (y - 40 * s, y - 92 * s):
        limb(ctx, [(x0, ry), (x1, ry)], 9 * s, BAMBOO, ow=6)
    x = x0
    while x <= x1:
        if not (gap and gap[0] < x < gap[1]):
            limb(ctx, [(x, y), (x, y - 125 * s)], 12 * s, BAMBOO, ow=6)
            ctx.rectangle(x - 6 * s, y - 70 * s, 12 * s, 4 * s)
            src(ctx, BAMBOO_D)
            ctx.fill()
        x += 48 * s


def house(ctx, x, y, w=900, h=640, bulb_on=0.0, t=0.0):
    """Village house with tiled roof; (x,y) = bottom centre."""
    L, R, T = x - w / 2, x + w / 2, y - h
    rr(ctx, L, T + 110, w, h - 110, 6)
    fs(ctx, WALL, 4)
    ctx.rectangle(L, y - 90, w, 90)
    fs(ctx, BRICK, 4)
    for k in range(6):
        ctx.move_to(L, y - 90 + k * 15)
        ctx.line_to(R, y - 90 + k * 15)
    src(ctx, OUT, 0.25)
    ctx.set_line_width(2)
    ctx.stroke()
    # roof
    poly(ctx, [(L - 40, T + 130), (L, T), (R, T), (R + 40, T + 130)])
    fs(ctx, ROOF, 5)
    for k in range(1, 5):
        yy = T + k * 26
        ctx.move_to(L - 40 * k / 5, yy)
        ctx.line_to(R + 40 * k / 5, yy)
    src(ctx, ROOF_D)
    ctx.set_line_width(3)
    ctx.stroke()
    xx = L
    while xx < R:
        ctx.move_to(xx, T)
        ctx.line_to(xx - 8, T + 128)
        xx += 34
    src(ctx, ROOF_D, 0.6)
    ctx.set_line_width(2)
    ctx.stroke()
    # pillars
    for px in (L + 60, R - 60):
        ctx.rectangle(px - 14, T + 130, 28, h - 220)
        fs(ctx, c("8A5A35"), 3)
    # door
    dx = x - 150
    ctx.rectangle(dx - 95, T + 210, 190, h - 300)
    fs(ctx, c("E9D9B4"), 4)
    for k in (-1, 1):
        rr(ctx, dx + (k - 1) * 40 + (0 if k < 0 else 0) - (0 if k < 0 else -80) - 40 if False else dx + (-80 if k < 0 else 2), T + 226, 78, h - 330, 4)
        fs(ctx, BLUE, 3)
        for j in range(3):
            rr(ctx, dx + (-68 if k < 0 else 14), T + 246 + j * ((h - 370) / 3), 54, (h - 370) / 3 - 16, 3)
            src(ctx, BLUE_D)
            ctx.fill()
    # mango-leaf toran
    for k in range(9):
        lx = dx - 90 + k * 22
        ell(ctx, lx, T + 214, 7, 15)
        src(ctx, c("3C8F2A"))
        ctx.fill()
        ctx.arc(lx + 11, T + 208, 5, 0, 2 * PI)
        src(ctx, ORANGE)
        ctx.fill()
    # window with shutters
    wx = x + 190
    ctx.rectangle(wx - 85, T + 230, 170, 160)
    fs(ctx, c("3A2A22"), 4)
    for k in range(5):
        ctx.move_to(wx - 85 + k * 34 + 17, T + 230)
        ctx.line_to(wx - 85 + k * 34 + 17, T + 390)
    src(ctx, c("6B5446"))
    ctx.set_line_width(4)
    ctx.stroke()
    for sx in (wx - 135, wx + 88):
        ctx.rectangle(sx, T + 224, 47, 172)
        fs(ctx, BLUE, 3)
        for j in range(6):
            ctx.move_to(sx + 6, T + 240 + j * 26)
            ctx.line_to(sx + 41, T + 240 + j * 26)
        src(ctx, BLUE_D)
        ctx.set_line_width(3)
        ctx.stroke()
    # bulb under the eave
    bx, by = x + 10, T + 150
    ctx.move_to(bx, T + 128)
    ctx.line_to(bx, by)
    src(ctx, OUT)
    ctx.set_line_width(3)
    ctx.stroke()
    if bulb_on > 0:
        glow(ctx, bx, by + 22, 260, BULB, 0.55 * bulb_on)
        for i in range(10):
            a_ = i * 2 * PI / 10 + t * 0.4
            ctx.move_to(bx + 38 * math.cos(a_), by + 22 + 38 * math.sin(a_))
            ctx.line_to(bx + (52 + 8 * math.sin(t * 6 + i)) * math.cos(a_), by + 22 + (52 + 8 * math.sin(t * 6 + i)) * math.sin(a_))
        src(ctx, ORANGE, bulb_on)
        ctx.set_line_width(4)
        ctx.stroke()
    ctx.arc(bx, by + 22, 20, 0, 2 * PI)
    col = tuple(c("E8E4D8")[i] * (1 - bulb_on) + BULB[i] * bulb_on for i in range(3))
    fs(ctx, col, 3)
    return (bx, by + 22)


def small_house(ctx, x, y, s, lit=0.0, roof=ROOF):
    shadow(ctx, x, y, 70 * s, 12 * s)
    ctx.rectangle(x - 55 * s, y - 70 * s, 110 * s, 70 * s)
    fs(ctx, WALL, 3)
    poly(ctx, [(x - 70 * s, y - 66 * s), (x, y - 120 * s), (x + 70 * s, y - 66 * s)])
    fs(ctx, roof, 3)
    ctx.rectangle(x - 15 * s, y - 40 * s, 30 * s, 40 * s)
    fs(ctx, BLUE, 2.5)
    for wx in (-38, 24):
        ctx.rectangle(x + wx * s, y - 58 * s, 16 * s, 16 * s)
        col = tuple(c("3A2A22")[i] * (1 - lit) + BULB[i] * lit for i in range(3))
        fs(ctx, col, 2.5)
        if lit > 0:
            glow(ctx, x + (wx + 8) * s, y - 50 * s, 46 * s, BULB, 0.45 * lit)


# ------------------------------------------------------------------ characters
def arm_pts(sx, sy, a1, a2, L1, L2, side):
    a1r, a2r = math.radians(a1) * side, math.radians(a2) * side
    ex, ey = sx + L1 * math.sin(a1r), sy + L1 * math.cos(a1r)
    hx, hy = ex + L2 * math.sin(a2r), ey + L2 * math.cos(a2r)
    return (sx, sy), (ex, ey), (hx, hy)


POSES = {  # (right a1, a2), (left a1, a2) ; angles from straight-down, + = outward
    "stand": ((10, 6), (10, 6)),
    "reach": ((128, 128), (8, 4)),
    "think": ((-18, -150), (12, 50)),
    "point_up": ((150, 168), (10, 6)),
    "point": ((80, 70), (10, 6)),
    "happy": ((135, 165), (135, 165)),
    "wave": ((140, 170), (10, 6)),
    "thumb": ((45, 150), (10, 6)),
    "present": ((60, 40), (60, 40)),
}


def pose_angles(name, t):
    (ra1, ra2), (la1, la2) = POSES[name]
    if name == "wave":
        ra2 = 170 + 22 * math.sin(t * 9)
    if name == "happy":
        k = 8 * math.sin(t * 7)
        ra2 += k
        la2 -= k
    return (ra1, ra2), (la1, la2)


def face(ctx, hx, hy, s, t, smile=True):
    blink = (t % 3.3) < 0.12
    for ex in (-11, 11):
        if blink:
            ctx.move_to(hx + (ex - 5) * s, hy - 2 * s)
            ctx.line_to(hx + (ex + 5) * s, hy - 2 * s)
            src(ctx, OUT)
            ctx.set_line_width(2.5 * s)
            ctx.stroke()
        else:
            ell(ctx, hx + ex * s, hy - 2 * s, 3.6 * s, 4.4 * s)
            src(ctx, OUT)
            ctx.fill()
        ctx.move_to(hx + (ex - 7) * s, hy - 13 * s)
        ctx.line_to(hx + (ex + 6) * s, hy - 14 * s)
        src(ctx, HAIR)
        ctx.set_line_width(2.5 * s)
        ctx.stroke()
    ctx.move_to(hx + 1 * s, hy + 2 * s)
    ctx.line_to(hx + 4 * s, hy + 10 * s)
    ctx.line_to(hx - 1 * s, hy + 11 * s)
    src(ctx, SKIN_D)
    ctx.set_line_width(2 * s)
    ctx.stroke()
    ctx.arc(hx, hy + 13 * s, 9 * s, 0.15 * PI, 0.85 * PI) if smile else ctx.move_to(hx - 6 * s, hy + 19 * s)
    src(ctx, c("5A2A1E"))
    ctx.set_line_width(2.6 * s)
    ctx.stroke()


def woman(ctx, x, y, s=1.0, pose="stand", t=0.0, flip=1):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * flip, s)
    shadow(ctx, 0, 0, 78, 16)
    (ra1, ra2), (la1, la2) = pose_angles(pose, t)
    sh = (-34, -292), (34, -292)
    # back arm (left)
    p = arm_pts(-34, -292, la1, la2, 72, 66, -1)
    limb(ctx, [p[0], p[1], p[2]], 17, SKIN, ow=6)
    ctx.arc(p[2][0], p[2][1] - 10, 9, 0, 2 * PI)
    src(ctx, ORANGE)
    ctx.set_line_width(4)
    ctx.stroke()
    # feet
    for fx in (-20, 20):
        ell(ctx, fx, -8, 18, 9)
        fs(ctx, SKIN, 3)
        ctx.move_to(fx - 14, -6)
        ctx.line_to(fx + 14, -6)
        src(ctx, c("6B3A20"))
        ctx.set_line_width(4)
        ctx.stroke()
    # saree skirt
    ctx.move_to(-42, -212)
    ctx.curve_to(-50, -150, -60, -60, -62, -14)
    ctx.line_to(62, -14)
    ctx.curve_to(60, -60, 50, -150, 42, -212)
    ctx.close_path()
    fs(ctx, TEAL, 4)
    ctx.save()
    ctx.move_to(-42, -212)
    ctx.curve_to(-50, -150, -60, -60, -62, -14)
    ctx.line_to(62, -14)
    ctx.curve_to(60, -60, 50, -150, 42, -212)
    ctx.close_path()
    ctx.clip()
    for yy in range(-200, -40, 26):
        for xx in range(-60, 61, 22):
            ctx.arc(xx + (yy // 26 % 2) * 11, yy, 2.4, 0, 2 * PI)
            src(ctx, YEL, 0.9)
            ctx.fill()
    ctx.rectangle(-70, -44, 140, 30)
    src(ctx, ORANGE)
    ctx.fill()
    ctx.rectangle(-70, -40, 140, 6)
    src(ctx, YEL)
    ctx.fill()
    for px in (-8, 6, 20):
        ctx.move_to(px, -205)
        ctx.line_to(px + px * 0.25, -46)
    src(ctx, TEAL_D)
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()
    # midriff + blouse
    rr(ctx, -34, -232, 68, 26, 8)
    fs(ctx, SKIN, 3)
    rr(ctx, -38, -306, 76, 80, 16)
    fs(ctx, YEL, 4)
    # pallu
    poly(ctx, [(-38, -300), (-6, -306), (44, -214), (20, -206)])
    fs(ctx, TEAL, 3.5)
    ctx.move_to(-6, -306)
    ctx.line_to(44, -214)
    src(ctx, ORANGE)
    ctx.set_line_width(5)
    ctx.stroke()
    # front arm (right)
    p = arm_pts(34, -292, ra1, ra2, 72, 66, 1)
    limb(ctx, [p[0], p[1], p[2]], 17, SKIN, ow=6)
    ctx.arc(p[0][0], p[0][1] + 6, 15, 0, 2 * PI)
    fs(ctx, YEL, 3)
    ctx.arc(p[2][0], p[2][1], 10, 0, 2 * PI)
    fs(ctx, SKIN, 3)
    # neck + head
    ctx.rectangle(-9, -322, 18, 22)
    fs(ctx, SKIN, 3)
    ctx.arc(-20, -372, 17, 0, 2 * PI)  # bun
    fs(ctx, HAIR, 3)
    ell(ctx, 0, -352, 31, 36)
    fs(ctx, SKIN, 4)
    ctx.move_to(-31, -350)
    ctx.curve_to(-34, -392, 34, -398, 31, -352)
    ctx.curve_to(18, -372, -8, -380, -31, -350)
    ctx.close_path()
    fs(ctx, HAIR, 3)
    face(ctx, 0, -350, 1.0, t)
    ctx.arc(0, -366, 3.2, 0, 2 * PI)
    src(ctx, RED)
    ctx.fill()
    for ex in (-31, 31):
        ctx.arc(ex, -340, 4, 0, 2 * PI)
        src(ctx, YEL)
        ctx.fill()
    ctx.restore()
    return p[2]


def engineer(ctx, x, y, s=1.0, pose="stand", t=0.0, flip=1):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s * flip, s)
    shadow(ctx, 0, 0, 80, 16)
    (ra1, ra2), (la1, la2) = pose_angles(pose, t)
    p = arm_pts(-38, -296, la1, la2, 74, 68, -1)
    limb(ctx, [p[0], p[1]], 26, SHIRT, ow=6)
    limb(ctx, [p[1], p[2]], 17, SKIN, ow=6)
    for fx in (-18, 18):
        limb(ctx, [(fx, -200), (fx * 1.1, -18)], 30, NAVY, ow=6)
        ell(ctx, fx * 1.1 + 6, -10, 22, 11)
        fs(ctx, c("1C1C1C"), 3)
    rr(ctx, -44, -318, 88, 128, 18)
    fs(ctx, SHIRT, 4)
    ctx.rectangle(-44, -212, 88, 16)
    fs(ctx, c("3A2A1E"), 3)
    poly(ctx, [(-16, -318), (0, -296), (16, -318)])
    fs(ctx, WHITE, 3)
    ctx.move_to(0, -296)
    ctx.line_to(0, -212)
    src(ctx, SHIRT_D)
    ctx.set_line_width(3)
    ctx.stroke()
    rr(ctx, 12, -282, 22, 26, 3)
    fs(ctx, WHITE, 2.5)
    ctx.move_to(-14, -316)
    ctx.line_to(-22, -262)
    src(ctx, c("2F6FD0"))
    ctx.set_line_width(3)
    ctx.stroke()
    rr(ctx, -32, -264, 22, 28, 3)
    fs(ctx, WHITE, 2.5)
    p = arm_pts(38, -296, ra1, ra2, 74, 68, 1)
    limb(ctx, [p[0], p[1]], 26, SHIRT, ow=6)
    limb(ctx, [p[1], p[2]], 17, SKIN, ow=6)
    ctx.arc(p[2][0], p[2][1], 11, 0, 2 * PI)
    fs(ctx, SKIN, 3)
    if pose == "thumb":
        limb(ctx, [p[2], (p[2][0], p[2][1] - 18)], 7, SKIN, ow=5)
    ctx.rectangle(-9, -334, 18, 20)
    fs(ctx, SKIN, 3)
    ell(ctx, 0, -364, 32, 36)
    fs(ctx, SKIN, 4)
    face(ctx, 0, -360, 1.0, t + 1.3)
    ctx.move_to(-22, -334)
    ctx.curve_to(-10, -326, 10, -326, 22, -334)
    src(ctx, HAIR)
    ctx.set_line_width(3)
    ctx.stroke()
    # helmet
    ctx.move_to(-38, -372)
    ctx.curve_to(-38, -420, 38, -420, 38, -372)
    ctx.close_path()
    fs(ctx, HELMET, 4)
    rr(ctx, -46, -378, 92, 12, 6)
    fs(ctx, HELMET, 3.5)
    ctx.move_to(0, -412)
    ctx.line_to(0, -380)
    src(ctx, c("D9A400"))
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.restore()
    return p[2]


# ------------------------------------------------------------------ machines & icons
def dam_section(ctx, level, show_label_geom=None):
    """Side cross-section: reservoir left, dam, slope to valley right."""
    # far hills band
    smooth(ctx, [(-40, 520), (220, 430), (520, 500), (820, 420), (1120, 500)])
    ctx.line_to(1120, 1000)
    ctx.line_to(-40, 1000)
    ctx.close_path()
    src(ctx, HILL2)
    ctx.fill()
    # water
    poly(ctx, [(-10, level), (612, level), (612, 1050), (300, 1050), (100, 900), (-10, 820)])
    g = cairo.LinearGradient(0, level, 0, 1050)
    g.add_color_stop_rgb(0, *WATER)
    g.add_color_stop_rgb(1, *WATER_D)
    ctx.set_source(g)
    ctx.fill()
    for k in range(4):
        yy = level + 18 + k * 40
        if yy < 1000:
            ctx.move_to(40 + k * 60, yy)
            ctx.line_to(140 + k * 60, yy)
            ctx.move_to(330 - k * 30, yy + 12)
            ctx.line_to(400 - k * 30, yy + 12)
    src(ctx, WHITE, 0.7)
    ctx.set_line_width(4)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    ctx.move_to(-10, level)
    ctx.line_to(612, level)
    src(ctx, WATER_D)
    ctx.set_line_width(4)
    ctx.stroke()
    # terrain
    ctx.move_to(-10, 700)
    ctx.curve_to(60, 760, 120, 900, 300, 1060)
    ctx.line_to(640, 1060)
    ctx.line_to(700, 1080)
    ctx.curve_to(780, 1160, 860, 1300, 1090, 1330)
    ctx.line_to(1090, 1800)
    ctx.line_to(-10, 1800)
    ctx.close_path()
    fs(ctx, GRASS, 5)
    # soil cut visible
    ctx.move_to(-10, 700)
    ctx.curve_to(60, 760, 120, 900, 300, 1060)
    ctx.line_to(640, 1060)
    ctx.line_to(700, 1080)
    ctx.curve_to(780, 1160, 860, 1300, 1090, 1330)
    ctx.line_to(1090, 1390)
    ctx.curve_to(860, 1360, 760, 1220, 680, 1130)
    ctx.line_to(300, 1120)
    ctx.curve_to(110, 960, 50, 820, -10, 770)
    ctx.close_path()
    fs(ctx, SOIL, 3)
    # dam wall
    poly(ctx, [(600, 1062), (600, 690), (650, 690), (760, 1062)])
    fs(ctx, CONC, 5)
    for k in range(1, 7):
        yy = 690 + k * 53
        ctx.move_to(600, yy)
        ctx.line_to(650 + (yy - 690) * 110 / 372, yy)
    src(ctx, CONC_D)
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.rectangle(592, 672, 66, 18)
    fs(ctx, CONC_D, 3)
    for k in range(4):
        ctx.move_to(596 + k * 20, 672)
        ctx.line_to(596 + k * 20, 650)
    ctx.move_to(592, 652)
    ctx.line_to(660, 652)
    src(ctx, OUT)
    ctx.set_line_width(3)
    ctx.stroke()
    tree(ctx, 900, 1250, 0.55)
    tree(ctx, 1010, 1300, 0.6)
    bush(ctx, 120, 1300, 1.2)
    tree(ctx, 220, 1420, 0.8)


def powerhouse(ctx, x, y, s=1.0, lit=0.0):
    shadow(ctx, x, y, 200 * s, 24 * s)
    ctx.rectangle(x - 170 * s, y - 180 * s, 340 * s, 180 * s)
    fs(ctx, WALL, 4)
    ctx.rectangle(x - 185 * s, y - 205 * s, 370 * s, 30 * s)
    fs(ctx, c("8FA3AD"), 4)
    for k in range(3):
        wx = x + (-120 + k * 90) * s
        rr(ctx, wx, y - 150 * s, 60 * s, 80 * s, 6 * s)
        col = tuple(BLUE[i] * (1 - lit) + BULB[i] * lit for i in range(3))
        fs(ctx, col, 3)
    ctx.rectangle(x + 100 * s, y - 110 * s, 50 * s, 110 * s)
    fs(ctx, c("5D6B73"), 3)


def penstock(ctx, pts, prog_, t, speed=1.0):
    def path():
        smooth(ctx, pts)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    path()
    src(ctx, OUT)
    ctx.set_line_width(62)
    ctx.stroke()
    path()
    src(ctx, c("A7B1B6"))
    ctx.set_line_width(52)
    ctx.stroke()
    path()
    src(ctx, c("C9D1D5"))
    ctx.set_line_width(18)
    ctx.stroke()
    if prog_ > 0:
        ctx.save()
        path()
        ctx.set_dash([26, 30], -t * 260 * speed)
        src(ctx, WATER, prog_)
        ctx.set_line_width(22)
        ctx.stroke()
        ctx.restore()


def runner(ctx, x, y, r, ang, blade_col=WHITE, n=12):
    ctx.arc(x, y, r, 0, 2 * PI)
    fs(ctx, c("2C3A40"), 5)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    for i in range(n):
        ctx.save()
        ctx.rotate(i * 2 * PI / n)
        ctx.move_to(r * 0.25, 0)
        ctx.curve_to(r * 0.5, -r * 0.12, r * 0.75, -r * 0.16, r * 0.95, -r * 0.42)
        ctx.curve_to(r * 0.78, -r * 0.12, r * 0.56, r * 0.06, r * 0.27, r * 0.09)
        ctx.close_path()
        fs(ctx, blade_col, 3)
        ctx.restore()
    ctx.arc(0, 0, r * 0.26, 0, 2 * PI)
    fs(ctx, YEL, 4)
    ctx.arc(0, 0, r * 0.09, 0, 2 * PI)
    src(ctx, OUT)
    ctx.fill()
    ctx.restore()


def tower(ctx, x, y, h, a=1.0):
    w = h * 0.3
    top = y - h
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    pts_l = [(x - w / 2, y), (x - w * 0.07, top + h * 0.1)]
    pts_r = [(x + w / 2, y), (x + w * 0.07, top + h * 0.1)]
    for lw, col in ((max(3, h * 0.022) + 4, OUT), (max(3, h * 0.022), c("9AA4A9"))):
        ctx.move_to(*pts_l[0])
        ctx.line_to(*pts_l[1])
        ctx.line_to(*pts_r[1])
        ctx.line_to(*pts_r[0])
        n = 6
        for i in range(n):
            f0, f1 = i / n, (i + 1) / n
            y0, y1 = y - f0 * h * 0.9, y - f1 * h * 0.9
            h0, h1 = w / 2 * (1 - f0 * 0.86), w / 2 * (1 - f1 * 0.86)
            ctx.move_to(x - h0, y0)
            ctx.line_to(x + h1, y1)
            ctx.move_to(x + h0, y0)
            ctx.line_to(x - h1, y1)
        arms = []
        for fy, aw in ((0.14, 0.5), (0.3, 0.7)):
            yy = top + h * fy
            ctx.move_to(x - h * aw / 2, yy)
            ctx.line_to(x + h * aw / 2, yy)
            arms += [(x - h * aw / 2, yy + h * 0.05), (x + h * aw / 2, yy + h * 0.05)]
        src(ctx, col, a)
        ctx.set_line_width(lw)
        ctx.stroke()
    return arms


def transformer(ctx, x, y, s=1.0):
    shadow(ctx, x, y, 170 * s, 22 * s)
    rr(ctx, x - 120 * s, y - 210 * s, 240 * s, 200 * s, 12 * s)
    fs(ctx, c("8E9CA3"), 5)
    for k in range(7):
        rx = x + (-105 + k * 35) * s
        rr(ctx, rx, y - 190 * s, 20 * s, 160 * s, 6 * s)
        fs(ctx, c("A9B6BC"), 3)
    for k in (-60, 0, 60):
        for j in range(4):
            ell(ctx, x + k * s, y - (222 + j * 18) * s, 18 * s, 7 * s)
            fs(ctx, c("B5652E"), 2.5)
    rr(ctx, x - 40 * s, y - 120 * s, 80 * s, 50 * s, 6 * s)
    fs(ctx, YEL, 3)
    bolt(ctx, x, y - 95 * s, 0.32 * s, OUT)


def bolt(ctx, x, y, s, col, outline=False):
    pts = [(10, -62), (-30, 6), (-4, 6), (-14, 62), (30, -10), (4, -10), (16, -62)]
    poly(ctx, [(x + px * s, y + py * s) for px, py in pts])
    if outline:
        fs(ctx, col, 5)
    else:
        src(ctx, col)
        ctx.fill()


def drop(ctx, x, y, s, col=WATER):
    ctx.move_to(x, y - 60 * s)
    ctx.curve_to(x + 18 * s, y - 30 * s, x + 40 * s, y - 6 * s, x + 40 * s, y + 18 * s)
    ctx.arc(x, y + 18 * s, 40 * s, 0, PI)
    ctx.curve_to(x - 40 * s, y - 6 * s, x - 18 * s, y - 30 * s, x, y - 60 * s)
    ctx.close_path()
    fs(ctx, col, 5)
    ell(ctx, x - 14 * s, y + 8 * s, 8 * s, 14 * s)
    src(ctx, WHITE, 0.7)
    ctx.fill()


def gear(ctx, x, y, s, col, ang):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    n = 10
    for i in range(n * 2):
        r = 52 * s if i % 2 == 0 else 40 * s
        a0, a1 = i * PI / n, (i + 1) * PI / n
        (ctx.move_to if i == 0 else ctx.line_to)(r * math.cos(a0), r * math.sin(a0))
        ctx.line_to(r * math.cos(a1), r * math.sin(a1))
    ctx.close_path()
    fs(ctx, col, 5)
    ctx.arc(0, 0, 16 * s, 0, 2 * PI)
    fs(ctx, WHITE, 4)
    ctx.restore()


def mountain(ctx, x, y, s):
    poly(ctx, [(x - 62 * s, y + 40 * s), (x - 15 * s, y - 46 * s), (x + 8 * s, y - 10 * s), (x + 26 * s, y - 30 * s), (x + 62 * s, y + 40 * s)])
    fs(ctx, HILL3, 5)
    poly(ctx, [(x - 15 * s, y - 46 * s), (x - 28 * s, y - 22 * s), (x - 15 * s, y - 28 * s), (x - 3 * s, y - 22 * s)])
    fs(ctx, WHITE, 3)


def check(ctx, x, y, r):
    ctx.arc(x, y, r, 0, 2 * PI)
    fs(ctx, OKG, 5)
    limb(ctx, [(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], r * 0.22, WHITE, ow=0)


def cross(ctx, x, y, r):
    limb(ctx, [(x - r, y - r), (x + r, y + r)], r * 0.35, RED, ow=7)
    limb(ctx, [(x + r, y - r), (x - r, y + r)], r * 0.35, RED, ow=7)


def clock(ctx, x, y, r, t):
    ctx.arc(x, y, r, 0, 2 * PI)
    fs(ctx, WHITE, 6)
    for i in range(12):
        a = i * PI / 6
        ctx.move_to(x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a))
        ctx.line_to(x + r * 0.9 * math.cos(a), y + r * 0.9 * math.sin(a))
    src(ctx, OUT)
    ctx.set_line_width(4)
    ctx.stroke()
    for L, sp, lw in ((0.55, 0.5, 7), (0.75, 3.0, 4)):
        a = -PI / 2 + t * sp
        ctx.move_to(x, y)
        ctx.line_to(x + r * L * math.cos(a), y + r * L * math.sin(a))
        src(ctx, OUT if lw > 5 else RED)
        ctx.set_line_width(lw)
        ctx.stroke()
    ctx.arc(x, y, 6, 0, 2 * PI)
    src(ctx, OUT)
    ctx.fill()


def idea_bulb(ctx, x, y, s, t, on=1.0):
    glow(ctx, x, y, 150 * s, BULB, 0.5 * on)
    for i in range(8):
        a = -PI + i * PI / 7
        r0, r1 = 66 * s, (88 + 8 * math.sin(t * 7 + i)) * s
        ctx.move_to(x + r0 * math.cos(a), y + r0 * math.sin(a))
        ctx.line_to(x + r1 * math.cos(a), y + r1 * math.sin(a))
    src(ctx, ORANGE, on)
    ctx.set_line_width(6 * s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    ctx.arc(x, y, 48 * s, 0.75 * PI, 2.25 * PI)
    ctx.line_to(x + 22 * s, y + 62 * s)
    ctx.line_to(x - 22 * s, y + 62 * s)
    ctx.close_path()
    fs(ctx, BULB, 5)
    rr(ctx, x - 24 * s, y + 62 * s, 48 * s, 24 * s, 6 * s)
    fs(ctx, c("9AA4A9"), 4)


def battery(ctx, x, y, s, f, t):
    rr(ctx, x - 70 * s, y - 150 * s, 140 * s, 300 * s, 24 * s)
    fs(ctx, WHITE, 6)
    rr(ctx, x - 30 * s, y - 172 * s, 60 * s, 24 * s, 6 * s)
    fs(ctx, c("9AA4A9"), 5)
    hh = 270 * s * f
    if hh > 2:
        rr(ctx, x - 56 * s, y + 136 * s - hh, 112 * s, hh, 14 * s)
        src(ctx, YEL if f < 0.99 else OKG)
        ctx.fill()
    bolt(ctx, x, y, 0.8 * s, OUT)


def sparkle(ctx, x, y, r, a=1.0):
    ctx.move_to(x, y - r)
    ctx.curve_to(x + r * 0.15, y - r * 0.15, x + r * 0.15, y - r * 0.15, x + r, y)
    ctx.curve_to(x + r * 0.15, y + r * 0.15, x + r * 0.15, y + r * 0.15, x, y + r)
    ctx.curve_to(x - r * 0.15, y + r * 0.15, x - r * 0.15, y + r * 0.15, x - r, y)
    ctx.curve_to(x - r * 0.15, y - r * 0.15, x - r * 0.15, y - r * 0.15, x, y - r)
    ctx.close_path()
    src(ctx, c("FFE27A"), a)
    ctx.fill_preserve()
    src(ctx, OUT, a)
    ctx.set_line_width(3)
    ctx.stroke()


def card(ctx, x, y, w, h, a=1.0):
    rr(ctx, x - w / 2 + 6, y - h / 2 + 8, w, h, 26)
    ctx.set_source_rgba(0, 0, 0, 0.18 * a)
    ctx.fill()
    rr(ctx, x - w / 2, y - h / 2, w, h, 26)
    fs(ctx, WHITE, 6, a)


def rain(ctx, x0, x1, y0, y1, t, a=1.0):
    src(ctx, WATER_D, 0.8 * a)
    ctx.set_line_width(4)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(70):
        x = x0 + (i * 137.5) % (x1 - x0)
        y = y0 + ((i * 0.618 + t * 1.6) % 1.0) * (y1 - y0)
        ctx.move_to(x, y)
        ctx.line_to(x - 6, y + 28)
    ctx.stroke()


def raincloud(ctx, x, y, s):
    for dx, dy, r in ((-70, 10, 50), (-20, -22, 66), (44, -6, 58), (95, 14, 44)):
        ctx.new_sub_path()
        ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * PI)
    src(ctx, OUT)
    ctx.set_line_width(9)
    ctx.stroke()
    for dx, dy, r in ((-70, 10, 50), (-20, -22, 66), (44, -6, 58), (95, 14, 44)):
        ctx.new_sub_path()
        ctx.arc(x + dx * s, y + dy * s, r * s, 0, 2 * PI)
    src(ctx, c("E4EBEF"))
    ctx.fill()


# ------------------------------------------------------------------ text sprites
class TX:
    cache = {}

    @classmethod
    def box(cls, text, size=50, fill=(20, 16, 12)):
        key = ("box", text, size)
        if key not in cls.cache:
            f = font(F_SUB, size, bold=True)
            d = ImageDraw.Draw(Image.new("L", (10, 10)))
            b = d.textbbox((0, 0), text, font=f)
            tw, th = b[2] - b[0], b[3] - b[1]
            pw, ph = 34, 22
            im = Image.new("RGBA", (tw + 2 * pw + 16, th + 2 * ph + 20), (0, 0, 0, 0))
            dr = ImageDraw.Draw(im)
            dr.rounded_rectangle((8, 12, tw + 2 * pw + 8, th + 2 * ph + 12), 22, fill=(0, 0, 0, 50))
            dr.rounded_rectangle((3, 3, tw + 2 * pw + 3, th + 2 * ph + 3), 22, fill=(255, 255, 255, 255), outline=(42, 29, 21, 255), width=5)
            dr.text((3 + pw - b[0], 3 + ph - b[1]), text, font=f, fill=fill + (255,))
            cls.cache[key] = im
        return cls.cache[key]

    @classmethod
    def call(cls, text, size=60, fill=(255, 196, 40), head=False, max_w=940):
        key = ("call", text, size, fill, head)
        if key not in cls.cache:
            f = font(F_HEAD, size) if head else font(F_SUB, size, bold=True)
            cls.cache[key] = text_sprite(text, f, fill=fill, stroke=max(4, size // 11), stroke_fill=(42, 29, 21), max_w=max_w, shadow=0.0)
        return cls.cache[key]

    @classmethod
    def plain(cls, text, size=44, fill=(42, 29, 21)):
        key = ("plain", text, size, fill)
        if key not in cls.cache:
            cls.cache[key] = text_sprite(text, font(F_SUB, size, bold=True), fill=fill, stroke=0, max_w=600, shadow=0.0)
        return cls.cache[key]

    @classmethod
    def cap(cls, text):
        key = ("cap", text)
        if key not in cls.cache:
            cls.cache[key] = text_sprite(text, font(F_SUB, 92, bold=True), fill=(255, 255, 255), stroke=9, stroke_fill=(42, 29, 21),
                                         max_w=1000, shadow=0.35)
        return cls.cache[key]


def pop(ov, sprite, x, y, u, t0, keep_to=99.0):
    """append a popping sprite overlay (scale overshoot) if visible"""
    if u < t0:
        return
    op = prog(u, t0, t0 + 0.08) * (1 - prog(u, keep_to, keep_to + 0.2))
    if op <= 0:
        return
    ov.append((sprite, x, y, op, 0.4 + 0.6 * back(prog(u, t0, t0 + 0.35))))


def V(x):
    """VO word time -> scene-internal time"""
    return VO_OFF + x


# ------------------------------------------------------------------ shots
# Each shot: fn(ctx, u, lt, ov) with u = time since shot start, lt = scene-internal time.

def s1_switch(ctx, u, lt, ov):
    ground(ctx, 0)
    on = prog(lt, V(1.25), V(1.4))
    house(ctx, 540, 900, 940, 700, on, lt)
    fence(ctx, -20, 1100, 960, 1.0, gap=(280, 800))
    tree(ctx, 990, 1260, 1.1)
    bush(ctx, 90, 1000, 1.3)
    # switch board on the pillar
    rr(ctx, 800, 660, 76, 110, 10)
    fs(ctx, WHITE, 4)
    ty = 682 if on > 0.5 else 718
    rr(ctx, 822, ty, 32, 36, 6)
    fs(ctx, ORANGE if on > 0.5 else c("D8D2C6"), 3)
    pose = "reach" if lt < V(2.6) else "happy"
    woman(ctx, 560, 1400, 1.75, pose, lt)
    if on > 0:
        pop(ov, TX.call("క్లిక్!", 70), 900, 590, lt, V(1.3), V(2.6))


def s1_powerhouse(ctx, u, lt, ov):
    sky_hills(ctx, lt, 760)
    for x, y, s in ((90, 840, 0.6), (240, 800, 0.5), (860, 790, 0.5), (1010, 830, 0.62), (60, 1000, 0.9), (1020, 1020, 0.85)):
        tree(ctx, x, y, s)
    river_path(ctx, [(-40, 1640), (300, 1500), (640, 1420), (1120, 1380)], 120, lt)
    powerhouse(ctx, 560, 1230, 1.6, prog(u, 1.0, 1.6))
    ov.append((TX.box("పవర్ హౌస్", 50), 560, 1230 - 237 * 1.6, prog(u, 0.3, 0.5), 1.0))
    pop(ov, TX.box("మోతుగూడం", 64), 540, 640, u, V(5.0) - V(2.96))
    pop(ov, TX.box("ఏజెన్సీ కొండలు", 56), 540, 260, u, 0.4)


def s1_question(ctx, u, lt, ov):
    ground(ctx, 0)
    house(ctx, 540, 900, 940, 700, 1.0, lt)
    fence(ctx, -20, 1100, 960, 1.0, gap=(280, 800))
    bush(ctx, 90, 1100, 1.3)
    woman(ctx, 420, 1400, 1.75, "think", lt)
    pop(ov, TX.call("?", 220, (255, 196, 40), head=True), 740, 1020, u, 0.2)
    pop(ov, TX.box("కరెంట్ ఎక్కడి నుండి?", 46), 760, 1220, u, 0.6)
    # dotted wire going off to the hills
    ctx.save()
    ctx.move_to(550, 340)
    ctx.curve_to(760, 280, 900, 290, 1100, 200)
    ctx.set_dash([14, 14], -u * 60)
    src(ctx, OUT)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.restore()


def s1_clock(ctx, u, lt, ov):
    sky_hills(ctx, lt, 900)
    tree(ctx, 120, 1100, 1.0)
    tree(ctx, 960, 1080, 0.9)
    woman(ctx, 300, 1500, 1.35, "point", lt)
    clock(ctx, 700, 980, 170 * back(prog(u, 0.0, 0.4)), u * 3)
    pop(ov, TX.box("2 నిమిషాల్లో!", 60), 700, 720, u, 0.3)


def s2_hills(ctx, u, lt, ov):
    sky_hills(ctx, lt, 1000)
    # extra lush hills with forest
    smooth(ctx, [(-40, 900), (240, 760), (540, 880), (840, 740), (1120, 860)])
    ctx.line_to(1120, 1050)
    ctx.line_to(-40, 1050)
    ctx.close_path()
    src(ctx, HILL3)
    ctx.fill()
    for i in range(16):
        x = 40 + i * 68
        y = 860 + 60 * math.sin(i * 1.3) + 90
        tree(ctx, x, y, 0.42 + 0.08 * math.sin(i))
    for i in range(9):
        tree(ctx, 60 + i * 125, 1250 + 40 * math.sin(i * 2.1), 0.8)
    # birds
    for k in range(4):
        bx = (200 + k * 160 + u * 60) % 1200 - 60
        by = 300 + 40 * math.sin(k * 2 + u)
        ctx.move_to(bx - 18, by - 6)
        ctx.curve_to(bx - 8, by - 14, bx - 4, by - 8, bx, by)
        ctx.curve_to(bx + 4, by - 8, bx + 8, by - 14, bx + 18, by - 6)
        src(ctx, OUT)
        ctx.set_line_width(4)
        ctx.stroke()
    pop(ov, TX.box("తూర్పు కనుమలు", 60), 540, 240, u, 0.2)
    pop(ov, TX.box("దట్టమైన అడవులు", 54), 540, 1320, u, V(2.48) - V(0))


def s2_river(ctx, u, lt, ov):
    ground(ctx, 0)
    river_path(ctx, [(-60, 260), (300, 520), (380, 900), (560, 1250), (880, 1450), (1140, 1560)], 230, lt)
    for x, y, s in ((700, 520, 1.0), (900, 760, 0.9), (680, 980, 0.8), (110, 1500, 1.0), (980, 1220, 0.7), (80, 340, 0.7)):
        tree(ctx, x, y, s)
    bush(ctx, 560, 700, 1.0)
    pop(ov, TX.box("సీలేరు నది", 62), 720, 300, u, 0.2)


def s2_base(ctx, u, lt, ov):
    sky_hills(ctx, lt, 820)
    tree(ctx, 100, 1000, 0.8)
    tree(ctx, 980, 980, 0.8)
    items = [(220, "కొండలు"), (540, "అడవులు"), (860, "నది")]
    for k, (x, lab) in enumerate(items):
        a = back(prog(u, 0.15 * k, 0.15 * k + 0.4))
        if a <= 0:
            continue
        ctx.save()
        ctx.translate(x, 1100)
        ctx.scale(a, a)
        card(ctx, 0, 0, 260, 300)
        if k == 0:
            mountain(ctx, 0, -20, 1.4)
        elif k == 1:
            tree(ctx, 0, 60, 0.55)
        else:
            drop(ctx, 0, -10, 1.1)
        ctx.restore()
        if u > 0.5 + 0.25 * k:
            check(ctx, x + 105, 950, 34 * back(prog(u, 0.5 + 0.25 * k, 0.8 + 0.25 * k)))
        pop(ov, TX.plain(lab, 46), x, 1205, u, 0.3 + 0.15 * k)
    pop(ov, TX.box("కథకు పునాది", 60), 540, 760, u, 0.9)


def s2_height(ctx, u, lt, ov):
    sky_hills(ctx, lt, 1400, far=False)
    # tall hill with a pond on top
    ctx.move_to(-40, 1420)
    ctx.curve_to(80, 900, 220, 520, 380, 520)
    ctx.curve_to(520, 520, 600, 1000, 760, 1420)
    ctx.close_path()
    fs(ctx, HILL3, 5)
    ell(ctx, 380, 540, 120, 26)
    fs(ctx, WATER, 4)
    tree(ctx, 200, 900, 0.5)
    tree(ctx, 560, 980, 0.5)
    # falling drop along an arrow
    f = eio(prog(u, 0.6, 2.2))
    ctx.move_to(820, 560)
    ctx.line_to(820, 560 + 720 * f)
    src(ctx, ORANGE)
    ctx.set_line_width(14)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    if f > 0.05:
        poly(ctx, [(780, 560 + 720 * f - 40), (820, 560 + 720 * f + 20), (860, 560 + 720 * f - 40)])
        fs(ctx, ORANGE, 5)
    drop(ctx, 820, 500 + 700 * f, 0.7)
    engineer(ctx, 960, 1700, 1.15, "point_up", lt, flip=-1)
    pop(ov, TX.call("ఎత్తు = శక్తి", 96, (255, 196, 40), head=True), 560, 300, u, 1.0)


def s2_idea(ctx, u, lt, ov):
    ground(ctx, 0)
    fence(ctx, -20, 1100, 700, 1.0)
    tree(ctx, 120, 760, 0.9)
    tree(ctx, 960, 740, 0.8)
    engineer(ctx, 540, 1640, 2.0, "present", lt)
    idea_bulb(ctx, 540, 600, 1.4 * back(prog(u, 0.2, 0.6)), lt, prog(u, 0.2, 0.5))
    pop(ov, TX.box("హైడ్రోపవర్ ఐడియా!", 58), 540, 330, u, 0.7)


def s3_rain(ctx, u, lt, ov):
    sky_hills(ctx, lt, 900)
    rp = prog(lt, V(2.28), V(2.8))
    for (x, y, s) in ((240, 330, 1.0), (560, 280, 1.25), (870, 340, 0.95)):
        raincloud(ctx, x + 10 * math.sin(lt * 0.5 + x), y, s)
    if rp > 0:
        rain(ctx, 60, 1040, 400, 1600, lt, rp)
    for x, y, s in ((140, 1000, 0.7), (920, 990, 0.7)):
        tree(ctx, x, y, s)
    # streams down to a pool
    for pts in ([(80, 900), (220, 1040), (330, 1200), (470, 1360)], [(1000, 900), (860, 1060), (740, 1220), (620, 1360)]):
        ctx.save()
        smooth(ctx, pts)
        src(ctx, OUT, rp)
        ctx.set_line_width(26)
        ctx.stroke()
        smooth(ctx, pts)
        src(ctx, WATER, rp)
        ctx.set_line_width(18)
        ctx.stroke()
        smooth(ctx, pts)
        ctx.set_dash([18, 22], -lt * 120)
        src(ctx, WHITE, 0.8 * rp)
        ctx.set_line_width(5)
        ctx.stroke()
        ctx.restore()
    ell(ctx, 545, 1420, 230 * (0.6 + 0.4 * eio(prog(lt, V(3), V(5.2)))), 60)
    fs(ctx, WATER, 5)
    pop(ov, TX.box("దశ 1 : నీరు", 64), 540, 200, lt, V(0.24))
    pop(ov, TX.call("కొండవాగులు", 54, (255, 255, 255)), 300, 1200, lt, V(3.2))


def s3_reservoir(ctx, u, lt, ov):
    sky_hills(ctx, lt, 600, far=False)
    level = 980 - 220 * eio(prog(u, 0.0, 1.8))
    dam_section(ctx, level)
    pop(ov, TX.box("రిజర్వాయర్", 56), 300, level - 70, u, 0.3)
    pop(ov, TX.box("డ్యామ్", 50), 690, 600, u, 0.7)


def s3_height(ctx, u, lt, ov):
    sky_hills(ctx, lt, 600, far=False)
    dam_section(ctx, 760)
    f = eio(prog(u, 0.2, 1.2))
    x = 860
    y0, y1 = 760, 760 + (1290 - 760) * f
    ctx.save()
    ctx.set_dash([12, 10])
    ctx.move_to(612, 760)
    ctx.line_to(x + 40, 760)
    src(ctx, OUT)
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()
    limb(ctx, [(x, y0), (x, y1)], 12, ORANGE, ow=6)
    if f > 0.1:
        poly(ctx, [(x - 30, y1 - 36), (x, y1 + 14), (x + 30, y1 - 36)])
        fs(ctx, ORANGE, 4)
        poly(ctx, [(x - 30, y0 + 36), (x, y0 - 14), (x + 30, y0 + 36)])
        fs(ctx, ORANGE, 4)
    engineer(ctx, 300, 1700, 1.05, "point", lt)
    pop(ov, TX.call("ఎత్తు!", 110, (255, 196, 40), head=True), 900, 560, u, 0.5)


def s3_energy(ctx, u, lt, ov):
    sky_hills(ctx, lt, 600, far=False)
    dam_section(ctx, 760)
    f = eio(prog(u, 0.4, 2.8))
    ctx.save()
    ctx.translate(880, 900)
    sc = back(prog(u, 0.0, 0.4))
    ctx.scale(sc, sc)
    battery(ctx, 0, 0, 1.0, f, lt)
    ctx.restore()
    for k in range(4):
        if f > 0.3:
            sparkle(ctx, 880 + 120 * math.cos(k * 1.7 + u), 900 + 200 * math.sin(k * 2.3 + u), 18 + 6 * math.sin(u * 6 + k))
    pop(ov, TX.box("పొటెన్షియల్ ఎనర్జీ", 54), 540, 300, lt, V(13.4))


def s4_penstock(ctx, u, lt, ov):
    sky_hills(ctx, lt, 520, far=False)
    dam_section(ctx, 760)
    pp = prog(lt, V(2.0), V(2.5))
    pts = [(700, 1000), (780, 1100), (880, 1260), (980, 1380)]
    if pp > 0:
        speed = 1 + 2.5 * prog(lt, V(5.76), V(7.0))
        penstock(ctx, pts, prog(lt, V(2.4), V(3.0)), lt, speed)
    powerhouse(ctx, 940, 1500, 0.55, 0)
    if lt > V(5.76):
        for k in range(5):
            yy = 1060 + k * 60 + (lt * 300) % 60
            ctx.move_to(1000 - k * 10, yy)
            ctx.line_to(1060 - k * 10, yy - 20)
        src(ctx, OUT)
        ctx.set_line_width(4)
        ctx.stroke()
        pop(ov, TX.call("వేగంగా!", 72, (255, 196, 40), head=True), 760, 1600, lt, V(5.8))
    pop(ov, TX.box("దశ 2 : ప్రెషర్", 64), 540, 200, lt, V(0.16))
    pop(ov, TX.box("పెన్‌స్టాక్", 52), 700, 1180, lt, V(4.6))


def turbine_room(ctx, lt, spin_t0, zoom=1.0):
    ctx.rectangle(0, 0, W, H)
    src(ctx, c("EDE0C4"))
    ctx.fill()
    for k in range(6):
        ctx.rectangle(0, 120 + k * 110, W, 6)
    src(ctx, c("D9C9A6"))
    ctx.fill()
    ctx.rectangle(0, 1300, W, H - 1300)
    fs(ctx, c("9AA4A9"), 5)
    # spiral casing + runner
    cx, cy = 540, 960
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(zoom, zoom)
    ctx.translate(-cx, -cy)
    ctx.move_to(cx, cy - 400)
    for i in range(1, 90):
        a = -PI / 2 + i / 89 * 2 * PI * 0.95
        r = 400 - 110 * i / 89
        ctx.line_to(cx + r * math.cos(a), cy + r * math.sin(a))
    ctx.line_to(cx - 470, cy - 290)
    ctx.line_to(cx - 470, cy - 400)
    ctx.close_path()
    fs(ctx, WATER, 6)
    for k in range(3):
        ctx.save()
        ctx.new_path()
        for i in range(70):
            a = -PI / 2 + i / 69 * 2 * PI * 0.85
            r = 370 - 90 * i / 69 - k * 18
            (ctx.move_to if i == 0 else ctx.line_to)(cx + r * math.cos(a), cy + r * math.sin(a))
        ctx.set_dash([30, 34], -lt * 320)
        src(ctx, WHITE, 0.9)
        ctx.set_line_width(6)
        ctx.stroke()
        ctx.restore()
    tt = max(0.0, lt - spin_t0)
    ang = 1.5 * tt * tt if tt < 2 else 6 + 6 * (tt - 2)
    runner(ctx, cx, cy, 250, ang)
    spin = cl(tt / 2)
    for k in range(3):
        a0 = -lt * 5 * spin + k * 2.1
        ctx.arc(cx, cy, 290, a0, a0 + 0.8)
        src(ctx, ORANGE, spin)
        ctx.set_line_width(8)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    ctx.restore()


def s4_turbine(ctx, u, lt, ov):
    turbine_room(ctx, lt, V(9.2))
    engineer(ctx, 900, 1720, 1.0, "point", lt, flip=-1)
    pop(ov, TX.box("టర్బైన్", 64), 540, 250, u, 0.3)


def s4_magic(ctx, u, lt, ov):
    turbine_room(ctx, lt, V(9.2), 1.1)
    for k in range(6):
        sparkle(ctx, 540 + 330 * math.cos(k * 1.05 + u * 0.8), 960 + 330 * math.sin(k * 1.05 + u * 0.8), 22 + 8 * math.sin(u * 7 + k))
    engineer(ctx, 880, 1740, 1.05, "thumb", lt, flip=-1)
    pop(ov, TX.call("మెకానికల్ మ్యాజిక్!", 76, (255, 196, 40), head=True), 540, 260, u, 0.3)


def s4_formula(ctx, u, lt, ov):
    ground(ctx, 0)
    fence(ctx, -20, 1100, 800, 1.0)
    tree(ctx, 100, 860, 0.8)
    tree(ctx, 990, 850, 0.75)
    items = [(200, 0.0), (540, V(14.48) - V(13.52)), (880, V(15.48) - V(13.52))]
    for k, (x, t0) in enumerate(items):
        a = back(prog(u, t0, t0 + 0.4))
        if a <= 0:
            continue
        ctx.save()
        ctx.translate(x, 1130)
        ctx.scale(a, a)
        card(ctx, 0, 0, 250, 270)
        if k == 0:  # weight
            poly(ctx, [(-60, 70), (-40, -30), (40, -30), (60, 70)])
            fs(ctx, c("5D6B73"), 5)
            ctx.arc(0, -46, 22, PI, 2 * PI)
            src(ctx, OUT)
            ctx.set_line_width(9)
            ctx.stroke()
        elif k == 1:  # speed
            for j in range(3):
                limb(ctx, [(-80 + j * 10, -40 + j * 40), (20 + j * 10, -40 + j * 40)], 10, WATER, ow=5)
            poly(ctx, [(40, -70), (100, 0), (40, 70)])
            fs(ctx, WATER, 5)
        else:  # rotation
            ctx.save()
            ctx.rotate(u * 4)
            ctx.arc(0, 0, 70, 0.3, 2 * PI - 0.5)
            src(ctx, OUT)
            ctx.set_line_width(20)
            ctx.stroke()
            ctx.arc(0, 0, 70, 0.3, 2 * PI - 0.5)
            src(ctx, ORANGE)
            ctx.set_line_width(12)
            ctx.stroke()
            poly(ctx, [(70 * math.cos(-0.5) - 26, 70 * math.sin(-0.5) - 10), (70 * math.cos(-0.5) + 26, 70 * math.sin(-0.5) - 10), (70 * math.cos(-0.2), 70 * math.sin(-0.2) + 30)])
            fs(ctx, ORANGE, 4)
            ctx.restore()
        ctx.restore()
    for x, t0, sym in ((370, items[1][1], "+"), (710, items[2][1], "=")):
        pop(ov, TX.call(sym, 110, (255, 255, 255), head=True), x, 1130, u, t0)
    pop(ov, TX.plain("బరువు", 46), 200, 1320, u, 0.2)
    pop(ov, TX.plain("వేగం", 46), 540, 1320, u, items[1][1] + 0.1)
    pop(ov, TX.plain("రొటేషన్", 46), 880, 1320, u, items[2][1] + 0.1)


def generator_hall(ctx, lt, ov, u):
    ctx.rectangle(0, 0, W, H)
    src(ctx, c("EDE0C4"))
    ctx.fill()
    ctx.rectangle(0, 1180, W, H - 1180)
    fs(ctx, c("9AA4A9"), 5)
    # shaft into floor
    ctx.rectangle(515, 980, 50, 520)
    fs(ctx, c("C9D1D5"), 4)
    for k in range(6):
        yy = 1000 + (k * 90 + lt * 400) % 480
        ctx.rectangle(515, yy, 50, 10)
    src(ctx, c("8E9CA3"))
    ctx.fill()
    # generator body
    ctx.rectangle(240, 640, 600, 360)
    fs(ctx, c("D9534F"), 6)
    ell(ctx, 540, 1000, 300, 70)
    fs(ctx, c("B8423E"), 6)
    ell(ctx, 540, 640, 300, 70)
    fs(ctx, c("E8736E"), 6)
    ell(ctx, 540, 640, 120, 28)
    fs(ctx, c("9AA4A9"), 4)
    ctx.save()
    ctx.translate(540, 640)
    ctx.scale(1, 0.23)
    ctx.rotate(lt * 6)
    for i in range(6):
        ctx.rotate(PI / 3)
        ctx.move_to(0, 0)
        ctx.line_to(110, 0)
    src(ctx, OUT)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.restore()
    for k in range(5):
        ctx.rectangle(260 + k * 120, 700, 60, 240)
        src(ctx, c("C44844"))
        ctx.fill()
    rr(ctx, 440, 760, 200, 90, 12)
    fs(ctx, WHITE, 4)
    bolt(ctx, 540, 805, 0.55, YEL, True)


def s5_generator(ctx, u, lt, ov):
    generator_hall(ctx, lt, ov, u)
    engineer(ctx, 180, 1720, 1.05, "point", lt)
    pop(ov, TX.box("దశ 3 : ఉత్పత్తి", 64), 540, 200, lt, V(1.04))
    pop(ov, TX.box("జనరేటర్", 56), 540, 470, lt, V(5.68))
    pop(ov, TX.call("టర్బైన్ షాఫ్ట్", 48, (255, 255, 255)), 800, 1300, lt, V(4.0))


def s5_cutaway(ctx, u, lt, ov):
    ground(ctx, 0)
    cx, cy = 540, 980
    sc = back(prog(u, 0.0, 0.45))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(sc, sc)
    ctx.arc(0, 0, 380, 0, 2 * PI)
    fs(ctx, c("8E9CA3"), 7)
    glowon = prog(u, 0.6, 1.4)
    for i in range(24):
        a = i * 2 * PI / 24
        ctx.save()
        ctx.rotate(a)
        rr(ctx, 270, -20, 90, 40, 10)
        pulse = 0.5 + 0.5 * math.sin(lt * 12 - i * PI / 3)
        col = tuple(COPPER[j] * (1 - glowon * pulse) + YEL[j] * glowon * pulse for j in range(3))
        fs(ctx, col, 3.5)
        ctx.restore()
    ctx.arc(0, 0, 250, 0, 2 * PI)
    fs(ctx, c("3A474D"), 5)
    ang = lt * 3
    ctx.rotate(ang)
    for i in range(8):
        a0 = i * 2 * PI / 8
        ctx.move_to(0, 0)
        ctx.arc(0, 0, 236, a0 + 0.06, a0 + 2 * PI / 8 - 0.06)
        ctx.close_path()
        fs(ctx, MAG_R if i % 2 == 0 else MAG_B, 4)
    ctx.rotate(-ang)
    ctx.arc(0, 0, 70, 0, 2 * PI)
    fs(ctx, c("C9D1D5"), 5)
    if glowon > 0:
        for i in range(8):
            a0 = ang + i * PI / 4 + PI / 8
            ctx.arc(0, 0, 255, a0 - 0.3, a0 + 0.3)
            src(ctx, YEL, glowon)
            ctx.set_line_width(8)
            ctx.stroke()
    ctx.restore()
    for k in range(5):
        if glowon > 0.5:
            a = k * 1.3 + u * 2
            bolt(ctx, cx + 470 * math.cos(a), cy + 470 * math.sin(a), 0.5, YEL, True)
    pop(ov, TX.call("N", 80, (224, 75, 63), head=True), 150, 560, u, 0.4)
    pop(ov, TX.call("S", 80, (59, 121, 214), head=True), 930, 560, u, 0.4)
    pop(ov, TX.box("అయస్కాంతం + కాయిల్స్", 52), 540, 420, u, 0.5)


def s5_morph(ctx, u, lt, ov):
    sky_hills(ctx, lt, 900)
    tree(ctx, 100, 1100, 0.9)
    tree(ctx, 980, 1100, 0.9)
    a1 = back(prog(u, 0.0, 0.4))
    if a1 > 0:
        ctx.save()
        ctx.translate(260, 1080)
        ctx.scale(a1, a1)
        card(ctx, 0, 0, 280, 300)
        drop(ctx, 0, -10, 1.6)
        ctx.restore()
    f = eio(prog(u, 0.5, 1.3))
    if f > 0:
        limb(ctx, [(420, 1080), (420 + 230 * f, 1080)], 16, ORANGE, ow=6)
        if f > 0.9:
            poly(ctx, [(640, 1040), (690, 1080), (640, 1120)])
            fs(ctx, ORANGE, 5)
    a2 = back(prog(u, 1.2, 1.6))
    if a2 > 0:
        glow(ctx, 840, 1080, 260, BULB, 0.55 * a2)
        ctx.save()
        ctx.translate(840, 1080)
        ctx.scale(a2, a2)
        card(ctx, 0, 0, 280, 300)
        bolt(ctx, 0, 0, 1.9, YEL, True)
        ctx.restore()
    pop(ov, TX.call("నీరు  →  కరెంట్", 96, (255, 196, 40), head=True), 540, 760, u, 1.4)


def s6_transformer(ctx, u, lt, ov):
    ground(ctx, 0)
    fence(ctx, -20, 1100, 760, 1.0)
    tree(ctx, 990, 820, 0.8)
    powerhouse(ctx, 240, 1130, 0.8, 1)
    transformer(ctx, 700, 1300, 1.4)
    ctx.move_to(360, 990)
    ctx.curve_to(480, 1040, 560, 990, 640, 1020)
    src(ctx, OUT)
    ctx.set_line_width(6)
    ctx.stroke()
    vp = eio(prog(lt, V(5.44), V(6.6)))
    if lt > V(5.2):
        card(ctx, 540, 480, 820, 120)
        rr(ctx, 170, 460, 740 * vp, 40, 20)
        g = cairo.LinearGradient(170, 0, 910, 0)
        g.add_color_stop_rgb(0, *OKG)
        g.add_color_stop_rgb(1, *RED)
        ctx.set_source(g)
        ctx.fill()
        rr(ctx, 170, 460, 740, 40, 20)
        src(ctx, OUT)
        ctx.set_line_width(4)
        ctx.stroke()
    pop(ov, TX.box("దశ 4 : ప్రయాణం", 64), 540, 200, lt, V(0.16), V(5.2))
    pop(ov, TX.box("ట్రాన్స్‌ఫార్మర్", 52), 700, 900, lt, V(4.24))
    pop(ov, TX.call("హై వోల్టేజ్!", 66, (255, 196, 40), head=True), 540, 370, lt, V(5.5))


def s6_towers(ctx, u, lt, ov):
    sky_hills(ctx, lt, 900)
    towers = [(160, 1500, 640), (480, 1180, 400), (720, 1020, 270), (900, 940, 180)]
    arms = []
    for i, (x, y, h) in enumerate(towers):
        a = cl(prog(u, 0.1 * i, 0.1 * i + 0.3))
        if a > 0:
            arms.append(tower(ctx, x, y, h * back(a) if a < 1 else h))
    if len(arms) == 4:
        for k in (0, 1, 2, 3):
            for j in range(3):
                p0, p1 = arms[j][k], arms[j + 1][k]
                mx, my = (p0[0] + p1[0]) / 2, max(p0[1], p1[1]) + 30
                ctx.move_to(*p0)
                ctx.curve_to(mx, my, mx, my, *p1)
        src(ctx, OUT)
        ctx.set_line_width(3)
        ctx.stroke()
        for k in (1, 3):
            for j in range(3):
                p0, p1 = arms[j][k], arms[j + 1][k]
                mx, my = (p0[0] + p1[0]) / 2, max(p0[1], p1[1]) + 30
                for q in range(2):
                    s = (lt * 0.8 + q * 0.5 + j * 0.3) % 1.0
                    x = (1 - s) ** 3 * p0[0] + 3 * (1 - s) ** 2 * s * mx + 3 * (1 - s) * s * s * mx + s ** 3 * p1[0]
                    y = (1 - s) ** 3 * p0[1] + 3 * (1 - s) ** 2 * s * my + 3 * (1 - s) * s * s * my + s ** 3 * p1[1]
                    glow(ctx, x, y, 34, BULB, 0.9)
                    ctx.arc(x, y, 8, 0, 2 * PI)
                    fs(ctx, YEL, 2.5)
    # substation
    sa = back(prog(lt, V(8.96), V(9.4)))
    if sa > 0:
        ctx.save()
        ctx.translate(980, 960)
        ctx.scale(sa * 0.8, sa * 0.8)
        ctx.rectangle(-90, -80, 180, 80)
        fs(ctx, c("C9D1D5"), 4)
        for k in range(3):
            ctx.rectangle(-70 + k * 56, -130, 24, 50)
            fs(ctx, c("8E9CA3"), 3)
        ctx.restore()
        pop(ov, TX.box("సబ్‌స్టేషన్", 48), 900, 820, lt, V(9.0))
    pop(ov, TX.box("పవర్ గ్రిడ్", 60), 540, 250, u, 0.4)


def s6_village(ctx, u, lt, ov):
    # dusk sky
    g = cairo.LinearGradient(0, 0, 0, 820)
    g.add_color_stop_rgb(0, *c("6E7FC9"))
    g.add_color_stop_rgb(1, *c("F6B47A"))
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, 830)
    ctx.fill()
    smooth(ctx, [(-50, 720), (300, 600), (600, 690), (900, 600), (1130, 700)])
    ctx.line_to(1130, 900)
    ctx.line_to(-50, 900)
    ctx.close_path()
    src(ctx, c("5E9E48"))
    ctx.fill()
    ground(ctx, 820)
    ctx.rectangle(0, 820, W, 960)
    ctx.set_source_rgba(0.1, 0.1, 0.3, 0.15)
    ctx.fill()
    homes = [(130, 960, 0.9), (380, 930, 0.8), (640, 950, 0.9), (900, 930, 0.85), (250, 1140, 1.1), (820, 1150, 1.1)]
    for i, (x, y, s) in enumerate(homes):
        lit = cl((u - 0.25 * i) * 3)
        small_house(ctx, x, y, s, lit)
    woman(ctx, 540, 1600, 1.15, "happy", lt)
    if u > 1.8:
        check(ctx, 820, 1380, 50 * back(prog(u, 1.8, 2.2)))
    pop(ov, TX.box("మన ఊళ్లకు, ఇళ్లకు!", 60), 540, 240, u, 0.4)


def s7_icons(ctx, u, lt, ov):
    sky_hills(ctx, lt, 820)
    tree(ctx, 90, 1000, 0.8)
    tree(ctx, 990, 990, 0.8)
    items = [(200, V(0.15), "ఎత్తు"), (540, V(1.285), "నీరు"), (880, V(2.485), "ఇంజనీరింగ్")]
    for k, (x, t0, lab) in enumerate(items):
        a = back(prog(lt, t0, t0 + 0.4))
        if a <= 0:
            continue
        ctx.save()
        ctx.translate(x, 1120)
        ctx.scale(a, a)
        card(ctx, 0, 0, 260, 290)
        if k == 0:
            mountain(ctx, 0, -10, 1.5)
        elif k == 1:
            drop(ctx, 0, -10, 1.2)
        else:
            gear(ctx, 0, -10, 1.3, ORANGE, lt)
        ctx.restore()
        pop(ov, TX.plain(lab, 44), x, 1220, lt, t0 + 0.1)
    for x, t0 in ((370, V(1.2)), (710, V(2.4))):
        pop(ov, TX.call("+", 100, (255, 255, 255), head=True), x, 1120, lt, t0)


def s7_wide(ctx, u, lt, ov):
    sky_hills(ctx, lt, 900)
    poly(ctx, [(150, 1080), (150, 900), (195, 900), (280, 1080)])
    fs(ctx, CONC, 4)
    ell(ctx, 60, 920, 100, 24)
    fs(ctx, WATER, 4)
    penstock(ctx, [(250, 1000), (330, 1080), (400, 1140)], 1, lt)
    powerhouse(ctx, 470, 1200, 0.55, 1)
    for x, y, h in ((660, 1150, 260), (820, 1100, 200), (940, 1060, 150)):
        tower(ctx, x, y, h)
    for x, y, s in ((1010, 1070, 0.6), (900, 1200, 0.7)):
        small_house(ctx, x, y, s, 1)
    for i in range(5):
        tree(ctx, 80 + i * 240, 1340 + 30 * math.sin(i), 0.6)
    woman(ctx, 380, 1640, 1.0, "happy", lt)
    engineer(ctx, 700, 1640, 1.0, "thumb", lt, flip=-1)
    pop(ov, TX.call("మోతుగూడం పవర్ కథ", 104, (255, 196, 40), head=True), 540, 330, u, 0.2)
    pop(ov, TX.box("లోయర్ సీలేరు జల విద్యుత్ కేంద్రం", 42), 540, 470, u, 0.7)


def s7_follow(ctx, u, lt, ov):
    ground(ctx, 0)
    fence(ctx, -20, 1100, 640, 1.0)
    tree(ctx, 110, 700, 0.9)
    tree(ctx, 980, 690, 0.8)
    woman(ctx, 330, 1500, 1.4, "wave", lt)
    engineer(ctx, 760, 1500, 1.4, "wave", lt, flip=-1)
    a = back(prog(u, 0.2, 0.6))
    if a > 0:
        pulse = 1 + 0.05 * math.sin(lt * 6)
        ctx.save()
        ctx.translate(540, 400)
        ctx.scale(a * pulse, a * pulse)
        rr(ctx, -300, -80, 600, 160, 80)
        fs(ctx, ORANGE, 7)
        ctx.restore()
        ov.append((TX.call("ఫాలో అవ్వండి!", 80, (255, 255, 255), head=True), 540, 402, prog(u, 0.2, 0.3), a * pulse))


SHOTS_REL = {
    "S1": [(None, s1_switch), (2.96, s1_powerhouse), (6.56, s1_question), (10.24, s1_clock)],
    "S2": [(None, s2_hills), (3.88, s2_river), (6.32, s2_base), (8.1, s2_height), (12.0, s2_idea)],
    "S3": [(None, s3_rain), (5.24, s3_reservoir), (7.2, s3_height), (12.08, s3_energy)],
    "S4": [(None, s4_penstock), (7.44, s4_turbine), (11.28, s4_magic), (13.52, s4_formula)],
    "S5": [(None, s5_generator), (6.83, s5_cutaway), (11.09, s5_morph)],
    "S6": [(None, s6_transformer), (7.04, s6_towers), (10.56, s6_village)],
    "S7": [(None, s7_icons), (3.52, s7_wide), (6.8, s7_follow)],
}
SHOTS = []  # (abs_start, abs_end, scene_start, fn)
for n, st, en, v in SCENES:
    lst = SHOTS_REL[n]
    starts = [st if a is None else st + VO_DELAY + a for a, _ in lst]
    for k, (a, fn) in enumerate(lst):
        SHOTS.append((starts[k], starts[k + 1] if k + 1 < len(lst) else en, st, fn))
CUT = 0.18


class Renderer:
    def __init__(self):
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)

    def shot_layer(self, i, t):
        s0, s1, sst, fn = SHOTS[i]
        u = t - s0
        lt = t - sst + SHIFT
        ctx = cairo.Context(self.surf)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        z = 1.0 + 0.05 * eio(cl(u / max(0.5, s1 - s0)))
        ctx.translate(540, 900)
        ctx.scale(z, z)
        ctx.translate(-540, -900)
        ov = []
        fn(ctx, u, lt, ov)
        self.surf.flush()
        buf = np.ndarray((H, W, 4), np.uint8, self.surf.get_data())
        a = buf[..., [2, 1, 0]].astype(np.float32) / 255.0
        for sp, x, y, op, sc in ov:
            if op > 0.003:
                a = overlay(a, sp, x, y, op, sc)
        return a

    def frame(self, t):
        i = max(k for k, s in enumerate(SHOTS) if s[0] <= t) if t >= 0 else 0
        a = self.shot_layer(i, t)
        if i > 0 and t < SHOTS[i][0] + CUT:
            m = eio((t - SHOTS[i][0]) / CUT)
            b = self.shot_layer(i - 1, t)
            a = b * (1 - m) + a * m
        # captions
        for (t0, t1, txt) in CAPS:
            if t0 - 0.02 <= t < t1:
                sc = 0.86 + 0.14 * back(prog(t, t0 - 0.02, t0 + 0.16))
                a = overlay(a, TX.cap(txt), W / 2, 1530, 1.0, sc)
                break
        # thin progress bar
        bar = int(W * t / TOTAL)
        a[0:6, :] = a[0:6, :] * 0.7 + 0.3
        a[0:6, :bar] = np.array(ORANGE)
        a = a * prog(t, 0, 0.3) * (1 - prog(t, TOTAL - 0.4, TOTAL))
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
    rows = []
    for n, st, en, v in SCENES:
        L = SENT[v]
        for (a, txt), (b, _) in zip(L[:-1], L[1:]):
            rows.append((st + VO_DELAY + a, st + VO_DELAY + b - 0.04, txt))
    with open(path, "w") as fh:
        for i, (a, b, txt) in enumerate(rows, 1):
            fh.write(f"{i}\n{ts(a)} --> {ts(b)}\n{txt}\n\n")


if __name__ == "__main__":
    if sys.argv[1:2] == ["still"]:
        R = Renderer()
        for tt in sys.argv[2:]:
            Image.fromarray((R.frame(float(tt)) * 255).astype(np.uint8)).save(f"/tmp/claude-0/s/343804824573/scratchpad/c_{tt}.png")
        sys.exit()
    if sys.argv[1:2] == ["shots"]:
        print([round(s[0], 2) for s in SHOTS])
        sys.exit()
    nw = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    NCH = 20
    outdir = f"{ROOT}/build/chunks_c"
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
                    f"{ROOT}/build/video_cartoon_noaudio.mp4"], check=True)
    write_srt(f"{ROOT}/Mothugudem_Power_Explainer_Telugu.srt")
    print("done")
