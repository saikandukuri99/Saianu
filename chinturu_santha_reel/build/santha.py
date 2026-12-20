"""Chinturu Santha (weekly market on the Sabari riverbank) - documentary reel, 9:16.
Same semi-realistic editorial painting language as the Godavari reel: one continuous camera move per scene,
wide -> mid -> close-up order, consistent daylight (golden hour only for the closing), place names as editor labels."""
import math
import os
import subprocess
import sys
from multiprocessing import Process

import cairo
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, "/home/user/Saianu/godavari_reel/build")
from doc import (W, H, FPS, PI, c, mix, cl, prog, eio, qto, src, ell, rr, poly, vgrad, glow, Path, dabs, hill, sky,  # noqa: E402
                 clouds, birds, country_boat, limb, saree_body, bent_woman, TX, label, cached, paint, cam, overlay,
                 pin, vehicle_top, VCOLS,
                 SKIN, SKIN_D, HAIR, WHITE, CANOPY, MID, _grade_maps)

ROOT = "/home/user/Saianu/chinturu_santha_reel"

# ------------------------------------------------------------------ timeline (VO lengths of s1..s6)
VO_FILES = ["s1", "s_region", "s2", "s3", "s4", "s5", "s6"]
VO_LEN = [14.60, 10.84, 10.92, 10.37, 12.20, 9.09, 8.99]
LEAD, TAIL = 0.25, 0.35
END_HOLD = 1.6  # closing title breathes after the last line
SCENES = []
_t = 0.0
for _k, _d in enumerate(VO_LEN):
    _e = _t + _d + LEAD + TAIL + (END_HOLD if _k == len(VO_LEN) - 1 else 0)
    SCENES.append((_k, _t, _e))
    _t = _e
TOTAL = _t

SENT = [
    [(0.30, "శబరి నది ఒడ్డున... పచ్చని ప్రాంగణంలో"), (3.2, "చింతూరు సంత మొదలవుతుంది."), (5.2, "ఈ ప్రాంతంలోనే ఇది ఒక పెద్ద వారపు సంత."),
     (8.56, "నీరు, చెట్లు, వరుసగా పేర్చిన దుకాణాల మధ్య..."), (12.24, "ఈ జాగా ఒక ఊరిలా కనిపిస్తుంది."), (14.6, None)],
    [(0.14, "చింతూరు మండలం ఊళ్ల నుంచే కాదు..."), (2.32, "కూనవరం, వి.ఆర్.పురం, ఎటపాక వైపు నుంచీ..."), (5.52, "చాలా మంది ఈ సంతకు వస్తారు."),
     (7.52, "వారానికి సరిపడా సరుకులు... ఇక్కడే కొనుక్కుని వెళ్తారు."), (10.84, None)],
    [(0.15, "ఉదయం నుంచే చుట్టుపక్కల ఊళ్ల జనం..."), (2.64, "నడకదారుల మీదుగా, ఒడ్డు దిగుతూ సంతలోకి వస్తారు."), (6.16, "చేతుల్లో సంచులు, తలపై బుట్టలు..."),
     (8.76, "ప్రతి ముఖంలో ఒక ప్రయాణం."), (10.92, None)],
    [(0.22, "సంత ప్రాంగణం మధ్యలో ఇరుకైన దారులు,"), (2.96, "ఇరువైపులా సరుకుల కుప్పలు."), (4.84, "నడిచేవాళ్లు, ఆగి చూసేవాళ్లు, బేరం ఆడేవాళ్లతో..."),
     (8.6, "ఆ ప్రదేశం నిండుతుంది."), (10.37, None)],
    [(0.24, "నేలమీద పర్చిన పచ్చి కూరగాయలు, వెదురు బుట్టలు,"), (3.72, "తేనె, ఎండుచేపలు..."), (5.8, "వీటి వెనుక కూర్చున్న రైతులు, మహిళల కళ్లలో..."),
     (9.04, "కష్టం, నమ్మకం స్పష్టంగా కనిపిస్తాయి."), (12.2, None)],
    [(0.16, "సంత సందడి మధ్యలోనే కొందరు నది ఒడ్డుకు వచ్చి..."), (3.52, "చేతులు కడుక్కోవడం, బుట్టలు చక్కదిద్దుకోవడం,"),
     (6.59, "చెట్ల నీడలో సేద తీరడం కనిపిస్తుంది."), (9.09, None)],
    [(0.15, "సాయంత్రం అయ్యేసరికి సరుకులు సర్దుకుని..."), (2.88, "మళ్లీ తమ దారుల్లోకి వెళ్తారు."), (4.96, "నది ఒడ్డున ఈ సంత..."),
     (6.56, "ఒక వారం జ్ఞాపకంగా మిగులుతుంది."), (8.99, None)],
]
SUBS = []
for _k, _st, _en in SCENES:
    L = SENT[_k]
    for (a, txt), (b, _) in zip(L[:-1], L[1:]):
        SUBS.append((_st + LEAD + a, _st + LEAD + b - 0.05, txt))


def V(x):
    return LEAD + x


# ------------------------------------------------------------------ palette
GRASS, GRASS_D, GRASS_L = c("7FAF56"), c("5A8A3C"), c("A6C870")
EARTH, EARTH_D, EARTH_L = c("B8916A"), c("8E6A47"), c("D2B48C")
SANDC = c("D9C7A0")
BAMBOO, BAMBOO_D, BAMBOO_L = c("C79A55"), c("8A6430"), c("E6C27E")
TARPS = [c("2F6FB5"), c("E0742C"), c("ECEAE0"), c("3A8E5C"), c("C9443A"), c("F0B93A"), c("4F86C6"), c("2F6FB5"), c("E0742C")]
SAREES = [c("C2503A"), c("2F7FA0"), c("3F8F5A"), c("8E3E8E"), c("E0A030"), c("D45F7A"), c("2E5E8A"), c("B83A3A"), c("6A8E3A")]
BLOUSES = [c("2E5E8A"), c("E8B23A"), c("C2503A"), c("3F8F5A"), c("8E3E8E"), c("F2F2EE"), c("D45F7A")]
SHIRTS = [c("F2F2EE"), c("3C6FB4"), c("D9D2B8"), c("8AA0B4"), c("C9443A"), c("4C7A44"), c("E8B23A"), c("6A5A8A")]
LUNGIS = [c("2E4E8A"), c("EDEBE2"), c("6A5A8A"), c("3A6A5A"), c("8A3A3A"), c("D9D2B8")]
PRODUCE = {"tomato": c("D8322A"), "onion": c("B5527A"), "potato": c("B08A5A"), "brinjal": c("5B2C6F"), "lemon": c("E8D640"),
           "greens": c("3E8A34"), "chili": c("2F8A2A"), "redchili": c("C42A1E"), "banana": c("E8C83A"), "gourd": c("7BB04A")}
KINDS = list(PRODUCE)
RNG = np.random.default_rng


# ================================================================== people
def face_front(ctx, x, y, s, fem=True, back=False, detail=True):
    if back:
        ell(ctx, x, y - 1 * s, 14 * s, 17 * s)
        src(ctx, HAIR)
        ctx.fill()
        if fem:
            ctx.arc(x, y + 9 * s, 7.5 * s, 0, 2 * PI)
            src(ctx, c("241A15"))
            ctx.fill()
            ctx.arc(x + 5 * s, y + 6 * s, 2.6 * s, 0, 2 * PI)
            src(ctx, c("F5F0E0"))
            ctx.fill()
        return
    if fem:
        ell(ctx, x, y + 2 * s, 15 * s, 17 * s)
        src(ctx, HAIR)
        ctx.fill()
    ell(ctx, x, y, 13 * s, 16 * s)
    g = cairo.RadialGradient(x - 4 * s, y - 5 * s, 2, x, y, 18 * s)
    g.add_color_stop_rgb(0, *mix(SKIN, WHITE, 0.16))
    g.add_color_stop_rgb(1, *SKIN_D)
    ctx.set_source(g)
    ctx.fill()
    # hair cap
    ctx.move_to(x - 13.5 * s, y + 1 * s)
    ctx.curve_to(x - 15 * s, y - 22 * s, x + 15 * s, y - 22 * s, x + 13.5 * s, y + 1 * s)
    ctx.curve_to(x + 11 * s, y - 8 * s, x + 4 * s, y - 12 * s, x, y - 11 * s)
    ctx.curve_to(x - 4 * s, y - 12 * s, x - 11 * s, y - 8 * s, x - 13.5 * s, y + 1 * s)
    src(ctx, HAIR)
    ctx.fill()
    if detail and s > 0.55:
        for sx in (-1, 1):
            ell(ctx, x + sx * 4.8 * s, y + 0.5 * s, 1.6 * s, 1.1 * s)
            src(ctx, c("1A1210"))
            ctx.fill()
        ctx.move_to(x - 3 * s, y + 8 * s)
        qto(ctx, x, y + 9.6 * s, x + 3 * s, y + 8 * s)
        src(ctx, c("5A2A22"), 0.8)
        ctx.set_line_width(1.1 * s)
        ctx.stroke()
        if fem:
            ctx.arc(x, y - 5.5 * s, 1.1 * s, 0, 2 * PI)
            src(ctx, c("C21E2A"))
            ctx.fill()


def head_side(ctx, x, y, s, d=1, fem=True):
    if fem:
        ctx.arc(x - 11 * s * d, y - 1 * s, 7.5 * s, 0, 2 * PI)
        src(ctx, HAIR)
        ctx.fill()
        ctx.arc(x - 15 * s * d, y - 4 * s, 2.6 * s, 0, 2 * PI)
        src(ctx, c("F5F0E0"))
        ctx.fill()
    ell(ctx, x, y, 12.5 * s, 15.5 * s)
    g = cairo.RadialGradient(x + 4 * s * d, y - 4 * s, 2, x, y, 17 * s)
    g.add_color_stop_rgb(0, *mix(SKIN, WHITE, 0.15))
    g.add_color_stop_rgb(1, *SKIN_D)
    ctx.set_source(g)
    ctx.fill()
    poly(ctx, [(x + 11 * s * d, y - 3 * s), (x + 15.5 * s * d, y + 3 * s), (x + 11 * s * d, y + 4.5 * s)])
    src(ctx, SKIN)
    ctx.fill()
    # hair cap toward the back
    ctx.move_to(x + 9 * s * d, y - 11 * s)
    ctx.curve_to(x + 2 * s * d, y - 20 * s, x - 14 * s * d, y - 17 * s, x - 13 * s * d, y + (4 if fem else -1) * s)
    ctx.line_to(x - 4 * s * d, y + 1 * s)
    ctx.curve_to(x - 2 * s * d, y - 8 * s, x + 4 * s * d, y - 9 * s, x + 9 * s * d, y - 11 * s)
    src(ctx, HAIR)
    ctx.fill()
    if s > 0.6:
        ctx.arc(x + 6 * s * d, y - 2 * s, 1.2 * s, 0, 2 * PI)
        src(ctx, c("1A1210"))
        ctx.fill()


def basket_front(ctx, x, y, w, h, col=BAMBOO, rim=True):
    """woven bamboo basket standing on y (front view); returns rim y"""
    poly(ctx, [(x - w * 0.5, y - h), (x + w * 0.5, y - h), (x + w * 0.38, y), (x - w * 0.38, y)])
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0)
    g.add_color_stop_rgb(0, *mix(col, (0, 0, 0), 0.3))
    g.add_color_stop_rgb(0.4, *mix(col, WHITE, 0.12))
    g.add_color_stop_rgb(1, *mix(col, (0, 0, 0), 0.4))
    ctx.set_source(g)
    ctx.fill()
    n = max(3, int(h / max(3, w * 0.07)))
    for i in range(1, n):
        yy = y - h * i / n
        hw = w * (0.38 + 0.12 * i / n)
        ctx.move_to(x - hw, yy)
        qto(ctx, x, yy + w * 0.04, x + hw, yy)
    for i in range(-4, 5):
        ctx.move_to(x + i * w * 0.1, y - h)
        ctx.line_to(x + i * w * 0.077, y)
    src(ctx, BAMBOO_D, 0.45)
    ctx.set_line_width(max(0.6, w * 0.012))
    ctx.stroke()
    if rim:
        ell(ctx, x, y - h, w * 0.52, w * 0.09)
        src(ctx, BAMBOO_L)
        ctx.set_line_width(max(1.0, w * 0.035))
        ctx.stroke()
    return y - h


def produce_items(ctx, rng, x, y, w, hgt, kind, n=None, r=None):
    """mound of produce sitting on (x,y), width w, height hgt"""
    col = PRODUCE[kind]
    r = r or w * 0.085
    n = n or int(16 + (w / max(r, 1)) ** 1.6 * 0.9)
    pts = []
    for _ in range(n):
        dx = rng.uniform(-0.5, 0.5)
        top = hgt * (1 - (2 * dx) ** 2)
        pts.append((x + dx * w, y - rng.uniform(0, 1) ** 0.7 * top))
    pts.sort(key=lambda p: -abs(p[0] - x) * 0.2 - p[1] * 0)  # outer first
    pts.sort(key=lambda p: p[1], reverse=False)
    pts = pts[::-1]
    for px, py in pts:
        jit = rng.uniform(-0.06, 0.06)
        cc = tuple(cl(v + jit) for v in col)
        if kind == "greens":
            for k in range(3):
                a = rng.uniform(-2.4, -0.7)
                ctx.save()
                ctx.translate(px, py)
                ctx.rotate(a + PI / 2)
                ell(ctx, 0, -r * 0.9, r * 0.45, r * 1.1)
                src(ctx, mix(cc, c("1F5A22"), rng.uniform(0, 0.5)))
                ctx.fill()
                ctx.restore()
        elif kind in ("chili", "redchili"):
            a = rng.uniform(0, PI)
            cc2 = cc if kind == "redchili" or rng.uniform() > 0.15 else PRODUCE["redchili"]
            ctx.move_to(px - math.cos(a) * r, py - math.sin(a) * r * 0.5)
            qto(ctx, px, py + r * 0.4, px + math.cos(a) * r, py + math.sin(a) * r * 0.5)
            src(ctx, cc2)
            ctx.set_line_width(r * 0.32)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()
        elif kind == "brinjal":
            ctx.save()
            ctx.translate(px, py)
            ctx.rotate(rng.uniform(-0.8, 0.8))
            ell(ctx, 0, 0, r * 1.25, r * 0.7)
            src(ctx, cc)
            ctx.fill()
            ell(ctx, -r * 0.3, -r * 0.25, r * 0.5, r * 0.18)
            src(ctx, WHITE, 0.25)
            ctx.fill()
            ell(ctx, -r * 1.2, 0, r * 0.3, r * 0.35)
            src(ctx, c("4E7A34"))
            ctx.fill()
            ctx.restore()
        elif kind == "banana":
            ctx.arc(px, py - r, r * 1.3, 0.3, PI - 0.3)
            src(ctx, cc)
            ctx.set_line_width(r * 0.55)
            ctx.stroke()
        elif kind == "gourd":
            ctx.save()
            ctx.translate(px, py)
            ctx.rotate(rng.uniform(-0.4, 0.4))
            ell(ctx, 0, 0, r * 2.0, r * 0.55)
            src(ctx, cc)
            ctx.fill()
            ctx.restore()
        else:
            rr_ = r * rng.uniform(0.85, 1.15)
            ctx.arc(px, py, rr_, 0, 2 * PI)
            src(ctx, mix(cc, (0, 0, 0), 0.25))
            ctx.fill()
            ctx.arc(px - rr_ * 0.12, py - rr_ * 0.12, rr_ * 0.85, 0, 2 * PI)
            src(ctx, cc)
            ctx.fill()
            ctx.arc(px - rr_ * 0.35, py - rr_ * 0.35, rr_ * 0.28, 0, 2 * PI)
            src(ctx, WHITE, 0.45)
            ctx.fill()


def person_fb(ctx, x, y, s, u, fem, c1, c2, back=False, carry=None, ph0=0.0, walk=True, gesture=0.0, c3=None, kid=False):
    """standing / walking person, front or back view, feet at (x,y). Woman ~280*s tall, man ~270*s."""
    if kid:
        s *= 0.62
    ph = u * 5.4 + ph0 if walk else 0.0
    bob = abs(math.sin(ph)) * 3 * s if walk else 0.0
    sw = math.sin(ph) if walk else 0.0
    ell(ctx, x + 6 * s, y, 34 * s, 7 * s)
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()
    c3 = c3 or c("D9CDB0")
    if fem:
        for k, fx in enumerate((-9, 9)):
            lift = max(0.0, math.sin(ph + k * PI)) * 5 * s if walk else 0
            ell(ctx, x + fx * s, y - 3 * s - lift, 9 * s, 4.5 * s)
            src(ctx, SKIN_D)
            ctx.fill()
        top = saree_body(ctx, x, y - bob, s, c1, sw * 3 * s)
        rr(ctx, x - 21 * s, top - 64 * s, 42 * s, 60 * s, 13 * s)
        src(ctx, c2)
        ctx.fill()
        if not back:
            rr(ctx, x - 19 * s, top - 12 * s, 38 * s, 13 * s, 4 * s)
            src(ctx, SKIN)
            ctx.fill()
            poly(ctx, [(x - 21 * s, top - 60 * s), (x - 6 * s, top - 64 * s), (x + 22 * s, top + 4 * s), (x + 6 * s, top + 8 * s)])
            src(ctx, mix(c1, (0, 0, 0), 0.08))
            ctx.fill()
        else:
            rr(ctx, x - 18 * s, top - 62 * s, 22 * s, 100 * s, 6 * s)
            src(ctx, mix(c1, (0, 0, 0), 0.1))
            ctx.fill()
        shy = top - 58 * s
        hx, hy = x, top - 90 * s
    else:
        hipy = y - 150 * s - bob
        for k, fx in enumerate((-9, 9)):
            lift = max(0.0, math.sin(ph + k * PI)) * 5 * s if walk else 0
            limb(ctx, [(x + fx * s, y - 50 * s - bob), (x + fx * s, y - 6 * s - lift)], 9 * s, SKIN_D)
            ell(ctx, x + fx * s, y - 3 * s - lift, 8 * s, 4 * s)
            src(ctx, c("4A3426"))
            ctx.fill()
        poly(ctx, [(x - 19 * s, hipy), (x + 19 * s, hipy), (x + 22 * s + sw * 2 * s, y - 42 * s - bob), (x - 22 * s + sw * 2 * s, y - 42 * s - bob)])
        g = cairo.LinearGradient(x - 22 * s, 0, x + 22 * s, 0)
        g.add_color_stop_rgb(0, *mix(c2, (0, 0, 0), 0.25))
        g.add_color_stop_rgb(0.5, *c2)
        g.add_color_stop_rgb(1, *mix(c2, (0, 0, 0), 0.3))
        ctx.set_source(g)
        ctx.fill()
        rr(ctx, x - 24 * s, y - 228 * s - bob, 48 * s, 84 * s, 12 * s)
        g = cairo.LinearGradient(x - 24 * s, 0, x + 24 * s, 0)
        g.add_color_stop_rgb(0, *mix(c1, (0, 0, 0), 0.22))
        g.add_color_stop_rgb(0.45, *c1)
        g.add_color_stop_rgb(1, *mix(c1, (0, 0, 0), 0.3))
        ctx.set_source(g)
        ctx.fill()
        if not back:
            poly(ctx, [(x - 7 * s, y - 228 * s - bob), (x + 7 * s, y - 228 * s - bob), (x, y - 214 * s - bob)])
            src(ctx, SKIN_D)
            ctx.fill()
        shy = y - 220 * s - bob
        hx, hy = x, y - 252 * s - bob
        top = hipy
    # arms
    for side in (-1, 1):
        sx = x + side * (20 if fem else 23) * s
        if carry == "basket" and side == 1:
            limb(ctx, [(sx, shy), (sx + 10 * s, shy - 34 * s), (x + 12 * s, hy - 30 * s)], 9.5 * s, SKIN)
            continue
        if carry == "sack" and side == 1:
            limb(ctx, [(sx, shy), (sx + 8 * s, shy - 28 * s), (x + 16 * s, shy - 46 * s)], 10 * s, SKIN)
            continue
        if gesture and side == 1:
            gy = math.sin(u * 2.2 + ph0) * 0.5 + 0.5
            hand = (sx + 26 * s, shy + (30 - 30 * gy * gesture) * s)
            limb(ctx, [(sx, shy), (sx + 10 * s, shy + 34 * s), hand], 9.5 * s, SKIN)
            continue
        hand = (sx + side * 5 * s, shy + 60 * s + side * sw * 4 * s)
        if not fem:
            limb(ctx, [(sx, shy), (sx + side * 3 * s, shy + 30 * s)], 13 * s, c1)
        limb(ctx, [(sx, shy), (sx + side * 3 * s, shy + 32 * s), hand], 9.5 * s, SKIN)
        if carry == "bag" and side == -1:
            rr(ctx, hand[0] - 14 * s, hand[1], 28 * s, 38 * s, 5 * s)
            src(ctx, c3)
            ctx.fill()
            ctx.move_to(hand[0] - 8 * s, hand[1] + 2 * s)
            ctx.line_to(hand[0] - 4 * s, hand[1] - 6 * s)
            src(ctx, mix(c3, (0, 0, 0), 0.4))
            ctx.set_line_width(2 * s)
            ctx.stroke()
    ctx.rectangle(hx - 5 * s, hy + 10 * s, 10 * s, 14 * s)
    src(ctx, SKIN_D)
    ctx.fill()
    face_front(ctx, hx, hy, s, fem, back)
    if carry == "basket":
        ell(ctx, hx, hy - 16 * s, 14 * s, 4 * s)
        src(ctx, c("D8CDB4"))
        ctx.fill()
        rim = basket_front(ctx, hx, hy - 17 * s, 62 * s, 20 * s)
        rng = RNG(int(ph0 * 1000) % 9973)
        produce_items(ctx, rng, hx, rim + 2 * s, 56 * s, 18 * s, KINDS[int(ph0 * 7) % len(KINDS)], n=18, r=6 * s)
    elif carry == "bundle":
        ell(ctx, hx, hy - 30 * s, 34 * s, 16 * s)
        src(ctx, c3)
        ctx.fill()
        ctx.move_to(hx - 30 * s, hy - 30 * s)
        ctx.line_to(hx + 30 * s, hy - 30 * s)
        src(ctx, mix(c3, (0, 0, 0), 0.3))
        ctx.set_line_width(2 * s)
        ctx.stroke()
    elif carry == "sack":
        ell(ctx, x + 22 * s, shy - 22 * s, 30 * s, 22 * s)
        src(ctx, c("D9CDB0"))
        ctx.fill()
        ell(ctx, x + 14 * s, shy - 28 * s, 14 * s, 8 * s)
        src(ctx, WHITE, 0.25)
        ctx.fill()


def walker_side(ctx, x, y, s, u, fem, c1, c2, d=1, carry=None, ph0=0.0, c3=None, kid=False, stick=False):
    """side-view walker facing d (+1 right / -1 left), feet at (x,y)."""
    if kid:
        s *= 0.62
    ph = u * 5.2 + ph0
    bob = abs(math.sin(ph)) * 3 * s
    ell(ctx, x, y, 36 * s, 7 * s)
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()
    c3 = c3 or c("D9CDB0")
    sw = math.sin(ph)
    if fem:
        for k in (0, 1):
            fsw = math.sin(ph + k * PI)
            lift = max(0.0, math.cos(ph + k * PI)) * 5 * s
            ell(ctx, x + d * (fsw * 20 + 6) * s, y - 3 * s - lift, 10 * s, 4.5 * s)
            src(ctx, SKIN_D if k else SKIN)
            ctx.fill()
        yy = y - bob
        top = yy - 172 * s
        hem = sw * 10 * s
        ctx.move_to(x - 14 * s, top)
        ctx.curve_to(x - 18 * s, yy - 90 * s, x - 26 * s - d * hem, yy - 30 * s, x - 24 * s - d * hem, yy - 5 * s)
        ctx.line_to(x + 26 * s + d * hem, yy - 5 * s)
        ctx.curve_to(x + 28 * s + d * hem, yy - 30 * s, x + 18 * s, yy - 90 * s, x + 14 * s, top)
        ctx.close_path()
        g = cairo.LinearGradient(x - 30 * s, 0, x + 30 * s, 0)
        g.add_color_stop_rgb(0, *mix(c1, (0, 0, 0), 0.35 if d > 0 else 0.1))
        g.add_color_stop_rgb(1, *mix(c1, (0, 0, 0), 0.1 if d > 0 else 0.35))
        ctx.set_source(g)
        ctx.fill()
        ctx.rectangle(x - 26 * s - d * hem, yy - 15 * s, 52 * s + 2 * d * hem * 0, 9 * s)
        src(ctx, mix(c1, c("E8B83A"), 0.6))
        ctx.fill()
        rr(ctx, x - 15 * s, top - 64 * s, 30 * s, 62 * s, 12 * s)
        src(ctx, c2)
        ctx.fill()
        poly(ctx, [(x - d * 2 * s, top - 64 * s), (x + d * 10 * s, top - 60 * s), (x - d * 10 * s, top + 40 * s), (x - d * 20 * s, top + 30 * s)])
        src(ctx, mix(c1, (0, 0, 0), 0.12))
        ctx.fill()
        shx, shy = x, top - 56 * s
        hx, hy = x + d * 3 * s, top - 90 * s
    else:
        hipy = y - 150 * s - bob
        for k in (1, 0):
            fsw = math.sin(ph + k * PI)
            lift = max(0.0, math.cos(ph + k * PI)) * 6 * s
            kx, ky = x + d * fsw * 12 * s, y - 50 * s - bob
            fx_, fy_ = x + d * fsw * 26 * s, y - 6 * s - lift
            limb(ctx, [(kx, ky), (fx_, fy_)], 9 * s, SKIN_D if k else SKIN)
            ell(ctx, fx_ + d * 5 * s, fy_ + 3 * s, 10 * s, 4 * s)
            src(ctx, c("4A3426"))
            ctx.fill()
        poly(ctx, [(x - 15 * s, hipy), (x + 15 * s, hipy), (x + 18 * s + d * sw * 6 * s, y - 44 * s - bob), (x - 18 * s + d * sw * 3 * s, y - 44 * s - bob)])
        src(ctx, c2)
        ctx.fill()
        rr(ctx, x - 17 * s, y - 228 * s - bob, 34 * s, 84 * s, 12 * s)
        g = cairo.LinearGradient(x - 17 * s, 0, x + 17 * s, 0)
        g.add_color_stop_rgb(0, *mix(c1, (0, 0, 0), 0.3 if d > 0 else 0.05))
        g.add_color_stop_rgb(1, *mix(c1, (0, 0, 0), 0.05 if d > 0 else 0.3))
        ctx.set_source(g)
        ctx.fill()
        shx, shy = x, y - 218 * s - bob
        hx, hy = x + d * 3 * s, y - 252 * s - bob
    # arm
    if carry == "basket":
        limb(ctx, [(shx + d * 3 * s, shy), (shx + d * 14 * s, shy - 34 * s), (hx + d * 6 * s, hy - 30 * s)], 9.5 * s, SKIN)
    elif carry == "sack":
        limb(ctx, [(shx, shy), (shx + d * 14 * s, shy - 20 * s), (shx + d * 4 * s, shy - 38 * s)], 10 * s, SKIN)
    elif stick:
        hand = (x + d * 30 * s, shy + 62 * s)
        limb(ctx, [(shx, shy), (shx + d * 16 * s, shy + 36 * s), hand], 9.5 * s, SKIN)
        ctx.move_to(hand[0], hand[1] - 8 * s)
        ctx.line_to(hand[0] + d * 10 * s, y)
        src(ctx, c("6E4B2C"))
        ctx.set_line_width(4 * s)
        ctx.stroke()
    else:
        a = sw * 0.45
        hand = (shx + d * math.sin(a) * 58 * s, shy + math.cos(a) * 58 * s)
        if not fem:
            limb(ctx, [(shx, shy), (shx + d * math.sin(a) * 28 * s, shy + math.cos(a) * 28 * s)], 13 * s, c1)
        limb(ctx, [(shx, shy), (shx + d * math.sin(a) * 30 * s, shy + math.cos(a) * 30 * s), hand], 9.5 * s, SKIN)
        if carry == "bag":
            rr(ctx, hand[0] - 13 * s, hand[1], 26 * s, 36 * s, 5 * s)
            src(ctx, c3)
            ctx.fill()
    ctx.rectangle(hx - d * 6 * s - 5 * s, hy + 9 * s, 10 * s, 14 * s)
    src(ctx, SKIN_D)
    ctx.fill()
    head_side(ctx, hx, hy, s, d, fem)
    if carry == "basket":
        ell(ctx, hx, hy - 16 * s, 13 * s, 4 * s)
        src(ctx, c("D8CDB4"))
        ctx.fill()
        rim = basket_front(ctx, hx, hy - 17 * s, 60 * s, 20 * s)
        produce_items(ctx, RNG(int(ph0 * 1000) % 9973), hx, rim + 2 * s, 54 * s, 18 * s, KINDS[int(ph0 * 7) % len(KINDS)], n=18, r=6 * s)
    elif carry == "bundle":
        ell(ctx, hx - d * 2 * s, hy - 28 * s, 38 * s, 14 * s)
        src(ctx, c3)
        ctx.fill()
        for k in range(5):
            ctx.move_to(hx - 36 * s, hy - 34 * s + k * 3 * s)
            ctx.line_to(hx + 36 * s, hy - 32 * s + k * 3 * s)
        src(ctx, mix(c3, (0, 0, 0), 0.35), 0.6)
        ctx.set_line_width(1.5 * s)
        ctx.stroke()
    elif carry == "sack":
        ell(ctx, shx - d * 2 * s, shy - 22 * s, 34 * s, 22 * s)
        src(ctx, c("D9CDB0"))
        ctx.fill()
        ell(ctx, shx - d * 8 * s, shy - 30 * s, 14 * s, 7 * s)
        src(ctx, WHITE, 0.25)
        ctx.fill()


def seated(ctx, x, y, s, u, fem, c1, c2, gest=0.0, ph0=0.0, both=False):
    """front-facing person seated cross-legged on the ground at (x,y)"""
    ell(ctx, x, y + 2 * s, 74 * s, 12 * s)
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()
    lap = c1 if fem else c2
    ell(ctx, x, y - 16 * s, 62 * s, 20 * s)
    g = cairo.LinearGradient(x - 62 * s, 0, x + 62 * s, 0)
    g.add_color_stop_rgb(0, *mix(lap, (0, 0, 0), 0.3))
    g.add_color_stop_rgb(0.5, *lap)
    g.add_color_stop_rgb(1, *mix(lap, (0, 0, 0), 0.35))
    ctx.set_source(g)
    ctx.fill()
    if fem:
        ctx.save()
        ell(ctx, x, y - 16 * s, 62 * s, 20 * s)
        ctx.clip()
        ctx.rectangle(x - 70 * s, y - 8 * s, 140 * s, 8 * s)
        src(ctx, mix(c1, c("E8B83A"), 0.6))
        ctx.fill()
        ctx.restore()
    body = c2 if fem else c1
    rr(ctx, x - 22 * s, y - 96 * s, 44 * s, 70 * s, 14 * s)
    ctx.set_source(vgrad(ctx, y - 96 * s, y - 26 * s, [(0, mix(body, WHITE, 0.05)), (1, mix(body, (0, 0, 0), 0.2))]))
    ctx.fill()
    if fem:
        rr(ctx, x - 20 * s, y - 44 * s, 40 * s, 14 * s, 4 * s)
        src(ctx, SKIN)
        ctx.fill()
        poly(ctx, [(x - 22 * s, y - 92 * s), (x - 6 * s, y - 96 * s), (x + 24 * s, y - 30 * s), (x + 6 * s, y - 26 * s)])
        src(ctx, mix(c1, (0, 0, 0), 0.08))
        ctx.fill()
    shy = y - 88 * s
    limb(ctx, [(x - 20 * s, shy), (x - 36 * s, y - 52 * s), (x - 28 * s, y - 24 * s)], 9.5 * s, SKIN)
    gy = (math.sin(u * 1.9 + ph0) * 0.5 + 0.5) * gest
    hand = (x + 40 * s + 8 * s * math.sin(u * 1.3 + ph0) * gest, y - 30 * s - 34 * s * gy)
    limb(ctx, [(x + 20 * s, shy), (x + 36 * s, y - 56 * s), hand], 9.5 * s, SKIN)
    if both:
        gy2 = (math.sin(u * 1.7 + ph0 + 1.3) * 0.5 + 0.5) * gest
        limb(ctx, [(x - 20 * s, shy), (x - 34 * s, y - 56 * s), (x - 40 * s, y - 30 * s - 30 * s * gy2)], 9.5 * s, SKIN)
    ctx.rectangle(x - 5 * s, y - 110 * s, 10 * s, 15 * s)
    src(ctx, SKIN_D)
    ctx.fill()
    face_front(ctx, x, y - 122 * s, s, fem)


def tiny(ctx, x, y, hp, u, fem, c1, c2, carry=None, ph0=0.0, walk=True, sit=False):
    """small distant figure, hp = pixel height"""
    s = hp / 100.0
    if sit:
        ell(ctx, x, y - 10 * s, 20 * s, 10 * s)
        src(ctx, c1)
        ctx.fill()
        rr(ctx, x - 9 * s, y - 46 * s, 18 * s, 30 * s, 5 * s)
        src(ctx, c2)
        ctx.fill()
        ctx.arc(x, y - 52 * s, 7 * s, 0, 2 * PI)
        src(ctx, SKIN_D)
        ctx.fill()
        ctx.arc(x, y - 55 * s, 6 * s, PI, 2 * PI)
        src(ctx, HAIR)
        ctx.fill()
        return
    ph = u * 5 + ph0
    sw = math.sin(ph) if walk else 0.0
    ell(ctx, x + 5 * s, y, 16 * s, 4 * s)
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()
    lw = max(1.0, 5 * s)
    if fem:
        poly(ctx, [(x - 8 * s, y - 62 * s), (x + 8 * s, y - 62 * s), (x + 12 * s + sw * 2 * s, y - 3 * s), (x - 12 * s + sw * 2 * s, y - 3 * s)])
        src(ctx, c1)
        ctx.fill()
        rr(ctx, x - 9 * s, y - 92 * s, 18 * s, 32 * s, 5 * s)
        src(ctx, c2)
        ctx.fill()
    else:
        limb(ctx, [(x - 3 * s, y - 22 * s), (x - 3 * s - sw * 5 * s, y)], lw, SKIN_D)
        limb(ctx, [(x + 3 * s, y - 22 * s), (x + 3 * s + sw * 5 * s, y)], lw, SKIN_D)
        ctx.rectangle(x - 9 * s, y - 60 * s, 18 * s, 40 * s)
        src(ctx, c2)
        ctx.fill()
        rr(ctx, x - 10 * s, y - 94 * s, 20 * s, 38 * s, 5 * s)
        src(ctx, c1)
        ctx.fill()
    limb(ctx, [(x - 9 * s, y - 88 * s), (x - 11 * s, y - 58 * s + sw * 4 * s)], max(0.8, 4 * s), SKIN)
    if carry == "basket":
        limb(ctx, [(x + 9 * s, y - 88 * s), (x + 12 * s, y - 112 * s)], max(0.8, 4 * s), SKIN)
    else:
        limb(ctx, [(x + 9 * s, y - 88 * s), (x + 11 * s, y - 58 * s - sw * 4 * s)], max(0.8, 4 * s), SKIN)
    ctx.arc(x, y - 101 * s, 7.5 * s, 0, 2 * PI)
    src(ctx, SKIN_D)
    ctx.fill()
    ctx.arc(x, y - 103 * s, 7 * s, PI * 1.05, 2 * PI - 0.05)
    src(ctx, HAIR)
    ctx.fill()
    if carry == "basket":
        ell(ctx, x, y - 112 * s, 15 * s, 5 * s)
        src(ctx, BAMBOO)
        ctx.fill()
        ell(ctx, x, y - 116 * s, 11 * s, 5 * s)
        src(ctx, PRODUCE[KINDS[int(ph0 * 10) % len(KINDS)]])
        ctx.fill()


# ================================================================== trees
def tree_surface(name, R, th, golden=False, seed=0):
    def build(ctx, rng):
        w2, gy = 1.3 * R + 10, 2.6 * R + th + 10
        tk = c("5E4632") if not golden else c("4A3427")
        # trunk with two branches
        bw = max(4, R * 0.13)
        ctx.move_to(w2 - bw, gy)
        ctx.curve_to(w2 - bw * 0.8, gy - th * 0.5, w2 - bw * 0.5, gy - th * 0.8, w2 - bw * 1.6, gy - th - R * 0.3)
        ctx.line_to(w2 + bw * 0.4, gy - th - R * 0.2)
        ctx.curve_to(w2 + bw * 0.5, gy - th * 0.8, w2 + bw * 0.8, gy - th * 0.5, w2 + bw, gy)
        ctx.close_path()
        g = cairo.LinearGradient(w2 - bw, 0, w2 + bw, 0)
        g.add_color_stop_rgb(0, *mix(tk, WHITE, 0.15))
        g.add_color_stop_rgb(1, *mix(tk, (0, 0, 0), 0.35))
        ctx.set_source(g)
        ctx.fill()
        for sx in (-1, 1):
            limb(ctx, [(w2, gy - th * 0.85), (w2 + sx * R * 0.45, gy - th - R * 0.35)], max(2, bw * 0.45), tk)
        cy = gy - th - R * 0.55
        cols = CANOPY if not golden else [mix(cc, c("C89A50"), 0.28) for cc in CANOPY]
        n = int(70 + R * 2.2)
        rng2 = RNG(seed)
        for i in range(n):
            a = rng2.uniform(0, 2 * PI)
            rad = rng2.uniform(0, 1) ** 0.6
            px, py = w2 + math.cos(a) * R * rad, cy + math.sin(a) * R * 0.72 * rad
            r = R * rng2.uniform(0.16, 0.28)
            dark = cl((py - cy) / (R * 0.8) * 0.5 + 0.5)
            col = cols[rng2.integers(0, len(cols))]
            ctx.arc(px + r * 0.25, py + r * 0.3, r, 0, 2 * PI)
            ctx.set_source_rgba(0.05, 0.1, 0.05, 0.3)
            ctx.fill()
            ctx.arc(px, py, r, 0, 2 * PI)
            src(ctx, mix(col, c("1E3E22"), 0.45 * dark))
            ctx.fill()
            if dark < 0.55:
                ctx.arc(px - r * 0.3, py - r * 0.35, r * 0.5, 0, 2 * PI)
                src(ctx, c("E6D08A") if golden else c("D9E8A0"), 0.4 * (1 - dark))
                ctx.fill()
    w = int(2.6 * R + 20)
    h = int(2.6 * R + th + 20)
    return cached(name, build, w, h), 1.3 * R + 10, 2.6 * R + th + 10


def draw_tree(ctx, name, x, y, R, th, golden=False, seed=0):
    surf, ox, oy = tree_surface(name, R, th, golden, seed)
    ctx.set_source_surface(surf, x - ox, y - oy)
    ctx.paint()


# ================================================================== WORLD for S1 / S6: elevated wide of the grounds
HZ1, F1, CH1 = 560.0, 600.0, 12.0


def p1(X, Z, Y=0.0):
    return 540 + X * F1 / Z, HZ1 + (CH1 - Y) * F1 / Z


def river_r(Z):
    return -4.0 - 0.22 * Z + 1.2 * math.sin(Z / 9.0)


def river_l(Z):
    return river_r(Z) - 26 - 0.1 * Z


ROWX = [2.5 + 4.2 * i for i in range(-1, 7)]
AISLES = [x + 2.1 for x in ROWX[:-1]]
TREES1 = [(river_r(z) + 1.4, z, 3.6, 6.5) for z in (12.5, 26, 43, 62, 86)] + \
    [(AISLES[1], 31, 3.8, 7.0), (AISLES[3], 31, 3.6, 6.8), (AISLES[2], 52, 3.8, 7.0), (AISLES[5], 52, 3.6, 6.5),
     (31, 14, 4.2, 7.2), (34, 27, 4.4, 7.5), (30, 44, 4.0, 7.0), (AISLES[4], 15.5, 3.4, 6.2)]


def _stalls():
    rng = RNG(11)
    out = []
    for i, X in enumerate(ROWX):
        Z = 8.6
        while Z < 74:
            ok = abs(Z - 31) > 1.9 and abs(Z - 52) > 1.9 and rng.uniform() > 0.08
            ok = ok and X - 1.35 > river_r(Z) + 2.4
            for tx, tz, tr, _ in TREES1:
                if abs(tx - X) < 2.6 and abs(tz - Z) < 2.6:
                    ok = False
            if ok:
                out.append(dict(X=X, Z=Z, col=TARPS[rng.integers(0, len(TARPS))], seed=int(rng.integers(0, 1 << 30)),
                                kinds=[KINDS[j] for j in rng.integers(0, len(KINDS), 4)], vend=rng.uniform() > 0.25,
                                vf=rng.uniform() > 0.4, vc=(SAREES[rng.integers(0, len(SAREES))], BLOUSES[rng.integers(0, len(BLOUSES))]),
                                pk_t=rng.uniform(0.5, 11.0), pk_pre=rng.uniform() < 0.2, keep=rng.uniform() < 0.22))
            Z += 2.75
    return out


STALLS = _stalls()


def _people1(n, seed, leaving=False):
    rng = RNG(seed)
    out = []
    for _ in range(n):
        lane = rng.integers(0, 3)
        if lane == 0:
            X = AISLES[rng.integers(0, len(AISLES))] + rng.uniform(-0.45, 0.45)
            mode = "z"
        elif lane == 1:
            X = None  # along the sand bank
            mode = "bank"
        else:
            X = rng.choice([31.0, 52.0]) + rng.uniform(-0.5, 0.5)  # cross aisle (holds Z)
            mode = "x"
        fem = rng.uniform() < 0.55
        out.append(dict(mode=mode, X=X, Z0=rng.uniform(7.5, 72), X0=rng.uniform(-3, 28),
                        v=(rng.uniform(0.5, 1.0) * (1 if leaving else rng.choice([-1, 1]))), fem=fem,
                        c1=SAREES[rng.integers(0, len(SAREES))] if fem else SHIRTS[rng.integers(0, len(SHIRTS))],
                        c2=BLOUSES[rng.integers(0, len(BLOUSES))] if fem else LUNGIS[rng.integers(0, len(LUNGIS))],
                        carry="basket" if (rng.uniform() < (0.6 if leaving else 0.3)) else None, ph=rng.uniform(0, 7),
                        stand=(rng.uniform() < 0.2 and not leaving)))
    return out


PEOPLE1 = _people1(150, 21)
PEOPLE6 = _people1(110, 61, leaving=True)


def world_bg(golden):
    def build(ctx, rng):
        if not golden:
            sky(ctx, c("86B6DC"), c("F3E6C6"), 600, sun=(900, 250), sun_r=34, sun_a=0.55)
            clouds(ctx, rng, 6, 110, 400, 0.45)
            hz1, hz2, hzc = c("A6BDB8"), c("86A897"), c("EDE6D0")
            g_far, g_near = c("A9C489"), c("6E9E48")
        else:
            sky(ctx, c("C98A6A"), c("FFD39A"), 600, sun=(560, 505), sun_r=46, sun_a=1.0)
            clouds(ctx, rng, 5, 160, 420, 0.25)
            glow(ctx, 560, 505, 900, c("FFB766"), 0.35)
            hz1, hz2, hzc = c("9C8A92"), c("7E7A78"), c("FFCF94")
            g_far, g_near = c("B7A86A"), c("6F7A3A")
        hill(ctx, rng, 470, 70, 61, hz1, [hz1], haze=0.45, hazecol=hzc, n=0)
        hill(ctx, rng, 530, 45, 62, hz2, CANOPY if not golden else [mix(x, c("8E7A5A"), 0.5) for x in CANOPY],
             haze=0.4, hazecol=hzc, n=1400, r=(3, 6))
        hill(ctx, rng, 600, 12, 63, MID if not golden else c("5E6A3A"),
             CANOPY if not golden else [mix(x, c("9A8050"), 0.35) for x in CANOPY], haze=0.22, hazecol=hzc, n=2200, r=(3, 6))
        if golden:
            glow(ctx, 560, 560, 420, c("FFD9A0"), 0.5)
        y_far = p1(0, 110)[1]
        ctx.rectangle(0, y_far, W, H - y_far)
        ctx.set_source(vgrad(ctx, y_far, H, [(0, g_far), (1, g_near)]))
        ctx.fill()
        # grass texture
        for _ in range(9000):
            y = rng.uniform(y_far, H)
            Z = CH1 * F1 / (y - HZ1)
            x = rng.uniform(-40, W + 40)
            X = (x - 540) * Z / F1
            if X < river_r(Z) + 2.0:
                continue
            r = 0.22 * F1 / Z * rng.uniform(0.6, 1.4)
            ell(ctx, x, y, r * 1.6, r * 0.5)
            col = mix(g_far, g_near, cl((y - y_far) / (H - y_far)))
            src(ctx, mix(col, c("C9D88A") if rng.uniform() < 0.5 else c("3E6A2C"), rng.uniform(0.1, 0.35)), 0.6)
            ctx.fill()
        zs = np.geomspace(5.0, 110, 90)

        def strip(xa, xb, z0=5.0, z1=110):
            zz = np.geomspace(z0, z1, 60)
            pts = [p1(xa(z), z) for z in zz] + [p1(xb(z), z) for z in zz[::-1]]
            poly(ctx, pts)

        # worn earth aisles and cross paths
        ea = c("C2A07A") if not golden else c("C89A68")
        for xa in AISLES:
            strip(lambda z, xa=xa: xa - 0.75, lambda z, xa=xa: xa + 0.75, 7.0, 76)
            src(ctx, ea, 0.55)
            ctx.fill()
        for zc in (31, 52, 76):
            zz = [zc - 0.9, zc + 0.9]
            poly(ctx, [p1(river_r(zz[0]) + 2.0, zz[0]), p1(40, zz[0]), p1(40, zz[1]), p1(river_r(zz[1]) + 2.0, zz[1])])
            src(ctx, ea, 0.55)
            ctx.fill()
        # ground shadows of stalls and trees (sun high-right / low-behind in golden)
        sdx, sdz = (0.9, 0.5) if not golden else (0.1, -3.2)
        for st in STALLS:
            X, Z = st["X"] + sdx, st["Z"] + sdz
            poly(ctx, [p1(X - 1.35, Z - 1.0), p1(X + 1.35, Z - 1.0), p1(X + 1.35, Z + 1.0), p1(X - 1.35, Z + 1.0)])
            ctx.set_source_rgba(0.08, 0.12, 0.05, 0.28 if not golden else 0.22)
            ctx.fill()
        for X, Z, R, Hh in TREES1:
            x, y = p1(X + sdx * 1.6, Z + sdz * 1.4)
            rx = R * 0.95 * F1 / Z
            ell(ctx, x, y, rx, rx * 0.45 * min(1.0, CH1 / Z) * (1.4 if golden else 1.0))
            ctx.set_source_rgba(0.06, 0.1, 0.04, 0.22)
            ctx.fill()
        # sand strip
        strip(lambda z: river_r(z) - 0.4, lambda z: river_r(z) + 2.4)
        src(ctx, SANDC if not golden else c("E2B886"))
        ctx.fill()
        # river
        strip(river_l, river_r)
        y0 = p1(0, 110)[1]
        if not golden:
            ctx.set_source(vgrad(ctx, y0, H, [(0, c("B9D6D0")), (0.25, c("7DB3AA")), (1, c("2E7672"))]))
        else:
            ctx.set_source(vgrad(ctx, y0, H, [(0, c("FFD9A0")), (0.3, c("D9A070")), (1, c("4E5A52"))]))
        ctx.fill()
        for _ in range(260):
            Z = float(np.exp(rng.uniform(np.log(5.5), np.log(105))))
            X = rng.uniform(river_l(Z), river_r(Z))
            x, y = p1(X, Z)
            ln = 1.2 * F1 / Z * rng.uniform(0.5, 1.5)
            ctx.rectangle(x - ln, y, 2 * ln, max(1, 0.06 * F1 / Z))
            src(ctx, WHITE if not golden else c("FFE2A8"), 0.2)
            ctx.fill()
        if golden:  # sun path on the water
            for _ in range(160):
                Z = float(np.exp(rng.uniform(np.log(30), np.log(108))))
                X = (560 - 540) * Z / F1 + rng.normal(0, 0.06 * Z)
                if not (river_l(Z) < X < river_r(Z)):
                    continue
                x, y = p1(X, Z)
                ln = 1.5 * F1 / Z * rng.uniform(0.5, 2)
                ctx.rectangle(x - ln, y, 2 * ln, max(1.2, 0.08 * F1 / Z))
                src(ctx, c("FFF0C8"), 0.55)
                ctx.fill()
        # wet edge line
        zz = np.geomspace(5.0, 110, 80)
        ctx.move_to(*p1(river_r(zz[0]), zz[0]))
        for z in zz[1:]:
            ctx.line_to(*p1(river_r(z), z))
        src(ctx, c("8E7A5A"), 0.5)
        ctx.set_line_width(2)
        ctx.stroke()
        # far bank (beyond the river): green with forest
        strip(lambda z: river_l(z) - 300, river_l, 5.0, 110)
        src(ctx, c("6E9A58") if not golden else c("6E6E3E"))
        ctx.fill()
        ctx.save()
        strip(lambda z: river_l(z) - 300, lambda z: river_l(z) - 3, 5.0, 110)
        ctx.clip()
        dabs(ctx, rng, 900, (-400, 600), lambda x: (y_far - 10, 760), lambda y: 4 + (y - 600) * 0.05,
             CANOPY if not golden else [mix(x, c("8E7A4A"), 0.35) for x in CANOPY])
        ctx.restore()
        # far distant stall-ish specks and trees beyond Z 76
        for _ in range(140):
            Z = rng.uniform(78, 108)
            X = rng.uniform(river_r(Z) + 3, 60)
            x, y = p1(X, Z)
            ctx.rectangle(x - 4, y - 3, 8, 3)
            src(ctx, TARPS[rng.integers(0, len(TARPS))], 0.8)
            ctx.fill()
    return build


def stall_el(ctx, st, u, golden=False, pack=0.0):
    X, Z = st["X"], st["Z"]
    hw, hd = 1.35, 1.0
    col = st["col"] if not golden else mix(st["col"], c("F2B06A"), 0.25)
    k = 1 - pack
    if k > 0.02:
        yf, yb = 2.1 * (0.35 + 0.65 * k), 2.35 * (0.35 + 0.65 * k)
        hw2 = hw * (0.4 + 0.6 * k)
        A, B = p1(X - hw2, Z - hd, yf), p1(X + hw2, Z - hd, yf)
        C, D = p1(X + hw2, Z + hd, yb), p1(X - hw2, Z + hd, yb)
        # poles (front)
        lw = max(1.0, 0.07 * F1 / Z)
        for P, (gx, gz) in ((A, (X - hw2, Z - hd)), (B, (X + hw2, Z - hd))):
            g = p1(gx, gz)
            ctx.move_to(*g)
            ctx.line_to(*P)
            src(ctx, c("5E4632"))
            ctx.set_line_width(lw)
            ctx.stroke()
        ctx.push_group()
        ctx.move_to(*A)
        mx_, my_ = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2 + 0.12 * F1 / Z
        qto(ctx, mx_, my_ + 0.1 * F1 / Z, B[0], B[1])
        ctx.line_to(*C)
        ctx.line_to(*D)
        ctx.close_path()
        g = cairo.LinearGradient(0, C[1], 0, A[1])
        g.add_color_stop_rgb(0, *mix(col, (0, 0, 0), 0.15))
        g.add_color_stop_rgb(1, *mix(col, WHITE, 0.18))
        ctx.set_source(g)
        ctx.fill()
        # center ridge crease & edge hem
        ctx.move_to((A[0] + D[0]) / 2 + (B[0] - A[0]) / 2, (A[1] + D[1]) / 2)
        ctx.line_to((B[0] + C[0]) / 2 - (B[0] - A[0]) / 2, (B[1] + C[1]) / 2)
        ctx.move_to(*A)
        qto(ctx, mx_, my_ + 0.1 * F1 / Z, B[0], B[1])
        src(ctx, mix(col, (0, 0, 0), 0.3), 0.5)
        ctx.set_line_width(max(0.8, 0.04 * F1 / Z))
        ctx.stroke()
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(cl(k * 1.4))
    if pack > 0.4:  # rolled tarp + sacks on the ground
        a = cl((pack - 0.4) / 0.3)
        x, y = p1(X - 0.6, Z - 0.4)
        x2, _ = p1(X + 0.7, Z - 0.4)
        r = 0.22 * F1 / Z
        rr(ctx, x, y - 2 * r, x2 - x, 2 * r, r)
        src(ctx, col, a)
        ctx.fill()
        ell(ctx, *p1(X + 0.9, Z - 1.1), 0.35 * F1 / Z, 0.3 * F1 / Z)
        src(ctx, c("D9CDB0"), a)
        ctx.fill()
    # vendor
    if st["vend"] and pack < 0.7:
        x, y = p1(X - 0.3, Z - 0.65)
        tiny(ctx, x, y, 1.05 * F1 / Z, u, st["vf"], st["vc"][0], st["vc"][1], sit=True)
    # mat + heaps in front
    m = cl(1 - pack * 1.3)
    if m > 0.02:
        z0, z1 = Z - hd - 0.75, Z - hd + 0.05
        ctx.push_group()
        poly(ctx, [p1(X - 1.15, z0), p1(X + 1.15, z0), p1(X + 1.15, z1), p1(X - 1.15, z1)])
        src(ctx, c("CDB98A") if not golden else c("D9AE78"))
        ctx.fill()
        for j, kd in enumerate(st["kinds"]):
            hx, hy = p1(X - 0.82 + j * 0.55, Z - hd - 0.38)
            r = 0.24 * F1 / Z
            ell(ctx, hx, hy, r * 1.1, r * 0.7)
            src(ctx, mix(PRODUCE[kd], (0, 0, 0), 0.3))
            ctx.fill()
            ell(ctx, hx - r * 0.1, hy - r * 0.15, r * 0.95, r * 0.55)
            src(ctx, PRODUCE[kd])
            ctx.fill()
            ell(ctx, hx - r * 0.3, hy - r * 0.3, r * 0.35, r * 0.18)
            src(ctx, WHITE, 0.3)
            ctx.fill()
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(m)


def person_pos1(p, u):
    if p["mode"] == "z":
        Z = 7.5 + (p["Z0"] - 7.5 + (0 if p["stand"] else p["v"] * u * 1.0)) % 66
        return p["X"], Z
    if p["mode"] == "bank":
        Z = 7.0 + (p["Z0"] - 7.0 + (0 if p["stand"] else p["v"] * u)) % 70
        return river_r(Z) + 1.0 + (p["ph"] % 1.0) * 0.8, Z
    Z = p["X"]  # cross aisle stores its Z in X
    X = -1 + (p["X0"] + 1 + (0 if p["stand"] else p["v"] * u)) % 30
    return X, Z


def draw_world(ctx, u, golden, people, pack_fn=None):
    paint(ctx, cached("w1gold" if golden else "w1day", world_bg(golden)))
    items = []
    for st in STALLS:
        items.append((st["Z"] - 1.0, 0, st))
    for i, (X, Z, R, Hh) in enumerate(TREES1):
        items.append((Z, 1, (i, X, Z, R, Hh)))
    for p in people:
        X, Z = person_pos1(p, u)
        if 5.2 < Z < 80:
            items.append((Z, 2, (p, X, Z)))
    items.sort(key=lambda it: -it[0])
    for _, kind, ob in items:
        if kind == 0:
            stall_el(ctx, ob, u, golden, pack_fn(ob, u) if pack_fn else 0.0)
        elif kind == 1:
            i, X, Z, R, Hh = ob
            x, y = p1(X, Z)
            draw_tree(ctx, f"t1_{i}_{int(golden)}", x, y, R * F1 / Z, (Hh - R * 0.5) * F1 / Z, golden, seed=100 + i)
        else:
            p, X, Z = ob
            x, y = p1(X, Z)
            hp = 1.62 * F1 / Z
            d = p["v"]
            if hp > 95:
                person_fb(ctx, x, y, hp / 280, u, p["fem"], p["c1"], p["c2"], back=d > 0, carry=p["carry"], ph0=p["ph"],
                          walk=not p["stand"], gesture=0.6 if p["stand"] else 0.0)
            else:
                tiny(ctx, x, y, hp, u, p["fem"], p["c1"], p["c2"], p["carry"], p["ph"], walk=not p["stand"])


# ------------------------------------------------------------------ SCENE 1: grounds overview
def shot1(ctx, u, d, ov):
    k = eio(u / d)
    ctx.save()
    cam(ctx, 1.0 + 0.11 * k, 560 + 50 * k, 980 - 40 * k)
    draw_world(ctx, u, False, PEOPLE1)
    # a country boat drifting on the Sabari
    bx, by = p1(river_r(30) - 9 + u * 0.25, 30)
    country_boat(ctx, bx, by, 0.22, 1, u, people=[(0.1, c("F2F2EE"))], sacks=1, wake=0.4)
    birds(ctx, u, 5, 300, 330, s=0.8)
    ctx.restore()
    label(ov, "శబరి నది", 230, 900, u, V(0.5), V(6.0))
    label(ov, "చింతూరు సంత", 640, 560, u, V(3.2), V(14.3))


# ------------------------------------------------------------------ SCENE 6: golden-hour closing
def pack6(st, u):
    if st["keep"]:
        return 0.0
    if st["pk_pre"]:
        return 1.0
    return cl((u - st["pk_t"]) / 2.2)


def shot6(ctx, u, d, ov):
    k = eio(u / d)
    ctx.save()
    cam(ctx, 1.12 - 0.12 * k, 600 - 40 * k, 940 + 40 * k)
    draw_world(ctx, u, True, PEOPLE6, pack6)
    birds(ctx, u, 9, 420 + u * 12, 420, s=0.9, col=(0.18, 0.12, 0.1))
    ctx.restore()
    # closing title in the clean sky
    if u > V(4.96):
        a = eio(prog(u, V(4.96), V(4.96) + 0.9))
        ov.append((TX.title("చింతూరు సంత", 104), 540, 250 + 18 * (1 - a), a, 1.0))
        ov.append((TX.label("శబరి నది ఒడ్డున  వారపు సంత", 36), 540, 365, eio(prog(u, V(5.6), V(5.6) + 0.8)), 1.0))


# ================================================================== SCENE 1b: where the people come from (terrain map)
PC = (640, 640)                       # Chinturu (east bank)
PK = (670, 1200)                      # Kunavaram (Sabari meets Godavari)
PV = (900, 1320)                      # V.R. Puram (down the Godavari)
PY = (205, 960)                       # Yetapaka (up the Godavari)
SAB = Path([(800, -80), (700, 250), (610, 470), (560, 640), (510, 850), (520, 1020), (575, 1150), (575, 1270)], 46, 92)
GOD = Path([(-120, 950), (120, 1050), (330, 1130), (575, 1270), (800, 1390), (1000, 1500), (1220, 1630)], 150, 210)
RD_K = Path([(PK[0] + 6, PK[1] - 16), (690, 1060), (640, 900), (645, 760), (PC[0] + 8, PC[1] + 22)], 10, 10)
RD_V = Path([(PV[0], PV[1] - 20), (870, 1120), (790, 920), (710, 760), (PC[0] + 34, PC[1] + 10)], 10, 10)
RD_Y = Path([(PY[0] + 16, PY[1] - 18), (330, 840), (450, 770), (545, 728), (PC[0] - 18, PC[1] + 16)], 10, 10)
VILL = [(420, 520), (780, 470), (790, 800), (400, 680), (560, 360), (880, 620), (300, 760)]


def bgR(ctx, rng):
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(vgrad(ctx, 0, H, [(0, c("4E7E44")), (1, c("3E6E3A"))]))
    ctx.fill()
    # forested hills: soft ridges with light from the upper-left
    for _ in range(26):
        x, y = rng.uniform(-100, W + 100), rng.uniform(-100, H + 100)
        rx, ry = rng.uniform(140, 320), rng.uniform(80, 180)
        g = cairo.RadialGradient(x - rx * 0.3, y - ry * 0.4, 5, x, y, rx)
        g.add_color_stop_rgba(0, *c("8FB86A"), 0.55)
        g.add_color_stop_rgba(0.6, *c("4E7E44"), 0.2)
        g.add_color_stop_rgba(1, *c("2A4E2A"), 0.0)
        ctx.save()
        ctx.translate(x, y)
        ctx.scale(1, ry / rx)
        ctx.translate(-x, -y)
        ctx.set_source(g)
        ctx.arc(x, y, rx, 0, 2 * PI)
        ctx.fill()
        ctx.restore()
    dabs(ctx, rng, 6500, (-40, W + 40), lambda x: (-40, H + 40), lambda y: 7, CANOPY, light=0.35, shade=0.3)
    # fields / clearings around villages
    for vx, vy in VILL + [PK, PV, PY, PC]:
        for _ in range(6):
            ctx.save()
            ctx.translate(vx + rng.uniform(-80, 80), vy + rng.uniform(-50, 50))
            ctx.rotate(rng.uniform(0, PI))
            rr(ctx, -rng.uniform(25, 55), -rng.uniform(15, 30), rng.uniform(50, 110), rng.uniform(30, 60), 8)
            src(ctx, [c("A9C46E"), c("C9C07A"), c("8EB45A")][rng.integers(0, 3)], 0.55)
            ctx.fill()
            ctx.restore()
    # rivers with sand banks
    for P, k in ((GOD, 1.0), (SAB, 1.0)):
        P.poly(ctx, 1.35)
        src(ctx, c("D6C49A"))
        ctx.fill()
    for P in (GOD, SAB):
        P.poly(ctx)
        ctx.set_source(vgrad(ctx, 0, H, [(0, c("6FB0B0")), (1, c("3E8E94"))]))
        ctx.fill()
        for _ in range(140):
            f = rng.uniform()
            p, t, n, w = P.at(f)
            o = rng.uniform(-0.35, 0.35) * w
            ctx.move_to(p[0] + n[0] * o - t[0] * 12, p[1] + n[1] * o - t[1] * 12)
            ctx.line_to(p[0] + n[0] * o + t[0] * 12, p[1] + n[1] * o + t[1] * 12)
            src(ctx, WHITE, 0.22)
            ctx.set_line_width(1.6)
            ctx.stroke()
    # village roads
    for vx, vy in VILL:
        ctx.move_to(vx, vy)
        qto(ctx, (vx + PC[0]) / 2 + 30, (vy + PC[1]) / 2, *PC)
        src(ctx, c("D9C29A"), 0.8)
        ctx.set_line_width(4)
        ctx.stroke()
    for P in (RD_K, RD_V, RD_Y):
        P.line(ctx)
        src(ctx, c("6E5A40"), 0.6)
        ctx.set_line_width(13)
        ctx.stroke()
        P.line(ctx)
        src(ctx, c("E3CFA6"))
        ctx.set_line_width(9)
        ctx.stroke()
    # small bridge where the Yetapaka road crosses the Sabari
    ctx.save()
    ctx.translate(548, 726)
    ctx.rotate(-0.42)
    ctx.rectangle(-70, -8, 140, 16)
    src(ctx, c("000000"), 0.3)
    ctx.fill()
    ctx.rectangle(-70, -11, 140, 16)
    src(ctx, c("D9D9D2"))
    ctx.fill()
    ctx.restore()
    # settlements: clusters of roofs
    for (vx, vy), big in [(p, False) for p in VILL] + [(PK, True), (PV, True), (PY, True), (PC, True)]:
        for _ in range(26 if big else 9):
            x, y = vx + rng.normal(0, 34 if big else 16), vy + rng.normal(0, 26 if big else 12)
            w = rng.uniform(8, 15)
            ctx.rectangle(x - w / 2 + 2, y - w * 0.35 + 3, w, w * 0.7)
            ctx.set_source_rgba(0, 0, 0, 0.3)
            ctx.fill()
            ctx.rectangle(x - w / 2, y - w * 0.35, w, w * 0.7)
            src(ctx, [c("C9644A"), c("B0A08A"), c("D9D2C0"), c("8E7A5A")][rng.integers(0, 4)])
            ctx.fill()
    # the santha grounds: colourful tarp specks beside Chinturu on the river bank
    for _ in range(70):
        x, y = PC[0] - 34 + rng.uniform(-6, 30), PC[1] - 60 + rng.uniform(0, 110)
        ctx.rectangle(x, y, 9, 6)
        src(ctx, TARPS[rng.integers(0, len(TARPS))])
        ctx.fill()


def _m2s(x, y, z, cx, cy):
    return W / 2 + z * (x - cx), H / 2 + z * (y - cy)


def flow(ctx, P, u, t0, col):
    """road lights up and pulses toward Chinturu"""
    a = prog(u, t0, t0 + 0.6)
    if a <= 0:
        return
    f1 = eio(prog(u, t0, t0 + 1.4))
    if P.line(ctx, 0, f1):
        src(ctx, col, 0.85 * a)
        ctx.set_line_width(7)
        ctx.stroke()
    for k in range(6):
        f = ((u - t0) * 0.22 + k / 6) % 1.0
        if f > f1:
            continue
        p = P.at(f)[0]
        glow(ctx, p[0], p[1], 16, col, 0.8 * a)


def shotR(ctx, u, d, ov):
    k = eio(prog(u, 0, V(2.6)))
    z = 1.32 - 0.32 * k + 0.03 * eio(u / d)
    cx, cy = 600 - 60 * k, 700 + 260 * k
    ctx.save()
    cam(ctx, z, cx, cy)
    paint(ctx, cached("bgR", bgR))
    # village spokes glow first (Chinturu mandal)
    a = prog(u, V(0.2), V(1.0))
    for vx, vy in VILL:
        if a > 0:
            glow(ctx, vx, vy, 34, AMB, 0.55 * a)
            ctx.arc(vx, vy, 6, 0, 2 * PI)
            src(ctx, WHITE, a)
            ctx.fill()
    flow(ctx, RD_K, u, V(2.32), AMB)
    flow(ctx, RD_V, u, V(3.12), AMB)
    flow(ctx, RD_Y, u, V(4.0), AMB)
    # traffic heading to the santha: autos, buses, bikes, a tractor-trolley
    rng = RNG(77)
    for P, t0 in ((RD_K, 0.0), (RD_V, 0.0), (RD_Y, 0.0)):
        for j in range(5):
            kind = ["auto", "bus", "bike", "auto", "truck"][j]
            f = (rng.uniform() + u * (0.035 if kind != "bike" else 0.05)) % 1.0
            p, t, n, w = P.at(f)
            vehicle_top(ctx, p[0] + n[0] * 3, p[1] + n[1] * 3, math.atan2(t[1], t[0]), kind,
                        VCOLS[rng.integers(0, len(VCOLS))] if kind != "auto" else c("E8C83A"), 0.55)
    pin(ctx, PC[0], PC[1], u, 0.05)
    for P_, t0 in ((PK, V(2.32)), (PV, V(3.12)), (PY, V(4.0))):
        pin(ctx, P_[0], P_[1], u, t0)
    ctx.restore()
    for name, (x, y), t0, dx, dy in (("చింతూరు సంత", PC, 0.1, 0, -70), ("చింతూరు మండలం", (430, 520), V(0.25), 0, -60),
                                      ("కూనవరం", PK, V(2.32), -120, 30), ("వి.ఆర్.పురం", PV, V(3.12), 30, 66),
                                      ("ఎటపాక", PY, V(4.0), 50, 64)):
        sx, sy = _m2s(x, y, z, cx, cy)
        label(ov, name, sx + dx, sy + dy, u, t0, V(10.6) if t0 > 0.2 else V(10.6))
    sx, sy = _m2s(400, 940, z, cx, cy)
    label(ov, "శబరి", sx, sy, u, V(5.6), V(10.6), size=32)
    sx, sy = _m2s(300, 1240, z, cx, cy)
    label(ov, "గోదావరి", sx, sy, u, V(5.9), V(10.6), size=32)


AMB = c("F4A226")

# ================================================================== SCENE 2: arrival footpath down the bank
P2 = Path([(925, 690), (860, 800), (700, 930), (640, 1080), (730, 1240), (590, 1440), (360, 1660), (160, 1990)], 24, 380)


def bg2(ctx, rng):
    sky(ctx, c("8DBADD"), c("F4E8CC"), 640, sun=(860, 230), sun_r=36, sun_a=0.6)
    clouds(ctx, rng, 5, 120, 420, 0.5)
    hill(ctx, rng, 470, 70, 21, c("A4BCB5"), [c("A4BCB5")], haze=0.45, hazecol=c("EEE6D2"), n=0)
    hill(ctx, rng, 545, 42, 22, c("86A897"), CANOPY, haze=0.35, hazecol=c("EEE6D2"), n=1600, r=(3, 6))
    # river on the left with far bank
    hill(ctx, rng, 598, 8, 23, MID, CANOPY, haze=0.2, hazecol=c("EEE6D2"), n=900, r=(3, 5), x1=600)
    poly(ctx, [(-20, 612), (600, 606), (520, 680), (300, 760), (-20, 820)])
    ctx.set_source(vgrad(ctx, 606, 820, [(0, c("B9D6D0")), (1, c("4E918A"))]))
    ctx.fill()
    for _ in range(80):
        y = rng.uniform(612, 800)
        x = rng.uniform(-20, 560 - (y - 606) * 1.2)
        ctx.rectangle(x, y, rng.uniform(10, 50), 1.5)
        src(ctx, WHITE, 0.22)
        ctx.fill()
    # upper bank plateau + village huts
    poly(ctx, [(600, 606), (W + 20, 590), (W + 20, H), (-20, H), (-20, 820), (300, 760), (520, 680)])
    ctx.set_source(vgrad(ctx, 600, H, [(0, c("9CBE72")), (0.3, c("7FAF56")), (1, c("5A8E3A"))]))
    ctx.fill()
    for hx, hy, sc in ((700, 668, 0.8), (800, 660, 0.7), (612, 676, 0.6)):
        ctx.rectangle(hx - 40 * sc, hy - 34 * sc, 80 * sc, 34 * sc)
        src(ctx, c("C8A27A"))
        ctx.fill()
        ctx.rectangle(hx - 8 * sc, hy - 22 * sc, 16 * sc, 22 * sc)
        src(ctx, c("5E4632"))
        ctx.fill()
        poly(ctx, [(hx - 52 * sc, hy - 30 * sc), (hx, hy - 70 * sc), (hx + 52 * sc, hy - 30 * sc)])
        src(ctx, c("A08A5A"))
        ctx.fill()
    dabs(ctx, rng, 500, (560, W + 40), lambda x: (600, 650), lambda y: 7 + (y - 600) * 0.08, CANOPY)
    # grass texture with perspective
    for _ in range(7000):
        y = 640 + rng.uniform() ** 1.2 * (H - 640)
        x = rng.uniform(-30, W + 30)
        if y < 820 - (x < 600) * 0 and x < 560 - (y - 606) * 1.2:
            continue
        r = 1.5 + (y - 620) * 0.012
        ctx.move_to(x, y)
        ctx.line_to(x + rng.uniform(-1, 1) * r, y - r * 3)
        src(ctx, c("C9DC8A") if rng.uniform() < 0.45 else c("3E6A2C"), 0.55)
        ctx.set_line_width(max(1, r * 0.5))
        ctx.stroke()
    # earth path
    P2.poly(ctx, 1.12)
    src(ctx, c("8E6A47"), 0.55)
    ctx.fill()
    P2.poly(ctx)
    ctx.set_source(vgrad(ctx, 690, H, [(0, c("D2B48C")), (1, c("B08560"))]))
    ctx.fill()
    for _ in range(900):
        f = rng.uniform() ** 0.8
        p, t, n, w = P2.at(f)
        o = rng.uniform(-0.45, 0.45) * w
        x, y = p[0] + n[0] * o, p[1] + n[1] * o
        r = 0.8 + f * 5
        ell(ctx, x, y, r * 1.3, r * 0.7)
        src(ctx, c("8E6A47") if rng.uniform() < 0.6 else c("E6CFA6"), 0.5)
        ctx.fill()
    P2.line(ctx, 0, 1, 0)
    src(ctx, c("9E7650"), 0.35)
    ctx.set_line_width(14)
    ctx.stroke()
    # bushes along the path
    for _ in range(26):
        f = rng.uniform(0.05, 1)
        p, t, n, w = P2.at(f)
        side = rng.choice([-1, 1])
        x, y = p[0] + n[0] * side * w * 0.7, p[1] + n[1] * side * w * 0.7
        r = 6 + f * 40
        dabs(ctx, rng, 14, (x - r, x + r), lambda xx, y=y, r=r: (y - r * 0.6, y), lambda yy, r=r: r * 0.35, CANOPY)
    # market roofs peeking at bottom-left (where the path leads)
    for (x0, y0, w, col) in ((-120, 1790, 420, TARPS[0]), (230, 1850, 380, TARPS[1]), (-60, 1600, 260, TARPS[3])):
        poly(ctx, [(x0, y0), (x0 + w, y0 - 30), (x0 + w + 40, y0 + 120), (x0 - 20, y0 + 150)])
        ctx.set_source(vgrad(ctx, y0 - 30, y0 + 150, [(0, mix(col, WHITE, 0.15)), (1, mix(col, (0, 0, 0), 0.2))]))
        ctx.fill()
    # shade tree right
    draw_tree(ctx, "t2", 930, 1265, 270, 400, seed=7)


WALK2 = [  # f0, fem, c1, c2, carry, lateral, kid, stick, c3
    (0.00, True, SAREES[0], BLOUSES[0], "basket", -0.15, False, False, None),
    (0.11, False, SHIRTS[0], LUNGIS[0], "bag", 0.2, False, False, c("E8B23A")),
    (0.20, True, SAREES[3], BLOUSES[1], "bundle", 0.05, False, False, c("C9A86A")),
    (0.27, False, SHIRTS[4], LUNGIS[3], None, -0.25, True, False, None),
    (0.36, False, SHIRTS[2], LUNGIS[1], "sack", 0.1, False, False, None),
    (0.47, True, SAREES[1], BLOUSES[4], "basket", -0.1, False, False, None),
    (0.57, False, SHIRTS[1], LUNGIS[4], None, 0.22, False, True, None),
    (0.66, True, SAREES[6], BLOUSES[2], "bag", -0.2, False, False, c("D45F7A")),
    (0.76, True, SAREES[4], BLOUSES[0], "basket", 0.12, False, False, None),
    (0.86, False, SHIRTS[5], LUNGIS[2], "bag", -0.05, False, False, c("D9CDB0")),
    (0.95, True, SAREES[2], BLOUSES[6], "basket", 0.2, False, False, None),
]


def shot2(ctx, u, d, ov):
    k = eio(u / d)
    ctx.save()
    cam(ctx, 1.02 + 0.07 * k, 560 - 20 * k, 1000 + 70 * k)
    paint(ctx, cached("bg2", bg2))
    figs = []
    for i, (f0, fem, c1, c2, carry, lat, kid, stick, c3) in enumerate(WALK2):
        g = f0 - 0.12 + 0.052 * u
        if g < 0 or g > 1.0:
            continue
        f = g ** 1.25
        p, t, n, w = P2.at(f)
        x, y = p[0] + n[0] * lat * w, p[1] + n[1] * lat * w
        s = 0.13 + 1.45 * f ** 1.7
        dd = 1 if t[0] > 0.05 else -1
        figs.append((y, x, s, fem, c1, c2, dd, carry, i, c3, kid, stick))
    figs.sort()
    for y, x, s, fem, c1, c2, dd, carry, i, c3, kid, stick in figs:
        walker_side(ctx, x, y, s, u, fem, c1, c2, dd, carry, ph0=i * 1.37, c3=c3, kid=kid, stick=stick)
    birds(ctx, u, 4, 330, 300, s=0.9)
    ctx.restore()
    label(ov, "శబరి ఒడ్డు", 250, 690, u, V(2.7), V(8.0))


# ================================================================== SCENE 3: inside the aisle (eye level)
VPX, VPY, F3, EYE = 540.0, 860.0, 900.0, 1.55


def p3(X, Y, Z):
    return VPX + X * F3 / Z, VPY + (EYE - Y) * F3 / Z


def _stalls3():
    rng = RNG(33)
    out = []
    for Zc in np.arange(2.2, 44, 2.9):
        for side in (-1, 1):
            out.append(dict(Z=float(Zc + rng.uniform(-0.2, 0.2)), side=side, col=TARPS[rng.integers(0, len(TARPS))],
                            kinds=[KINDS[j] for j in rng.integers(0, len(KINDS), 3)], seed=int(rng.integers(0, 1 << 30)),
                            fem=rng.uniform() < 0.62, c1=None, ph=rng.uniform(0, 6)))
            o = out[-1]
            o["c1"] = SAREES[rng.integers(0, len(SAREES))] if o["fem"] else SHIRTS[rng.integers(0, len(SHIRTS))]
            o["c2"] = BLOUSES[rng.integers(0, len(BLOUSES))] if o["fem"] else LUNGIS[rng.integers(0, len(LUNGIS))]
    return out


STALLS3 = _stalls3()


def bg3(ctx, rng):
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(vgrad(ctx, 0, VPY, [(0, c("8FBCDD")), (1, c("F2E8CF"))]))
    ctx.fill()
    hill(ctx, rng, 800, 40, 31, c("9FB8AE"), [c("9FB8AE")], haze=0.4, hazecol=c("EEE6D2"), n=0)
    dabs(ctx, rng, 700, (200, 880), lambda x: (700 + abs(x - 540) * 0.15, 862), lambda y: 6 + (y - 700) * 0.05, CANOPY)
    # ground
    ctx.rectangle(0, VPY, W, H - VPY)
    ctx.set_source(vgrad(ctx, VPY, H, [(0, c("CDB28A")), (1, c("A9825A"))]))
    ctx.fill()
    for _ in range(2600):
        y = VPY + 2 + rng.uniform() ** 1.6 * (H - VPY)
        Z = EYE * F3 / (y - VPY)
        X = rng.uniform(-4, 4)
        x = VPX + X * F3 / Z
        r = 0.03 * F3 / Z * rng.uniform(0.5, 1.6)
        ell(ctx, x, y, r * 1.4, r * 0.6)
        src(ctx, c("7E5E3E") if rng.uniform() < 0.6 else c("E6D2AE"), 0.45)
        ctx.fill()
    # worn centre line
    poly(ctx, [p3(-0.5, 0, 60), p3(0.5, 0, 60), p3(0.8, 0, 1.2), p3(-0.8, 0, 1.2)])
    src(ctx, c("9E7A55"), 0.25)
    ctx.fill()
    for st in sorted(STALLS3, key=lambda s: -s["Z"]):
        Z, sd, col = st["Z"], st["side"], st["col"]
        r2 = RNG(st["seed"])
        z0, z1 = Z - 1.35, Z + 1.35
        # shaded stall floor behind the mat
        poly(ctx, [p3(sd * 1.3, 0, z0), p3(sd * 4.5, 0, z0), p3(sd * 4.5, 0, z1), p3(sd * 1.3, 0, z1)])
        src(ctx, c("6E5236"), 0.45)
        ctx.fill()
        # back wall of sacks / cloth
        poly(ctx, [p3(sd * 4.3, 0, z0), p3(sd * 4.3, 1.4, z0), p3(sd * 4.3, 1.4, z1), p3(sd * 4.3, 0, z1)])
        src(ctx, mix(col, (0, 0, 0), 0.45))
        ctx.fill()
        for j in range(3):
            sx, sy = p3(sd * 3.9, 0, Z - 0.8 + j * 0.8)
            r = 0.32 * F3 / Z
            ell(ctx, sx, sy - r * 0.9, r * 0.8, r)
            src(ctx, c("D9CDB0"))
            ctx.fill()
        # mat
        poly(ctx, [p3(sd * 1.3, 0, z0 + 0.1), p3(sd * 2.8, 0, z0 + 0.1), p3(sd * 2.8, 0, z1 - 0.1), p3(sd * 1.3, 0, z1 - 0.1)])
        src(ctx, c("D6C28E"))
        ctx.fill()
        # heaps (back to front)
        for j, kd in enumerate(st["kinds"]):
            zz = Z + 0.8 - j * 0.8
            hx, hy = p3(sd * 2.0, 0, zz)
            w = 0.8 * F3 / zz
            if j == 1 and r2.uniform() < 0.6:
                rim = basket_front(ctx, hx, hy, w * 0.9, w * 0.35)
                produce_items(ctx, r2, hx, rim + w * 0.03, w * 0.8, w * 0.22, kd)
            else:
                ell(ctx, hx, hy, w * 0.55, w * 0.1)
                src(ctx, c("000000"), 0.2)
                ctx.fill()
                produce_items(ctx, r2, hx, hy, w, w * 0.34, kd)
        # canopy underside: inner edge low, outer edge high
        A, B = p3(sd * 1.25, 2.1, z0), p3(sd * 1.25, 2.1, z1)
        C, D = p3(sd * 4.6, 2.7, z1), p3(sd * 4.6, 2.7, z0)
        ctx.move_to(*A)
        mxp = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2 + 0.16 * F3 / Z)
        qto(ctx, mxp[0], mxp[1], B[0], B[1])
        ctx.line_to(*C)
        ctx.line_to(*D)
        ctx.close_path()
        g = cairo.LinearGradient(A[0], 0, D[0], 0)
        g.add_color_stop_rgb(0, *mix(col, WHITE, 0.2))
        g.add_color_stop_rgb(1, *mix(col, (0, 0, 0), 0.38))
        ctx.set_source(g)
        ctx.fill()
        ctx.move_to(*A)
        qto(ctx, mxp[0], mxp[1], B[0], B[1])
        src(ctx, mix(col, (0, 0, 0), 0.35))
        ctx.set_line_width(max(1, 0.05 * F3 / Z))
        ctx.stroke()
        # pole
        g0, g1 = p3(sd * 1.25, 0, z0), p3(sd * 1.25, 2.1, z0)
        ctx.move_to(*g0)
        ctx.line_to(*g1)
        src(ctx, c("6E4B2C"))
        ctx.set_line_width(max(1, 0.08 * F3 / Z))
        ctx.stroke()
    # tarps tied across the aisle, overhead
    for Zx, col in ((26.0, TARPS[5]), (15.5, TARPS[3]), (8.2, TARPS[1])):
        A, B = p3(-1.6, 2.75, Zx - 0.9), p3(1.6, 2.75, Zx - 0.9)
        C, D = p3(1.6, 2.9, Zx + 0.9), p3(-1.6, 2.9, Zx + 0.9)
        sag = 0.25 * F3 / Zx
        ctx.move_to(*A)
        qto(ctx, (A[0] + B[0]) / 2, A[1] + sag, B[0], B[1])
        ctx.line_to(*C)
        qto(ctx, (C[0] + D[0]) / 2, C[1] + sag, D[0], D[1])
        ctx.close_path()
        g = cairo.LinearGradient(0, C[1], 0, A[1] + sag)
        g.add_color_stop_rgb(0, *mix(col, (0, 0, 0), 0.4))
        g.add_color_stop_rgb(1, *mix(col, WHITE, 0.1))
        ctx.set_source(g)
        ctx.fill()
        for sx in (-1, 1):
            ctx.move_to(*p3(sx * 1.6, 2.75, Zx - 0.9))
            ctx.line_to(*p3(sx * 1.25, 2.1, Zx - 0.9))
        src(ctx, c("3A2A1E"), 0.7)
        ctx.set_line_width(max(1, 0.02 * F3 / Zx))
        ctx.stroke()
    # big shade trees over the market rows
    dabs(ctx, rng, 520, (-140, 470), lambda x: (-80, 150 + 0.55 * (470 - x)), lambda y: 24 + y * 0.03, CANOPY, light=0.35, shade=0.4)
    dabs(ctx, rng, 520, (640, W + 140), lambda x: (-80, 150 + 0.55 * (x - 640)), lambda y: 24 + y * 0.03, CANOPY, light=0.35, shade=0.4)
    dabs(ctx, rng, 160, (300, 800), lambda x: (-80, 40), lambda y: 22, CANOPY, light=0.35, shade=0.4)
    # dappled light on the aisle floor
    for _ in range(60):
        Z = float(np.exp(rng.uniform(np.log(2), np.log(30))))
        x, y = p3(rng.uniform(-1.0, 1.0), 0, Z)
        r = 0.25 * F3 / Z
        ell(ctx, x, y, r * 1.6, r * 0.4)
        src(ctx, c("FFF0C8"), 0.18)
        ctx.fill()


def _walkers3():
    rng = RNG(34)
    out = []
    for i in range(18):
        back = rng.uniform() < 0.5
        fem = rng.uniform() < 0.55
        out.append(dict(X=rng.uniform(-0.9, 0.9), Z0=rng.uniform(2.8, 30) if back else rng.uniform(8, 40), v=0.85 if back else -0.95,
                        back=back, fem=fem, c1=SAREES[rng.integers(0, len(SAREES))] if fem else SHIRTS[rng.integers(0, len(SHIRTS))],
                        c2=BLOUSES[rng.integers(0, len(BLOUSES))] if fem else LUNGIS[rng.integers(0, len(LUNGIS))],
                        carry=["basket", "bag", None, None][rng.integers(0, 4)], ph=rng.uniform(0, 7), kid=rng.uniform() < 0.1))
    # browsers / bargainers standing at stall fronts
    for X, Z, fem, b in ((1.05, 6.0, True, True), (-1.0, 9.5, False, True), (0.95, 14.0, True, False), (-1.05, 4.6, True, True)):
        out.append(dict(X=X, Z0=Z, v=0.0, back=b, fem=fem, c1=SAREES[int(Z) % 9] if fem else SHIRTS[int(Z) % 8],
                        c2=BLOUSES[int(Z) % 7] if fem else LUNGIS[int(Z) % 6], carry="bag", ph=Z, kid=False, stand=True))
    return out


WALK3 = _walkers3()


def shot3(ctx, u, d, ov):
    k = eio(u / d)
    ctx.save()
    cam(ctx, 1.0 + 0.13 * k, VPX, VPY + 40)
    paint(ctx, cached("bg3", bg3))
    items = []
    for st in STALLS3:
        x, y = p3(st["side"] * 3.1, 0, st["Z"])
        if -120 < x < W + 120 and st["Z"] > 4.5:
            items.append((st["Z"], 0, st, x, y))
    for w in WALK3:
        Z = w["Z0"] + w["v"] * u
        if 2.3 < Z < 45:
            x, y = p3(w["X"], 0, Z)
            items.append((Z, 1, w, x, y))
    items.sort(key=lambda it: -it[0])
    for Z, kind, ob, x, y in items:
        s = 1.6 * F3 / Z / 280
        if kind == 0:
            seated(ctx, x, y, s, u, ob["fem"], ob["c1"], ob["c2"], gest=0.8 if int(ob["ph"] * 10) % 3 else 0.3, ph0=ob["ph"])
            continue
        a = cl((Z - 2.3) / 0.8)
        if a < 1:
            ctx.push_group()
        person_fb(ctx, x, y, s, u, ob["fem"], ob["c1"], ob["c2"], back=ob["back"], carry=ob["carry"], ph0=ob["ph"],
                  walk=not ob.get("stand"), gesture=0.9 if ob.get("stand") else 0.0, kid=ob["kid"])
        if a < 1:
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(a)
    ctx.restore()


# ================================================================== SCENE 4: produce + vendor close-up
def _to_surface(arr):
    data = bytearray(arr.tobytes())
    s = cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, W, H, W * 4)
    s._keep = data  # noqa
    return s


_HOLD = []


def bg4(ctx, rng):
    # blurred, slightly enlarged aisle as background bokeh
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c2_ = cairo.Context(s)
    c2_.translate(W / 2, VPY)
    c2_.scale(1.35, 1.35)
    c2_.translate(-W / 2 + 60, -VPY)
    paint(c2_, cached("bg3", bg3))
    s.flush()
    arr = np.ndarray((H, W, 4), np.uint8, s.get_data()).copy()
    im = Image.fromarray(arr, "RGBA").filter(ImageFilter.GaussianBlur(22))
    blurred = cairo.ImageSurface.create_for_data(bytearray(im.tobytes()), cairo.FORMAT_ARGB32, W, H, W * 4)
    _HOLD.append(blurred)
    ctx.set_source_surface(blurred, 0, 0)
    ctx.paint()
    ctx.rectangle(0, 0, W, H)
    src(ctx, c("F4E2C0"), 0.12)
    ctx.fill()
    for _ in range(26):
        x, y, r = rng.uniform(0, W), rng.uniform(150, 1000), rng.uniform(20, 70)
        glow(ctx, x, y, r, c("FFF2D0"), rng.uniform(0.12, 0.3))


def fg4(ctx, rng):
    # woven mat in perspective
    poly(ctx, [(-40, 1230), (W + 40, 1210), (W + 40, H + 10), (-40, H + 10)])
    ctx.set_source(vgrad(ctx, 1210, H, [(0, c("C9B07E")), (1, c("A88E5A"))]))
    ctx.fill()
    for i in range(40):
        y = 1225 + (i / 40) ** 1.3 * 700
        ctx.move_to(-40, y)
        ctx.line_to(W + 40, y - 18 * (1 - i / 40))
        src(ctx, c("8A7048"), 0.35)
        ctx.set_line_width(1 + i * 0.06)
        ctx.stroke()
    for i in range(-20, 21):
        ctx.move_to(540 + i * 30, 1215)
        ctx.line_to(540 + i * 75, H)
        src(ctx, c("E3CFA0"), 0.25)
        ctx.set_line_width(1.5)
        ctx.stroke()
    # big basket of greens (left)
    rim = basket_front(ctx, 230, 1590, 420, 210)
    produce_items(ctx, rng, 230, rim + 20, 400, 170, "greens", n=260, r=26)
    # small baskets of green chilies (right)
    rim = basket_front(ctx, 900, 1520, 300, 140)
    produce_items(ctx, rng, 900, rim + 12, 280, 90, "chili", n=420, r=18)
    # chili seedling bundles on the mat
    for bx, by in ((520, 1440), (610, 1452), (690, 1436)):
        for j in range(7):
            a = -PI / 2 + (j - 3) * 0.16
            ctx.move_to(bx, by)
            ctx.line_to(bx + math.cos(a) * 80, by + math.sin(a) * 80)
            src(ctx, c("5E8A3A"))
            ctx.set_line_width(3)
            ctx.stroke()
            for q in range(3):
                lx, ly = bx + math.cos(a) * (50 + q * 14), by + math.sin(a) * (50 + q * 14)
                ell(ctx, lx + (q - 1) * 6, ly, 9, 5)
                src(ctx, c("4E9A3A"))
                ctx.fill()
        rr(ctx, bx - 12, by - 6, 24, 12, 4)
        src(ctx, c("B83A3A"))
        ctx.fill()
        for q in range(6):
            ctx.move_to(bx - 8 + q * 3, by + 4)
            ctx.line_to(bx - 12 + q * 5, by + 28)
        src(ctx, c("8A6A4A"))
        ctx.set_line_width(1.5)
        ctx.stroke()
    # banana leaf with dried fish (front centre)
    ctx.save()
    ctx.translate(540, 1690)
    ctx.rotate(-0.05)
    ell(ctx, 0, 0, 260, 95)
    ctx.set_source(vgrad(ctx, -95, 95, [(0, c("5EA048")), (1, c("3E7A30"))]))
    ctx.fill()
    ctx.move_to(-255, 0)
    ctx.line_to(255, 0)
    src(ctx, c("A8D080"), 0.7)
    ctx.set_line_width(4)
    ctx.stroke()
    for row in range(3):
        for j in range(6):
            fx, fy = -190 + j * 76 + row * 20, -40 + row * 38
            ctx.save()
            ctx.translate(fx, fy)
            ctx.rotate(0.15 * (j % 2) - 0.1)
            ell(ctx, 0, 0, 34, 10)
            ctx.set_source(vgrad(ctx, -10, 10, [(0, c("C9B48E")), (1, c("7E6648"))]))
            ctx.fill()
            poly(ctx, [(30, 0), (48, -11), (48, 11)])
            src(ctx, c("8E7652"))
            ctx.fill()
            ctx.arc(-24, -2, 2.5, 0, 2 * PI)
            src(ctx, c("2A2018"))
            ctx.fill()
            ctx.restore()
    ctx.restore()
    # honey bottles (front-left)
    for i, (bx, by) in enumerate(((110, 1860), (205, 1880), (300, 1850))):
        rr(ctx, bx - 40, by - 170, 80, 170, 18)
        ctx.set_source(vgrad(ctx, by - 170, by, [(0, c("E8A030")), (1, c("9A5A12"))]))
        ctx.fill()
        rr(ctx, bx - 16, by - 205, 32, 40, 6)
        src(ctx, c("C9922E"))
        ctx.fill()
        rr(ctx, bx - 18, by - 218, 36, 18, 5)
        src(ctx, c("D9CDB0"))
        ctx.fill()
        rr(ctx, bx - 28, by - 150, 12, 120, 6)
        src(ctx, WHITE, 0.4)
        ctx.fill()
        rr(ctx, bx - 32, by - 110, 64, 48, 4)
        src(ctx, c("F2EAD0"), 0.85)
        ctx.fill()
    # tomatoes in a basket (front-right)
    rim = basket_front(ctx, 900, 1900, 330, 170)
    produce_items(ctx, rng, 900, rim + 14, 310, 90, "tomato", n=70, r=30)


def vendor_close(ctx, u, x0, y0, S):
    """medium close-up of a woman vendor; face centre (x0,y0); S px per unit (face rx = 13 units)"""
    blink = 1.0 - max(0.0, 1 - abs(((u + 0.7) % 3.4) - 0.12) / 0.12)
    breath = math.sin(u * 1.4) * 0.35
    tilt = math.sin(u * 0.6) * 0.025
    ctx.save()
    ctx.translate(x0, y0)
    ctx.scale(S, S)
    # hair mass + bun behind
    ell(ctx, 6, 13, 10, 8)
    src(ctx, c("1A120E"))
    ctx.fill()
    ctx.save()
    ctx.translate(0, breath)
    # torso
    ctx.move_to(-12, 18)
    ctx.curve_to(-20, 24, -30, 25, -33, 34)
    ctx.line_to(-38, 90)
    ctx.line_to(38, 90)
    ctx.line_to(33, 34)
    ctx.curve_to(30, 25, 20, 24, 12, 18)
    ctx.close_path()
    g = cairo.LinearGradient(-36, 0, 36, 0)
    g.add_color_stop_rgb(0, *c("1F5E3A"))
    g.add_color_stop_rgb(0.45, *c("2E8A52"))
    g.add_color_stop_rgb(1, *c("1A4E30"))
    ctx.set_source(g)
    ctx.fill()
    # neck
    ctx.move_to(-6.5, 8)
    ctx.line_to(-7, 22)
    qto(ctx, 0, 26, 7, 22)
    ctx.line_to(6.5, 8)
    ctx.close_path()
    ctx.set_source(vgrad(ctx, 8, 26, [(0, SKIN_D), (0.35, SKIN), (1, mix(SKIN, WHITE, 0.08))]))
    ctx.fill()
    # black-bead chain
    ctx.move_to(-7, 18)
    qto(ctx, 0, 30, 7, 18)
    src(ctx, c("1A1A1A"))
    ctx.set_line_width(0.7)
    ctx.stroke()
    # pallu draped over her left shoulder (viewer right) across to the waist
    poly(ctx, [(10, 19), (30, 26), (36, 40), (0, 92), (-40, 92), (-36, 74)])
    g = cairo.LinearGradient(-30, 30, 30, 60)
    g.add_color_stop_rgb(0, *c("7A1626"))
    g.add_color_stop_rgb(0.5, *c("A32638"))
    g.add_color_stop_rgb(1, *c("6A1220"))
    ctx.set_source(g)
    ctx.fill()
    ctx.move_to(10, 19)
    ctx.line_to(-36, 74)
    src(ctx, c("D9A93A"))
    ctx.set_line_width(2.6)
    ctx.stroke()
    ctx.move_to(12, 22.5)
    ctx.line_to(-34, 78)
    src(ctx, c("F0C85A"), 0.8)
    ctx.set_line_width(0.6)
    ctx.stroke()
    for i in range(8):
        ctx.move_to(14 + i * 2.2, 27 + i * 1.5)
        ctx.line_to(-12 + i * 3.6, 90)
    src(ctx, c("5A0E18"), 0.25)
    ctx.set_line_width(0.6)
    ctx.stroke()
    ctx.restore()
    ctx.save()
    ctx.rotate(tilt)
    # ears + jhumkas
    for sx in (-1, 1):
        ell(ctx, sx * 13, 1.5, 2.2, 3.4)
        src(ctx, SKIN_D)
        ctx.fill()
        sway = math.sin(u * 2.4 + sx) * 0.6
        ctx.arc(sx * 13.3, 5.4, 0.7, 0, 2 * PI)
        src(ctx, c("E8C35A"))
        ctx.fill()
        ctx.move_to(sx * 13.3 - 1.6 + sway, 9.2)
        ctx.arc(sx * 13.3 + sway, 9.0, 1.6, PI, 2 * PI)
        ctx.close_path()
        src(ctx, c("D9A93A"))
        ctx.fill()
        for q in range(3):
            ctx.arc(sx * 13.3 + sway - 1.2 + q * 1.2, 9.7, 0.35, 0, 2 * PI)
        src(ctx, c("F5D57A"))
        ctx.fill()
    # face
    ctx.move_to(0, -16.5)
    ctx.curve_to(8.5, -16.5, 13.2, -9, 13, 0)
    ctx.curve_to(12.6, 8, 8, 15.5, 0, 16.5)
    ctx.curve_to(-8, 15.5, -12.6, 8, -13, 0)
    ctx.curve_to(-13.2, -9, -8.5, -16.5, 0, -16.5)
    g = cairo.RadialGradient(-3.5, -4, 1, 0, 1, 18)
    g.add_color_stop_rgb(0, *mix(SKIN, WHITE, 0.18))
    g.add_color_stop_rgb(0.6, *SKIN)
    g.add_color_stop_rgb(1, *SKIN_D)
    ctx.set_source(g)
    ctx.fill()
    for sx in (-1, 1):  # cheeks
        glow(ctx, sx * 7, 5, 4.5, c("C96A50"), 0.18)
    glow(ctx, 9, 6, 7, c("5A3420"), 0.18)  # jaw shade side
    # hair (centre parting, oiled)
    ctx.move_to(-13.6, 3)
    ctx.curve_to(-15, -14, -8, -20.5, 0, -20)
    ctx.curve_to(8, -20.5, 15, -14, 13.6, 3)
    ctx.curve_to(12.6, -5, 9.5, -10.5, 4, -12.8)
    ctx.curve_to(2, -13.5, 0.6, -13.6, 0, -13.2)
    ctx.curve_to(-0.6, -13.6, -2, -13.5, -4, -12.8)
    ctx.curve_to(-9.5, -10.5, -12.6, -5, -13.6, 3)
    g = cairo.LinearGradient(-14, -20, 14, 0)
    g.add_color_stop_rgb(0, *c("2E2420"))
    g.add_color_stop_rgb(0.5, *c("140E0B"))
    g.add_color_stop_rgb(1, *c("241A16"))
    ctx.set_source(g)
    ctx.fill()
    for sx in (-1, 1):
        ctx.move_to(sx * 1.2, -19.5)
        ctx.curve_to(sx * 6, -18.8, sx * 11, -14, sx * 12.4, -4)
        src(ctx, c("6A5A50"), 0.35)
        ctx.set_line_width(0.4)
        ctx.stroke()
    ctx.move_to(0, -19.8)
    ctx.line_to(0, -13.3)
    src(ctx, c("B05A4A"), 0.55)
    ctx.set_line_width(0.45)
    ctx.stroke()
    # eyebrows
    for sx in (-1, 1):
        ctx.move_to(sx * 2.4, -5.6)
        ctx.curve_to(sx * 4, -7.0, sx * 6.6, -7.2, sx * 8.4, -5.8)
        src(ctx, c("1E1612"))
        ctx.set_line_width(0.75)
        ctx.stroke()
    # eyes (looking slightly toward the customer on the left)
    for sx in (-1, 1):
        ex, ey = sx * 5.1, -2.0
        hh = 1.25 * blink
        ctx.save()
        ctx.move_to(ex - 2.6, ey)
        ctx.curve_to(ex - 1.2, ey - hh * 1.3, ex + 1.2, ey - hh * 1.3, ex + 2.6, ey)
        ctx.curve_to(ex + 1.2, ey + hh * 0.9, ex - 1.2, ey + hh * 0.9, ex - 2.6, ey)
        ctx.close_path()
        src(ctx, c("F2E8DA"))
        ctx.fill_preserve()
        ctx.clip()
        ctx.arc(ex - 0.45, ey + 0.05, 1.15, 0, 2 * PI)
        src(ctx, c("3A2416"))
        ctx.fill()
        ctx.arc(ex - 0.45, ey + 0.05, 0.6, 0, 2 * PI)
        src(ctx, c("0E0806"))
        ctx.fill()
        ctx.arc(ex - 0.15, ey - 0.35, 0.28, 0, 2 * PI)
        src(ctx, WHITE, 0.9)
        ctx.fill()
        ctx.restore()
        ctx.move_to(ex - 2.8, ey + 0.1)
        ctx.curve_to(ex - 1.2, ey - hh * 1.35 - 0.05, ex + 1.2, ey - hh * 1.35 - 0.05, ex + 2.8, ey - 0.1)
        src(ctx, c("140C08"))
        ctx.set_line_width(0.5)
        ctx.stroke()
        ctx.move_to(ex - 2.2, ey + hh * 0.9 + 0.3)
        qto(ctx, ex, ey + hh * 1.2 + 0.4, ex + 2.2, ey + hh * 0.9 + 0.3)
        src(ctx, c("5A3420"), 0.35)
        ctx.set_line_width(0.3)
        ctx.stroke()
    # nose
    ctx.move_to(0.8, -2)
    ctx.curve_to(1.4, 1.5, 2.2, 3.2, 1.6, 4.6)
    src(ctx, c("6A4028"), 0.45)
    ctx.set_line_width(0.45)
    ctx.stroke()
    for sx in (-1, 1):
        ell(ctx, sx * 1.35, 4.8, 0.65, 0.35)
        src(ctx, c("4A2A1A"), 0.7)
        ctx.fill()
    glow(ctx, -0.3, 3.4, 1.4, WHITE, 0.25)
    ctx.arc(1.95, 4.0, 0.42, 0, 2 * PI)  # nose stud
    src(ctx, c("F5D57A"))
    ctx.fill()
    # lips: gentle smile
    sm = 0.4 + 0.15 * math.sin(u * 0.8)
    ctx.move_to(-3.6, 8.6 - sm)
    ctx.curve_to(-1.8, 7.6, -0.6, 7.9, 0, 8.0)
    ctx.curve_to(0.6, 7.9, 1.8, 7.6, 3.6, 8.6 - sm)
    ctx.curve_to(2, 9.0, -2, 9.0, -3.6, 8.6 - sm)
    src(ctx, c("8A4038"))
    ctx.fill()
    ctx.move_to(-3.6, 8.6 - sm)
    ctx.curve_to(-2, 9.2, 2, 9.2, 3.6, 8.6 - sm)
    ctx.curve_to(2, 11.0, -2, 11.0, -3.6, 8.6 - sm)
    src(ctx, c("9E4E44"))
    ctx.fill()
    ctx.move_to(-3.6, 8.6 - sm)
    ctx.curve_to(-2, 9.2, 2, 9.2, 3.6, 8.6 - sm)
    src(ctx, c("4A1E18"))
    ctx.set_line_width(0.4)
    ctx.stroke()
    glow(ctx, 0, 10, 1.2, WHITE, 0.15)
    # bindi
    ctx.arc(0, -8.0, 0.85, 0, 2 * PI)
    src(ctx, c("C21E2A"))
    ctx.fill()
    ctx.restore()
    # her right arm (viewer left) offering a bunch of greens
    off = math.sin(u * 1.1) * 1.6
    hand = (-44 + off, 50 - abs(off) * 0.6)
    limb(ctx, [(-29, 32), (-37, 62), hand], 7.2, SKIN)
    for i in range(6):
        t = 0.55 + i * 0.07
        bx = -37 + (hand[0] + 37) * t
        by = 62 + (hand[1] - 62) * t
        ctx.save()
        ctx.translate(bx, by)
        ctx.rotate(math.atan2(hand[1] - 62, hand[0] + 37) + PI / 2)
        ell(ctx, 0, 0, 4.0, 1.0)
        src(ctx, c("2E8A3A") if i % 2 else c("E8C35A"))
        ctx.set_line_width(0.6)
        ctx.stroke()
        ctx.restore()
    # bunch of greens held up
    rng = RNG(44)
    for i in range(46):
        a = rng.uniform(-2.7, -1.1)
        ln = rng.uniform(8, 18)
        px, py = hand[0] + math.cos(a) * ln, hand[1] + math.sin(a) * ln
        ctx.move_to(*hand)
        ctx.line_to(px, py)
        src(ctx, c("6A9A3A"))
        ctx.set_line_width(0.4)
        ctx.stroke()
        ctx.save()
        ctx.translate(px, py)
        ctx.rotate(a + PI / 2 + math.sin(u * 2 + i) * 0.05)
        ell(ctx, 0, -2, 2.0, 3.6)
        src(ctx, mix(c("3E8A34"), c("1F5A22"), rng.uniform(0, 0.6)))
        ctx.fill()
        ell(ctx, -0.5, -2.8, 0.7, 1.4)
        src(ctx, c("A6D070"), 0.35)
        ctx.fill()
        ctx.restore()
    ell(ctx, hand[0], hand[1], 3.4, 2.8)
    src(ctx, SKIN)
    ctx.fill()
    # left arm resting toward the basket (viewer right)
    limb(ctx, [(29, 32), (37, 62), (18, 76)], 7.2, SKIN)
    for i in range(5):
        bx, by = 37 + (18 - 37) * (0.5 + i * 0.07), 62 + (76 - 62) * (0.5 + i * 0.07)
        ell(ctx, bx, by, 1.2, 4.0)
        src(ctx, c("2E8A3A") if i % 2 else c("E8C35A"))
        ctx.set_line_width(0.6)
        ctx.stroke()
    ctx.restore()


def shot4(ctx, u, d, ov):
    k = eio(u / d)
    ctx.save()
    cam(ctx, 1.0 + 0.07 * k, 560 + 40 * k, 980 - 60 * k)
    paint(ctx, cached("bg4", bg4))
    for i in range(10):  # drifting bokeh
        rng = RNG(400 + i)
        x = (rng.uniform(0, W) + u * rng.uniform(4, 10)) % W
        glow(ctx, x, rng.uniform(200, 900), rng.uniform(25, 55), c("FFF2D0"), 0.16)
    vendor_close(ctx, u, 700, 760, 10.0)
    paint(ctx, cached("fg4", fg4))
    ctx.restore()
    # a passer-by drifting past, out of focus, in the foreground
    t = prog(u, V(6.3), V(8.4))
    if 0 < t < 1:
        x = -260 + t * (W + 520)
        ctx.save()
        ctx.push_group()
        person_fb(ctx, x, 2350, 3.6, u, True, c("2F7FA0"), c("E8B23A"), back=False, walk=True, ph0=1.0)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(0.55 * math.sin(t * PI))
        ctx.restore()


# ================================================================== SCENE 5: riverbank rest under a shade tree
def bg5(ctx, rng):
    sky(ctx, c("A3C8E3"), c("F3EAD2"), 560, sun=(220, 230), sun_r=32, sun_a=0.6)
    hill(ctx, rng, 470, 60, 51, c("A2B9B0"), [c("A2B9B0")], haze=0.45, hazecol=c("F0E8D4"), n=0)
    hill(ctx, rng, 540, 36, 52, c("88A694"), CANOPY, haze=0.35, hazecol=c("F0E8D4"), n=1300, r=(3, 6))
    hill(ctx, rng, 585, 14, 53, MID, CANOPY, haze=0.2, hazecol=c("F0E8D4"), n=1600, r=(4, 7))
    ctx.rectangle(0, 600, W, 520)
    ctx.set_source(vgrad(ctx, 600, 1120, [(0, c("C9E0D8")), (0.35, c("86BBB2")), (1, c("3E8A84"))]))
    ctx.fill()
    for _ in range(200):
        y = 606 + rng.uniform() ** 1.3 * 500
        ctx.rectangle(rng.uniform(-40, W), y, rng.uniform(15, 110) * (0.3 + (y - 600) / 450), 1.6)
        src(ctx, WHITE, 0.18)
        ctx.fill()
    # near bank: wet sand edge, pebbles, stones
    ctx.move_to(-20, 1105)
    for x in range(0, W + 41, 40):
        ctx.line_to(x, 1105 + 14 * math.sin(x / 90) + rng.uniform(-4, 4))
    ctx.line_to(W + 20, H)
    ctx.line_to(-20, H)
    ctx.close_path()
    ctx.set_source(vgrad(ctx, 1100, H, [(0, c("BBA580")), (0.12, c("D6C39C")), (0.4, c("C2AE84")), (0.65, c("8EA65E")), (1, c("5E8A3C"))]))
    ctx.fill()
    for _ in range(1600):
        y = 1110 + rng.uniform() ** 1.4 * 560
        x = rng.uniform(-20, W + 20)
        r = 1 + (y - 1100) * 0.012 * rng.uniform(0.5, 1.5)
        ell(ctx, x, y, r * 1.5, r)
        src(ctx, c("8E7A5A") if rng.uniform() < 0.5 else c("EEE2C4"), 0.5)
        ctx.fill()
    for _ in range(18):
        x, y = rng.uniform(-20, W), rng.uniform(1130, 1420)
        r = 14 + (y - 1100) * 0.12
        ell(ctx, x, y, r * 1.5, r * 0.8)
        ctx.set_source(vgrad(ctx, y - r, y + r, [(0, c("B8B0A0")), (1, c("6E685E"))]))
        ctx.fill()
    for _ in range(3000):  # grass lower part
        y = 1450 + rng.uniform() ** 0.8 * 480
        x = rng.uniform(-20, W + 20)
        r = 2 + (y - 1400) * 0.02
        ctx.move_to(x, y)
        ctx.line_to(x + rng.uniform(-1, 1) * r, y - r * 3)
        src(ctx, c("C9DC8A") if rng.uniform() < 0.45 else c("3E6A2C"), 0.5)
        ctx.set_line_width(max(1, r * 0.4))
        ctx.stroke()
    # big shade tree (trunk + roots), canopy drawn in shot as top layer
    ell(ctx, 780, 1600, 520, 140)
    ctx.set_source_rgba(0.06, 0.1, 0.04, 0.32)
    ctx.fill()
    ctx.move_to(860, 1560)
    ctx.curve_to(880, 1300, 850, 1000, 800, 640)
    ctx.line_to(910, 640)
    ctx.curve_to(930, 1000, 960, 1300, 990, 1570)
    ctx.curve_to(1030, 1590, 1060, 1600, 1080, 1610)
    ctx.line_to(800, 1600)
    ctx.curve_to(820, 1590, 840, 1580, 860, 1560)
    ctx.close_path()
    g = cairo.LinearGradient(840, 0, 1000, 0)
    g.add_color_stop_rgb(0, *c("7A6248"))
    g.add_color_stop_rgb(0.5, *c("5E4632"))
    g.add_color_stop_rgb(1, *c("3A2A1E"))
    ctx.set_source(g)
    ctx.fill()
    for k in range(9):
        ctx.move_to(880 + k * 10, 1500)
        ctx.curve_to(870 + k * 12, 1200, 850 + k * 10, 900, 820 + k * 9, 650)
    src(ctx, c("2E2018"), 0.25)
    ctx.set_line_width(2)
    ctx.stroke()
    limb(ctx, [(850, 820), (640, 560), (520, 420)], 34, c("5E4632"))
    limb(ctx, [(900, 720), (1060, 480)], 30, c("5E4632"))


def canopy5(ctx, rng):
    cols = CANOPY
    for i in range(1500):
        a = rng.uniform(0, 2 * PI)
        rad = rng.uniform(0, 1) ** 0.55
        px, py = 820 + math.cos(a) * 640 * rad, 300 + math.sin(a) * 330 * rad
        r = rng.uniform(26, 52)
        dark = cl((py - 0) / 700)
        col = cols[rng.integers(0, len(cols))]
        ctx.arc(px + 8, py + 10, r, 0, 2 * PI)
        ctx.set_source_rgba(0.04, 0.09, 0.04, 0.3)
        ctx.fill()
        ctx.arc(px, py, r, 0, 2 * PI)
        src(ctx, mix(col, c("1E3E22"), 0.5 * dark))
        ctx.fill()
        if dark < 0.6:
            ctx.arc(px - r * 0.3, py - r * 0.35, r * 0.5, 0, 2 * PI)
            src(ctx, c("D9E8A0"), 0.35 * (1 - dark))
            ctx.fill()


def shot5(ctx, u, d, ov):
    k = eio(u / d)
    ctx.save()
    cam(ctx, 1.03 + 0.06 * k, 520 + 40 * k, 1000)
    paint(ctx, cached("bg5", bg5))
    # water sparkle
    rng = RNG(5)
    for i in range(80):
        y = 610 + rng.uniform() ** 1.3 * 480
        x = (rng.uniform(-60, W + 60) + u * (6 + (y - 600) * 0.03)) % (W + 120) - 60
        w = (8 + (y - 600) * 0.08) * rng.uniform(0.6, 1.4)
        ctx.move_to(x - w, y)
        ctx.line_to(x + w, y)
        src(ctx, WHITE, 0.3 * abs(math.sin(u + i)))
        ctx.set_line_width(1.6)
        ctx.stroke()
    country_boat(ctx, 220 + u * 14, 760, 0.5, 1, u, people=[(0.1, c("F2F2EE"))], sacks=2, wake=0.5)
    # woman rinsing hands at the water's edge
    px, py = 330, 1125
    for q in range(3):
        r = ((u * 0.8 + q / 3) % 1.0)
        ell(ctx, px + 92, py + 4, 20 + 90 * r, 6 + 20 * r)
        ctx.set_source_rgba(1, 1, 1, 0.55 * (1 - r))
        ctx.set_line_width(2.5)
        ctx.stroke()
    rub = math.sin(u * 6) * 5
    bent_woman(ctx, px, py, 1.0, 1.0, c("8E3E8E"), c("E8B23A"), (px + 92 + rub, py - 6), crouch=0.9)
    if (u * 1.7) % 1.0 < 0.5:
        for q in range(4):
            ctx.arc(px + 86 + q * 6 + rub, py - 10 + ((u * 9 + q) % 1.0) * 18, 2.4, 0, 2 * PI)
            ctx.set_source_rgba(0.88, 0.96, 1, 0.8)
            ctx.fill()
    # man re-tying his basket on the sand
    rim = basket_front(ctx, 560, 1320, 130, 60)
    produce_items(ctx, RNG(55), 560, rim + 6, 120, 40, "lemon", n=30, r=11)
    seated(ctx, 600, 1300, 0.82, u, False, SHIRTS[1], LUNGIS[1], gest=1.0, ph0=0.4, both=True)
    basket_front(ctx, 600 - 70, 1340, 120, 55)
    # resting under the tree
    seated(ctx, 720, 1560, 1.05, u, True, SAREES[0], BLOUSES[0], gest=0.15, ph0=1.1)
    rim = basket_front(ctx, 850, 1600, 150, 70)
    produce_items(ctx, RNG(56), 850, rim + 8, 140, 50, "greens", n=40, r=14)
    seated(ctx, 990, 1520, 1.0, u, False, SHIRTS[2], LUNGIS[0], gest=0.1, ph0=2.0)
    # woman walking along the bank with a basket
    t = u / d
    walker_side(ctx, -60 + t * 520, 1232, 0.6, u, True, SAREES[4], BLOUSES[3], 1, "basket", ph0=3.3)
    # canopy overhead + dappled light
    paint(ctx, cached("cn5", canopy5))
    for i in range(22):
        r2 = RNG(500 + i)
        x = r2.uniform(500, 1080) + math.sin(u * 0.9 + i) * 8
        y = r2.uniform(1460, 1760)
        ell(ctx, x, y, r2.uniform(16, 36), r2.uniform(5, 10))
        src(ctx, c("FFF0C0"), 0.22)
        ctx.fill()
    birds(ctx, u, 3, 300, 420, s=0.8)
    ctx.restore()
    label(ov, "శబరి నది", 300, 860, u, V(0.6), V(5.0))


SHOTS = [shot1, shotR, shot2, shot3, shot4, shot5, shot6]
XF = 0.2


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
            Image.fromarray((R.frame(float(tt)) * 255).astype(np.uint8)).save(f"/tmp/claude-0/s/343804824573/scratchpad/c_{tt}.png")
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
    write_srt(f"{ROOT}/Chinturu_Santha_Telugu.srt")
    print("done")
