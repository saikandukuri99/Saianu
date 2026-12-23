"""Bamboo: from the forest to handcrafts - storybook cartoon reel, 9:16 (pycairo).
usage:  python3 bamboo.py still t1 t2 ...    |    python3 bamboo.py <workers>"""
import math
import os
import subprocess
import sys
from multiprocessing import Process

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from toon import *  # noqa: E402,F403
import toon as T  # noqa: E402

ROOT = "/home/user/Saianu/bamboo_reel"
AUD = f"{ROOT}/audio"
FONTS = "/home/user/Saianu/maredumilli_reel/fonts"
F_SUB = f"{FONTS}/NotoSansTelugu%5Bwdth,wght%5D.ttf"
F_HEAD = f"{FONTS}/Ramabhadra-Regular.ttf"
W, H, FPS = 1080, 1920, 30
NV = 6


def _dur(k):
    p = f"{AUD}/b{k}.mp3"
    if os.path.exists(p):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                           capture_output=True, text=True)
        return float(r.stdout.strip())
    return [12.5, 12.1, 10.0, 16.0, 14.0, 15.0][k - 1]


VO_LEN = [_dur(k) for k in range(1, NV + 1)]
LEAD, TAIL, END_HOLD = 0.35, 0.45, 2.4
SCENES = []
_t = 0.0
for _k, _d in enumerate(VO_LEN):
    _e = _t + LEAD + _d + TAIL + (END_HOLD if _k == NV - 1 else 0)
    SCENES.append((_k, _t, _e))
    _t = _e
TOTAL = _t
VO_AT = [s[1] + LEAD for s in SCENES]


def _words(k):
    p = f"{AUD}/words_b{k}.txt"
    if not os.path.exists(p):
        return []
    out = []
    for tok in open(p).read().split():
        w, t = tok.rsplit("|", 1)
        out.append((w, float(t)))
    return out


def _subs():
    subs = []
    for k in range(NV):
        ws = _words(k + 1)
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


def talking(t):
    """approximate mouth openness while the narrator speaks (scenes 1 and 6)"""
    for k in (0, NV - 1):
        ws = _words(k + 1)
        for (w, a), (_, b) in zip(ws[:-1], ws[1:]):
            if VO_AT[k] + a <= t < VO_AT[k] + b - 0.05:
                return 0.25 + 0.75 * abs(math.sin((t - VO_AT[k] - a) * 13.0))
    return 0.0


def prog(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a))) if b > a else float(t >= a)


def eio(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def eout(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def pop(x):
    """overshoot 0->1"""
    x = min(1.0, max(0.0, x))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x < 1 else 1.0


def back_out(x):
    x = min(1.0, max(0.0, x))
    c1 = 1.9
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


# ================================================================== text sprites
_FC = {}


def font(path, size):
    k = (path, size)
    if k not in _FC:
        f = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
        try:
            f.set_variation_by_axes([100, 700])
        except Exception:
            pass
        _FC[k] = f
    return _FC[k]


_SP = {}


def sprite_text(text, size=56, fill=(255, 255, 255), stroke=(59, 36, 24), sw=7, fpath=F_HEAD):
    k = ("t", text, size, fill, stroke, sw, fpath)
    if k in _SP:
        return _SP[k]
    f = font(fpath, size)
    d = ImageDraw.Draw(Image.new("L", (8, 8)))
    b = d.textbbox((0, 0), text, font=f, stroke_width=sw)
    im = Image.new("RGBA", (b[2] - b[0] + 20, b[3] - b[1] + 24), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.text((10 - b[0], 12 - b[1] + 5), text, font=f, fill=(0, 0, 0, 90), stroke_width=sw, stroke_fill=(0, 0, 0, 90))
    dr.text((10 - b[0], 12 - b[1]), text, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=stroke + (255,))
    _SP[k] = im
    return im


def sprite_pill(text, size=40, bg=(233, 185, 73), fg=(59, 36, 24), dot=(226, 51, 142)):
    k = ("p", text, size, bg, fg, dot)
    if k in _SP:
        return _SP[k]
    f = font(F_SUB, size)
    d = ImageDraw.Draw(Image.new("L", (8, 8)))
    b = d.textbbox((0, 0), text, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    pw, ph = 30, 16
    dr_ = 11 if dot else 0
    w, h = tw + 2 * pw + (2 * dr_ + 14 if dot else 0), th + 2 * ph
    im = Image.new("RGBA", (w + 12, h + 16), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.rounded_rectangle((6, 12, w + 6, h + 12), h // 2, fill=(0, 0, 0, 70))
    g.rounded_rectangle((6, 6, w + 6, h + 6), h // 2, fill=bg + (255,), outline=(59, 36, 24, 255), width=4)
    x = 6 + pw
    if dot:
        cy = 6 + h // 2
        g.ellipse((x, cy - dr_, x + 2 * dr_, cy + dr_), fill=dot + (255,), outline=(59, 36, 24, 255), width=3)
        x += 2 * dr_ + 14
    g.text((x - b[0], 6 + ph - b[1]), text, font=f, fill=fg + (255,))
    _SP[k] = im
    return im


def sprite_sub(text):
    k = ("s", text)
    if k in _SP:
        return _SP[k]
    f = font(F_SUB, 50)
    d = ImageDraw.Draw(Image.new("L", (8, 8)))
    b = d.textbbox((0, 0), text, font=f, stroke_width=0)
    tw, th = b[2] - b[0], b[3] - b[1]
    pw, ph = 30, 18
    w, h = tw + 2 * pw, th + 2 * ph
    im = Image.new("RGBA", (w + 12, h + 16), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.rounded_rectangle((6, 6, w + 6, h + 6), 26, fill=(255, 251, 238, 238), outline=(59, 36, 24, 255), width=4)
    g.text((6 + pw - b[0], 6 + ph - b[1]), text, font=f, fill=(59, 36, 24, 255))
    if im.width > 1020:
        im = im.resize((1020, int(im.height * 1020 / im.width)), Image.LANCZOS)
    _SP[k] = im
    return im


def overlay(a, spr, cx, cy, op=1.0, sc=1.0, rot=0.0):
    if op <= 0.003 or sc <= 0.01:
        return a
    im = spr
    if abs(sc - 1) > 0.005 or abs(rot) > 0.001:
        im = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BICUBIC)
        if abs(rot) > 0.001:
            im = im.rotate(math.degrees(rot), Image.BICUBIC, expand=True)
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


def chip(ov, text, x, y, lt, t0, t1=99.0, **kw):
    if lt < t0 or lt > t1 + 0.35:
        return
    p = prog(lt, t0, t0 + 0.45)
    op = min(1.0, p * 3) * (1 - prog(lt, t1, t1 + 0.35))
    ov.append((sprite_pill(text, **kw), x, y, op, back_out(p)))


# ================================================================== shared scenery
def sky(ctx, top=SKY_T, bot=SKY_B, y1=1100):
    g = cairo.LinearGradient(0, 0, 0, y1)
    g.add_color_stop_rgb(0, *top)
    g.add_color_stop_rgb(1, *bot)
    ctx.set_source(g)
    ctx.paint()


def sun(ctx, x, y, r, u, col=SUN, rays=True):
    if rays:
        for k in range(14):
            a = k * 2 * PI / 14 + u * 0.15
            ctx.move_to(x + math.cos(a) * r * 1.25, y + math.sin(a) * r * 1.25)
            ctx.line_to(x + math.cos(a + 0.09) * r * 1.85, y + math.sin(a + 0.09) * r * 1.85)
            ctx.line_to(x + math.cos(a - 0.09) * r * 1.85, y + math.sin(a - 0.09) * r * 1.85)
            ctx.close_path()
            src(ctx, col, 0.55)
            ctx.fill()
    g = cairo.RadialGradient(x, y, r * 0.5, x, y, r * 2.6)
    g.add_color_stop_rgba(0, *col, 0.45)
    g.add_color_stop_rgba(1, *col, 0)
    ctx.set_source(g)
    ctx.arc(x, y, r * 2.6, 0, 2 * PI)
    ctx.fill()
    ctx.arc(x, y, r, 0, 2 * PI)
    fo(ctx, col, 4, ink=c("E8A23A"))


def ridge_pts(x0, x1, y0, amp, seed, n=9):
    r = np.random.default_rng(seed)
    xs = np.linspace(x0, x1, n)
    ys = y0 + r.uniform(-amp, amp, n)
    return list(zip(xs, ys))


def round_hills(ctx, y0, amp, seed, col, lw=4, n=6, x0=-200, x1=1300):
    pts = ridge_pts(x0, x1, y0, amp, seed, n)
    ctx.move_to(x0, 2400)
    ctx.line_to(*pts[0])
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        mx = (ax + bx) / 2
        ctx.curve_to(mx, ay, mx, by, bx, by)
    ctx.line_to(x1, 2400)
    ctx.close_path()
    fo(ctx, col, lw)
    # soft highlight band
    ctx.save()
    ctx.move_to(x0, 2400)
    ctx.line_to(*pts[0])
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        mx = (ax + bx) / 2
        ctx.curve_to(mx, ay, mx, by, bx, by)
    ctx.line_to(x1, 2400)
    ctx.close_path()
    ctx.clip()
    for (ax, ay) in pts:
        ell(ctx, ax - 30, ay + 60, 160, 50)
        src(ctx, light(col, 0.18), 0.6)
        ctx.fill()
    ctx.restore()


def round_tree(ctx, x, y, r, u, seed=0, col=LEAF, trunk=c("8A5A2B"), lw=3.5):
    sw = math.sin(u * 1.2 + seed) * 3
    stroke_line(ctx, [(x, y), (x + sw * 0.3, y - r * 1.2)], r * 0.28, trunk, lw)
    pts = [(-0.7, -1.2, 0.62), (0.0, -1.55, 0.7), (0.7, -1.2, 0.6), (-0.35, -1.85, 0.55), (0.4, -1.9, 0.5)]
    for pass_ in (0, 1):
        for (px, py, rr_) in pts:
            ctx.arc(x + px * r + sw, y + py * r, rr_ * r + (lw if pass_ == 0 else 0), 0, 2 * PI)
            src(ctx, INK if pass_ == 0 else col)
            ctx.fill()
    for (px, py, rr_) in pts[:3]:
        ell(ctx, x + px * r + sw - rr_ * r * 0.25, y + py * r - rr_ * r * 0.3, rr_ * r * 0.45, rr_ * r * 0.3)
        src(ctx, light(col, 0.3), 0.7)
        ctx.fill()


def butterfly(ctx, x, y, s, u, col):
    f = abs(math.sin(u * 14)) * 0.8 + 0.2
    for sx in (-1, 1):
        ell(ctx, x + sx * 12 * s * f, y - 4 * s, 12 * s * f, 10 * s)
        fo(ctx, col, 2)
        ell(ctx, x + sx * 9 * s * f, y + 8 * s, 8 * s * f, 7 * s)
        fo(ctx, light(col, 0.3), 2)
    ell(ctx, x, y, 2.5 * s, 10 * s)
    src(ctx, INK)
    ctx.fill()


def grass_tufts(ctx, rng_seed, y0, y1, n, col=EMERALD_D, lw=2.5):
    r = np.random.default_rng(rng_seed)
    for _ in range(n):
        x, y = r.uniform(-20, W + 20), r.uniform(y0, y1)
        s = 0.6 + (y - y0) / max(1, y1 - y0) * 0.9
        for k in range(3):
            a = -PI / 2 + (k - 1) * 0.35
            ctx.move_to(x - 4 * s + k * 4 * s, y)
            ctx.curve_to(x + math.cos(a) * 10 * s, y + math.sin(a) * 14 * s, x + math.cos(a) * 16 * s, y + math.sin(a) * 24 * s,
                         x + math.cos(a) * 18 * s, y + math.sin(a) * 30 * s)
            src(ctx, col)
            ctx.set_line_width(lw * s)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()


def hut(ctx, x, y, w, h, wall=TERRA_L, roof=c("C99A4A"), lw=4, door=True, fence_front=False):
    """cartoon village hut with thatched roof, base at y"""
    rr(ctx, x - w / 2, y - h, w, h, 8)
    fo(ctx, wall, lw)
    # white wall band (traditional)
    rr(ctx, x - w / 2, y - h * 0.22, w, h * 0.22, 6)
    fo(ctx, c("FFF4E0"), lw * 0.7)
    for k in range(int(w / 40)):
        ctx.arc(x - w / 2 + 20 + k * 40, y - h * 0.11, 6, 0, 2 * PI)
        src(ctx, TERRA)
        ctx.fill()
    if door:
        rr(ctx, x - w * 0.12, y - h * 0.68, w * 0.24, h * 0.68, 10)
        fo(ctx, c("7A4A2A"), lw)
    rr(ctx, x + w * 0.2, y - h * 0.72, w * 0.18, h * 0.22, 4)
    fo(ctx, c("3B6E8F"), lw * 0.8)
    # roof
    ctx.move_to(x - w * 0.68, y - h + 14)
    ctx.curve_to(x - w * 0.3, y - h - h * 0.75, x + w * 0.3, y - h - h * 0.75, x + w * 0.68, y - h + 14)
    ctx.close_path()
    fo(ctx, roof, lw)
    for k in range(9):
        xx = x - w * 0.6 + k * w * 0.15
        ctx.move_to(xx, y - h + 10)
        ctx.line_to(x + (xx - x) * 0.35, y - h - h * 0.5)
        src(ctx, dark(roof, 0.25))
        ctx.set_line_width(2.5)
        ctx.stroke()


def potted_plant(ctx, x, y, s, col=LEAF, pot=TERRA, lw=3):
    for k in range(5):
        a = -PI / 2 + (k - 2) * 0.45
        ex, ey = x + math.cos(a) * 60 * s, y - 50 * s + math.sin(a) * 60 * s
        ctx.move_to(x, y - 40 * s)
        ctx.curve_to(x + math.cos(a + 0.4) * 40 * s, y - 40 * s + math.sin(a + 0.4) * 40 * s, ex, ey, ex, ey)
        ctx.curve_to(ex, ey, x + math.cos(a - 0.4) * 40 * s, y - 40 * s + math.sin(a - 0.4) * 40 * s, x, y - 40 * s)
        fo(ctx, col if k % 2 else light(col, 0.15), lw)
    poly(ctx, [(x - 32 * s, y - 46 * s), (x + 32 * s, y - 46 * s), (x + 24 * s, y), (x - 24 * s, y)])
    fo(ctx, pot, lw)
    rr(ctx, x - 36 * s, y - 52 * s, 72 * s, 12 * s, 4)
    fo(ctx, dark(pot, 0.1), lw)


def chicken(ctx, x, y, s, u, d=1):
    peck = max(0.0, math.sin(u * 3.0)) ** 4
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(d * s, s)
    stroke_line(ctx, [(-6, -10), (-6, 0)], 3, c("E89A2A"), 2)
    stroke_line(ctx, [(6, -10), (6, 0)], 3, c("E89A2A"), 2)
    ell(ctx, 0, -28, 26, 20)
    fo(ctx, WHITE, 3)
    poly(ctx, [(-22, -34), (-38, -50), (-30, -26)])
    fo(ctx, c("F2F2EE"), 3)
    hx, hy = 22 + peck * 10, -46 + peck * 30
    ctx.arc(hx, hy, 11, 0, 2 * PI)
    fo(ctx, WHITE, 3)
    poly(ctx, [(hx + 9, hy - 2), (hx + 20, hy + 2), (hx + 9, hy + 5)])
    fo(ctx, c("F2B22A"), 2)
    ctx.arc(hx - 2, hy - 13, 5, 0, 2 * PI)
    fo(ctx, c("E23B3B"), 2)
    ctx.arc(hx + 3, hy - 2, 2, 0, 2 * PI)
    src(ctx, INK)
    ctx.fill()
    ctx.restore()


def bunting(ctx, x0, x1, y, sag, u, cols=(MAGENTA, CRAFTGREEN, SUN, c("1E88E5"), TERRA)):
    n = int((x1 - x0) / 60)
    pts = []
    for k in range(n + 1):
        t = k / n
        pts.append((x0 + (x1 - x0) * t, y + sag * 4 * t * (1 - t)))
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    src(ctx, INK)
    ctx.set_line_width(3)
    ctx.stroke()
    for k in range(n):
        (ax, ay), (bx, by) = pts[k], pts[k + 1]
        fl = math.sin(u * 3 + k) * 4
        poly(ctx, [(ax + 4, ay), (bx - 4, by), ((ax + bx) / 2 + fl, (ay + by) / 2 + 42)])
        fo(ctx, cols[k % len(cols)], 2.5)


def bundle(ctx, pts_a, pts_b, n=6, w=16, col=GREENBAM, lw=3, rope=TERRA):
    """bundle of n poles between two endpoints (a and b), slightly fanned"""
    (ax, ay), (bx, by) = pts_a, pts_b
    L = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / L, (bx - ax) / L
    for k in range(n):
        o = (k - (n - 1) / 2) * w * 0.62
        pole(ctx, ax + nx * o, ay + ny * o, bx + nx * o * 1.15, by + ny * o * 1.15, w, col if k % 2 else light(col, 0.08), lw)
    for t in (0.2, 0.8):
        cx, cy = ax + (bx - ax) * t, ay + (by - ay) * t
        r = n * w * 0.36
        ctx.move_to(cx + nx * r, cy + ny * r)
        ctx.line_to(cx - nx * r, cy - ny * r)
        src(ctx, INK)
        ctx.set_line_width(10)
        ctx.stroke()
        ctx.move_to(cx + nx * r, cy + ny * r)
        ctx.line_to(cx - nx * r, cy - ny * r)
        src(ctx, rope)
        ctx.set_line_width(6)
        ctx.stroke()


# ------------------------------------------------------------------ cached layers
_CACHE = {}


def cached(name, fn, w=W, h=H + 500):
    if name not in _CACHE:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        cx = cairo.Context(s)
        fn(cx)
        s.flush()
        _CACHE[name] = s
    return _CACHE[name]


def blit(ctx, surf, x=0, y=0):
    ctx.set_source_surface(surf, x, y)
    ctx.paint()


def cam(ctx, z, cx, cy):
    ctx.translate(W / 2, H / 2)
    ctx.scale(z, z)
    ctx.translate(-cx, -cy)


# ================================================================== scene 1: hook - forest to village
NARR = Person(fem=False, top=c("F2C230"), bottom=c("1E9E4A"), towel=TERRA, seed=2)


def bg1(ctx):
    sky(ctx, c("4FC3F7"), c("D6F5FF"), 1150)
    round_hills(ctx, 760, 70, 3, c("7FD6A6"), n=7)
    round_hills(ctx, 880, 80, 5, EMERALD_L, n=6)
    round_hills(ctx, 1000, 60, 7, EMERALD, n=6)


def s1(ctx, lt, d, ov):
    u = lt
    z = 1.0 + 0.06 * eio(lt / d)
    ctx.save()
    cam(ctx, z, W / 2, 1000)
    blit(ctx, cached("bg1", bg1))
    sun(ctx, 820, 330, 70, u)
    for i, (x, y, s_) in enumerate([(220, 200, 1.1), (640, 140, 0.8), (980, 470, 0.9)]):
        cloud(ctx, x + (u * 6 + i * 70) % 260 - 60, y, s_)
    # far bamboo groves on the hills
    for i, x in enumerate((90, 330, 560, 760, 990)):
        bamboo_clump(ctx, x, 1010 + (i % 2) * 20, 330, u, seed=10 + i, n=5, w=9, lw=2.2, sway=0.6)
    # ground
    ctx.rectangle(-100, 1120, W + 200, 1500)
    src(ctx, c("8BD15A"))
    ctx.fill()
    round_hills(ctx, 1150, 30, 11, c("8BD15A"), n=7)
    # big bamboo on both sides
    bamboo_clump(ctx, -40, 1560, 1000, u, seed=1, n=5, w=26, lw=3.5)
    bamboo_clump(ctx, 1120, 1580, 960, u, seed=2, n=5, w=28, lw=3.5)
    # flowers
    r = np.random.default_rng(4)
    for k in range(26):
        x, y = r.uniform(30, 1050), r.uniform(1180, 1520)
        flower(ctx, x, y, 7 + (y - 1180) * 0.02, [MAGENTA, SUN, c("FF7043"), WHITE][k % 4], 1.8)
    # narrator path + narrator
    ell(ctx, 540, 1620, 380, 64)
    src(ctx, c("D7B37A"))
    ctx.fill()
    pose = "wave" if lt < 2.6 else "show"
    NARR.draw(ctx, 540, 1620, 1.9, d=1, u=u, pose=pose, face=1.0, talk=talking(SCENES[0][1] + lt), lw=4)
    for i in range(3):
        bx = 300 + 500 * ((u * 0.08 + i * 0.33) % 1.0)
        by = 1250 + 70 * math.sin(u * 1.5 + i * 2)
        butterfly(ctx, bx, by, 1.0, u + i, [MAGENTA, c("FF9800"), c("29B6F6")][i])
    ctx.restore()
    # title card
    if lt < 4.5:
        p = prog(lt, 0.2, 0.75)
        op = min(1, p * 3) * (1 - prog(lt, 4.0, 4.5))
        ov.append((sprite_text("వెదురు", 150, (248, 222, 140)), W / 2, 300, op, back_out(p)))
        p2 = prog(lt, 0.6, 1.1)
        ov.append((sprite_text("అడవి నుండి అల్లిక దాకా", 70, (255, 255, 255)), W / 2, 440, min(1, p2 * 3) * (1 - prog(lt, 4.0, 4.5)), back_out(p2)))
    chip(ov, "ఏజెన్సీ అడవి", 300, 200, lt, 5.0, d - 0.8)


# ================================================================== scene 2: harvesting + carrying down the trail
CUTTER = Person(fem=False, top=None, bottom=c("2E5FA8"), towel=c("F7F3E8"), bare=True, seed=4)
CARRY1 = Person(fem=False, top=c("3FA9F5"), bottom=c("F7F3E8"), towel=TERRA, seed=5)
CARRY2 = Person(fem=False, top=c("FF8A3D"), bottom=c("1E9E4A"), towel=c("F2C230"), seed=6)
CUT_T = 5.6  # local time when the chopping part ends (VO says "నరుకుతారు")


def bg2a(ctx):
    sky(ctx, c("56C7EF"), c("C7F2DC"), 1200)
    round_hills(ctx, 820, 60, 21, c("6BCB97"), n=7)
    for i, x in enumerate(np.linspace(-40, 1120, 9)):
        bamboo_clump(ctx, x, 1180, 700, 0.0, seed=40 + i, n=5, w=14, lw=2.6, sway=0, col=c("57B04A"), leaf=c("3FA34A"))
    ctx.rectangle(-100, 1170, W + 200, 1400)
    src(ctx, c("6CBF4A"))
    ctx.fill()
    round_hills(ctx, 1200, 25, 23, c("6CBF4A"), n=8)


def s2(ctx, lt, d, ov):
    u = lt
    if lt < CUT_T:
        z = 1.0 + 0.05 * eio(lt / CUT_T)
        ctx.save()
        cam(ctx, z, W / 2, 1100)
        blit(ctx, cached("bg2a", bg2a))
        bamboo_clump(ctx, 120, 1480, 1300, u, seed=50, n=5, w=26, lw=3.5)
        bamboo_clump(ctx, 1010, 1500, 1350, u, seed=51, n=5, w=26, lw=3.5)
        # the culm being cut: shakes, then tilts and falls
        fall = eio(prog(lt, 3.9, 5.4)) * 1.25
        shake = math.sin(lt * 40) * 2.5 * (1 - prog(lt, 3.6, 3.9)) * (lt > 0.6)
        bx, by = 585, 1560
        ctx.save()
        ctx.translate(bx, by)
        ctx.rotate(fall + shake * 0.004)
        for k in range(7):
            pole(ctx, 0, -k * 160, 0, -(k + 1) * 160, 30 - k * 2, GREENBAM, 3.5, nodes=False)
            stroke_line(ctx, [(-18, -(k + 1) * 160), (18, -(k + 1) * 160)], 4, GREENBAM_D, 1)
            if k >= 3:
                leaf_spray(ctx, 0, -(k + 1) * 160, -PI / 2 + (1 if k % 2 else -1) * 1.0, 150, LEAF, 2.5, 4)
        ctx.restore()
        # stump + chips flying on each hit
        rr(ctx, bx - 18, by - 30, 36, 34, 4)
        fo(ctx, GREENBAM, 3)
        ell(ctx, bx, by - 30, 18, 6)
        fo(ctx, BAMBOO_L, 2.5)
        k = 0.5 - 0.5 * math.cos(u * 2 * PI * 0.9 + CUTTER.seed)
        hit = (k ** 2.2) > 0.92
        if hit and lt < 3.9:
            r = np.random.default_rng(int(lt * 10))
            for _ in range(6):
                ex, ey = bx + r.uniform(-40, 50), by - 40 - r.uniform(0, 60)
                rr(ctx, ex, ey, 12, 6, 2)
                fo(ctx, BAMBOO_L, 2)
        hands = CUTTER.draw(ctx, 470, 1600, 1.45, d=1, u=u, pose="chop" if lt < 4.0 else "stand", face=0.45, lw=4)
        # machete in the front hand
        hx, hy = ctx.device_to_user(*hands["F"])
        ang = 2.7 - 1.9 * (k ** 2.2) if lt < 4.0 else 0.4
        ex, ey = hx + math.sin(ang + 0.9) * 110, hy + math.cos(ang + 0.9) * 110
        stroke_line(ctx, [(hx, hy), (hx + (ex - hx) * 0.28, hy + (ey - hy) * 0.28)], 14, c("7A4A2A"), 3)
        stroke_line(ctx, [(hx + (ex - hx) * 0.28, hy + (ey - hy) * 0.28), (ex, ey)], 18, c("C9D3DA"), 3,
                    cap=cairo.LINE_CAP_ROUND)
        # falling leaves
        r = np.random.default_rng(3)
        for i in range(14):
            fx = r.uniform(100, 1000) + math.sin(u * 1.3 + i) * 40
            fy = (r.uniform(0, 1500) + u * 120 * r.uniform(0.6, 1.2)) % 1500 + 200
            ctx.save()
            ctx.translate(fx, fy)
            ctx.rotate(u * 2 + i)
            ell(ctx, 0, 0, 16, 6)
            fo(ctx, [LEAF, LEAF_L, c("C6E26A")][i % 3], 2)
            ctx.restore()
        ctx.restore()
        chip(ov, "జాగ్రత్తగా నరకడం", W / 2, 200, lt, 0.5, CUT_T - 0.6)
    else:
        s2b(ctx, lt - CUT_T, d - CUT_T, ov, u)


def trail_y(x):
    return 1180 + 0.42 * (x - 0) + 60 * math.sin(x / 260)


def bg2b(ctx):
    W2 = 2200
    sky(ctx, c("56C7EF"), c("E2F7FF"), 1000)
    round_hills(ctx, 620, 90, 31, c("8ED9B0"), n=10, x0=-200, x1=W2 + 200)
    round_hills(ctx, 820, 110, 33, EMERALD_L, n=10, x0=-200, x1=W2 + 200)
    for i, x in enumerate(np.linspace(0, W2, 12)):
        bamboo_clump(ctx, x, 980 + (i % 3) * 30, 420, 0.0, seed=70 + i, n=4, w=10, lw=2.2, sway=0)
    # slope
    ctx.move_to(-200, 2400)
    ctx.line_to(-200, 900)
    ctx.curve_to(600, 860, 1400, 1300, W2 + 200, 1700)
    ctx.line_to(W2 + 200, 2400)
    ctx.close_path()
    fo(ctx, c("79C850"), 4)
    # winding trail
    xs = np.linspace(-200, W2 + 200, 60)
    for width, col in ((96, INK), (88, c("D9B27A"))):
        ctx.move_to(xs[0], trail_y(xs[0]))
        for x in xs[1:]:
            ctx.line_to(x, trail_y(x))
        src(ctx, col)
        ctx.set_line_width(width)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    r = np.random.default_rng(9)
    for k in range(40):
        x = r.uniform(0, W2)
        y = trail_y(x) + r.uniform(-20, 20)
        ell(ctx, x, y, r.uniform(4, 9), 3)
        src(ctx, c("B88C55"))
        ctx.fill()
    for k in range(30):
        x = r.uniform(0, W2)
        y = trail_y(x) + r.choice([-1, 1]) * r.uniform(70, 300)
        flower(ctx, x, y, 7, [MAGENTA, SUN, WHITE][k % 3], 1.6)
    for k, x in enumerate(np.linspace(80, W2 - 80, 7)):
        round_tree(ctx, x + 60, trail_y(x) + 260 + (k % 2) * 60, 90, 0.0, seed=k, col=[LEAF, c("3FA34A"), EMERALD_L][k % 3])


def s2b(ctx, lt, d, ov, u):
    # carriers walk down the trail left -> right, camera follows
    W2 = 2200
    walk_x = 380 + lt * 92
    camx = min(max(walk_x + 60, W / 2), W2 - W / 2)
    ctx.save()
    ctx.translate(-camx + W / 2, -(trail_y(camx) - 1180) * 0.85)
    blit(ctx, cached("bg2b", bg2b, W2, H + 700))
    x2, x1 = walk_x, walk_x + 330
    y2, y1 = trail_y(x2) + 6, trail_y(x1) + 6
    s = 1.3
    # bundle rests on both front shoulders
    shoulder = lambda x, y: (x + 14 * s, y - (116 + 104 - 14) * s)  # noqa: E731
    a = shoulder(x2, y2)
    b = shoulder(x1, y1)
    ext = 140
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    bundle(ctx, (a[0] - ux * ext, a[1] - uy * ext - 18), (b[0] + ux * ext, b[1] + uy * ext - 18), n=4, w=17)
    CARRY2.draw(ctx, x2, y2, s, d=1, u=u + 0.25, pose="carry", face=0.55, lw=4)
    CARRY1.draw(ctx, x1, y1, s, d=1, u=u, pose="carry", face=0.55, lw=4)
    ctx.restore()
    chip(ov, "భుజాలపై మోసుకుంటూ", W / 2, 200, lt, 0.6, d - 0.6)


# ================================================================== scene 3: splitting into strips
SPLITTER = Person(fem=False, top=c("F7F3E8"), bottom=c("8E44AD"), towel=c("E2338E"), seed=7)
HELPER3 = Person(fem=True, top=c("1E9E4A"), bottom=c("F28C28"), seed=8)


def bg3(ctx):
    sky(ctx, c("63CDF2"), c("FFF3D6"), 900)
    round_hills(ctx, 560, 50, 41, EMERALD_L, n=6)
    round_tree(ctx, 120, 760, 120, 0.0, seed=2)
    round_tree(ctx, 990, 740, 110, 0.0, seed=3, col=c("3FA34A"))
    # hut wall behind
    hut(ctx, 560, 1020, 760, 360, lw=5)
    # courtyard floor
    ctx.rectangle(-50, 1010, W + 100, 1500)
    src(ctx, c("E8C592"))
    ctx.fill()
    ctx.move_to(-50, 1010)
    ctx.line_to(W + 50, 1010)
    src(ctx, INK)
    ctx.set_line_width(5)
    ctx.stroke()
    r = np.random.default_rng(5)
    for k in range(60):
        ell(ctx, r.uniform(0, W), r.uniform(1040, 1900), r.uniform(6, 14), 3)
        src(ctx, c("D4A970"))
        ctx.fill()
    # woven mat
    ctx.save()
    poly(ctx, [(160, 1420), (920, 1420), (1020, 1720), (60, 1720)])
    path = ctx.copy_path()
    src(ctx, BAMBOO_L)
    ctx.fill()
    ctx.append_path(path)
    ctx.clip()
    for i in range(-10, 40):
        for j in range(0, 12):
            if (i + j) % 2:
                rr(ctx, 40 + i * 30 + j * 6, 1420 + j * 26, 28, 24, 3)
                src(ctx, BAMBOO if (i // 3) % 2 else c("D9A53C"))
                ctx.fill()
    ctx.restore()
    ctx.append_path(path)
    src(ctx, INK)
    ctx.set_line_width(5)
    ctx.stroke()
    # stack of cut equal-length poles at the right
    for k in range(6):
        pole(ctx, 700 + (k % 3) * 10, 1260 - k * 26, 1050, 1250 - k * 26, 26, GREENBAM if k % 2 else light(GREENBAM, 0.1), 3.5)


def s3(ctx, lt, d, ov):
    u = lt
    z = 1.0 + 0.07 * eio(lt / d)
    ctx.save()
    cam(ctx, z, W / 2, 1250)
    blit(ctx, cached("bg3", bg3))
    sun(ctx, 860, 250, 60, u)
    # splitter: culm across the lap, knife moving along it, strip peeling off
    hands = SPLITTER.draw(ctx, 360, 1640, 1.35, d=1, u=u, pose="split", face=0.6, lw=4)
    hx, hy = ctx.device_to_user(*hands["F"])
    bx, by = ctx.device_to_user(*hands["B"])
    pole(ctx, bx - 120, by + 40, bx + 360, by - 60, 28, GREENBAM, 3.5)
    # the knife
    stroke_line(ctx, [(hx - 10, hy + 8), (hx + 34, hy - 12)], 13, c("7A4A2A"), 3)
    poly(ctx, [(hx + 30, hy - 20), (hx + 100, hy - 44), (hx + 106, hy - 30), (hx + 36, hy - 4)])
    fo(ctx, c("C9D3DA"), 3)
    # peeling strip, grows, then is added to the pile
    cyc = (lt * 0.55) % 1.0
    n_done = int(lt * 0.55)
    L = 340 * eio(min(1, cyc * 1.25))
    sx, sy = bx + 20, by + 20
    ctx.move_to(sx, sy)
    ctx.curve_to(sx + L * 0.4, sy - 10 - L * 0.15, sx + L * 0.7, sy - L * 0.35, sx + L, sy - L * 0.25 + 30 * math.sin(lt * 3))
    for width, col in ((14, INK), (9, BAMBOO_L)):
        ctx.save()
        src(ctx, col)
        ctx.set_line_width(width)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke_preserve()
        ctx.restore()
    ctx.new_path()
    # pile of strips (grows)
    for k in range(min(14, 4 + n_done * 2)):
        yy = 1700 - k * 9
        ctx.move_to(560, yy)
        ctx.curve_to(700, yy - 18, 860, yy - 10, 980, yy - 6 + (k % 3) * 4)
        for width, col in ((12, INK), (7, BAMBOO_L if k % 2 else BAMBOO)):
            ctx.save()
            src(ctx, col)
            ctx.set_line_width(width)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke_preserve()
            ctx.restore()
        ctx.new_path()
    # helper woman tying strips into a coil
    HELPER3.draw(ctx, 820, 1810, 1.05, d=-1, u=u, pose="weave", face=0.7, lw=3.5)
    chicken(ctx, 180 + 80 * math.sin(u * 0.4), 1860, 1.1, u, d=1 if math.cos(u * 0.4) > 0 else -1)
    ctx.restore()
    chip(ov, "సన్నని చీలికలు • పట్టీలు", W / 2, 200, lt, 0.5, d - 0.6)
    if lt > d * 0.55:
        chip(ov, "ఓపిక + నైపుణ్యం", W / 2, 300, lt, d * 0.62, d - 0.6, bg=(226, 51, 142), fg=(255, 255, 255), dot=(242, 194, 48))


# ================================================================== scene 4: thadikalu + fencing
WEAVER_A = Person(fem=True, top=c("7B4FC9"), bottom=c("2CA58D"), seed=9)
WEAVER_B = Person(fem=False, top=c("E84A3C"), bottom=c("F7F3E8"), towel=c("1E88E5"), seed=10)
FIXER = Person(fem=False, top=c("F2C230"), bottom=c("2E5FA8"), towel=TERRA, seed=11)
PART4 = 0.25


def bg4a(ctx):
    sky(ctx, c("59C6F0"), c("E9FBFF"), 900)
    round_hills(ctx, 620, 60, 51, c("86D7A8"), n=6)
    round_tree(ctx, 160, 860, 140, 0.0, seed=5)
    round_tree(ctx, 940, 850, 130, 0.0, seed=6, col=c("3FA34A"))
    ctx.rectangle(-50, 900, W + 100, 1600)
    src(ctx, c("A5D86A"))
    ctx.fill()
    round_hills(ctx, 930, 20, 53, c("A5D86A"), n=7)
    grass_tufts(ctx, 3, 950, 1900, 70)


def s4(ctx, lt, d, ov):
    u = lt
    T1 = d * PART4
    if lt < T1:
        z = 1.02 + 0.05 * eio(lt / T1)
        ctx.save()
        cam(ctx, z, W / 2, 1150)
        blit(ctx, cached("bg4a", bg4a))
        sun(ctx, 870, 260, 60, u)
        # big thadika panel on the ground, weave grows
        p = 0.25 + 0.75 * eio(lt / T1)
        ctx.save()
        ctx.translate(540, 1500)
        ctx.scale(1.0, 0.62)
        ctx.translate(-540, -1500)
        lattice(ctx, 120, 1180, 840, 560, prog=p, cell=52, frame=False, posts=False)
        ctx.restore()
        # bundle of strips waiting
        for k in range(8):
            yy = 1130 - k * 8
            ctx.move_to(300, yy)
            ctx.curve_to(450, yy - 12, 650, yy - 8, 780, yy - 4)
            for width, col in ((12, INK), (7, BAMBOO_L if k % 2 else BAMBOO)):
                ctx.save()
                src(ctx, col)
                ctx.set_line_width(width)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.stroke_preserve()
                ctx.restore()
            ctx.new_path()
        WEAVER_A.draw(ctx, 170, 1760, 1.35, d=1, u=u, pose="weave", face=0.7, lw=4)
        WEAVER_B.draw(ctx, 900, 1770, 1.35, d=-1, u=u + 0.4, pose="weave", face=0.7, lw=4)
        chicken(ctx, 560 + 120 * math.sin(u * 0.45), 1880, 1.1, u, d=1 if math.cos(u * 0.45) > 0 else -1)
        ctx.restore()
        chip(ov, "తడికలు అల్లడం", W / 2, 200, lt, 0.4, T1 - 0.3)
    else:
        l2 = lt - T1
        d2 = d - T1
        W2 = 1700
        camx = W / 2 + (W2 - W) * eio(l2 / d2) * 0.7
        ctx.save()
        ctx.translate(-camx + W / 2, -260)
        ctx.translate(camx, 1500)
        ctx.scale(1.12, 1.12)
        ctx.translate(-camx, -1500)
        blit(ctx, cached("bg4b", bg4b, W2))
        sun(ctx, 1350, 240, 60, u)
        # fence panels around the yard; last one is being fixed
        for i in range(4):
            x = -60 + i * 440
            p = 1.0 if i < 3 else eio(prog(l2, 0.5, d2 * 0.75))
            lattice(ctx, x, 1330, 400, 230, prog=p, cell=46)
        for i, x in enumerate((150, 420, 640, 1050, 1300)):
            potted_plant(ctx, x, 1680 + (i % 2) * 30, 1.0, col=[LEAF, c("3FA34A"), EMERALD_L][i % 3],
                         pot=[TERRA, c("E89A2A"), c("C0392B")][i % 3])
        FIXER.draw(ctx, 1150, 1660, 1.45, d=1, u=u, pose="tie", face=0.5, lw=4)
        chicken(ctx, 760 + 60 * math.sin(u * 0.5), 1760, 1.0, u, d=1)
        ctx.restore()
        chip(ov, "ఇంటి ప్రహరీగా తడికలు", W / 2, 200, l2, 0.3, d2 - 0.5)
        chip(ov, "గాలి • వెలుతురు • రక్షణ", W / 2, 300, l2, d2 * 0.45, d2 - 0.5, bg=(30, 158, 74), fg=(255, 255, 255),
             dot=(242, 194, 48))


def bg4b(ctx):
    W2 = 1700
    sky(ctx, c("59C6F0"), c("E9FBFF"), 900)
    round_hills(ctx, 640, 60, 61, c("86D7A8"), n=9, x1=W2 + 200)
    for x in (140, 1500):
        round_tree(ctx, x, 1000, 150, 0.0, seed=int(x))
    ctx.rectangle(-50, 1000, W2 + 100, 1500)
    src(ctx, c("A5D86A"))
    ctx.fill()
    hut(ctx, 560, 1240, 620, 330, lw=5)
    hut(ctx, 1180, 1220, 520, 300, wall=c("F3C98B"), roof=c("B98A44"), lw=5)
    # yard
    ell(ctx, W2 / 2, 1560, W2 * 0.6, 160)
    src(ctx, c("E3C08A"))
    ctx.fill()
    grass_tufts(ctx, 8, 1600, 1900, 50)


# ================================================================== scene 5: handcrafts showcase
SELLER = Person(fem=True, top=c("F2C230"), bottom=c("E2338E"), seed=12)
BUYER1 = Person(fem=True, top=c("1E88E5"), bottom=c("7B4FC9"), seed=13)
BUYER2 = Person(fem=False, top=c("8BC34A"), bottom=c("F7F3E8"), seed=14, kid=True)


def bg5(ctx):
    sky(ctx, c("FFB74D"), c("FFF1D0"), 900)
    for k in range(8):  # stripes of the stall canopy
        x = -40 + k * 150
        poly(ctx, [(x, 380), (x + 150, 380), (x + 150, 520), (x, 520)])
        fo(ctx, [MAGENTA, c("FFF4E0")][k % 2], 4)
    for k in range(8):
        x = -40 + k * 150
        ctx.move_to(x, 520)
        ctx.curve_to(x + 40, 580, x + 110, 580, x + 150, 520)
        fo(ctx, [MAGENTA, c("FFF4E0")][k % 2], 4)
    for x in (40, 1040):
        pole(ctx, x, 380, x, 1300, 30, BAMBOO_D, 4)
    ctx.rectangle(-50, 1250, W + 100, 1300)
    src(ctx, c("F3D9A6"))
    ctx.fill()
    ctx.move_to(-50, 1250)
    ctx.line_to(W + 50, 1250)
    src(ctx, INK)
    ctx.set_line_width(5)
    ctx.stroke()
    # display table
    rr(ctx, 60, 1180, 960, 70, 12)
    fo(ctx, c("A86B3C"), 5)


def figurine(ctx, x, y, s, kind, u):
    """small bamboo-strip figurines: elephant / peacock / parrot"""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.rotate(math.sin(u * 2 + x) * 0.04)
    if kind == 0:  # elephant
        ell(ctx, 0, -60, 70, 50)
        fo(ctx, BAMBOO, 4)
        ctx.arc(55, -95, 36, 0, 2 * PI)
        fo(ctx, BAMBOO, 4)
        ctx.move_to(80, -90)
        ctx.curve_to(110, -60, 100, -20, 90, -10)
        src(ctx, INK)
        ctx.set_line_width(20)
        ctx.stroke()
        ctx.move_to(80, -90)
        ctx.curve_to(110, -60, 100, -20, 90, -10)
        src(ctx, BAMBOO)
        ctx.set_line_width(13)
        ctx.stroke()
        for lx in (-40, -10, 25, 50):
            rr(ctx, lx - 10, -30, 20, 30, 5)
            fo(ctx, BAMBOO_D, 3)
        ell(ctx, 30, -98, 18, 26)
        fo(ctx, MAGENTA, 3)
        ctx.arc(66, -104, 4, 0, 2 * PI)
        src(ctx, INK)
        ctx.fill()
        for k in range(5):
            rr(ctx, -50 + k * 20, -75, 12, 30, 3)
            src(ctx, CRAFTGREEN if k % 2 else MAGENTA)
            ctx.fill()
    elif kind == 1:  # peacock
        for k in range(9):
            a = -PI / 2 + (k - 4) * 0.28
            ctx.move_to(0, -40)
            ctx.line_to(math.cos(a) * 130, -40 + math.sin(a) * 130)
            src(ctx, INK)
            ctx.set_line_width(9)
            ctx.stroke()
            ctx.move_to(0, -40)
            ctx.line_to(math.cos(a) * 130, -40 + math.sin(a) * 130)
            src(ctx, BAMBOO_L)
            ctx.set_line_width(5)
            ctx.stroke()
            ctx.arc(math.cos(a) * 130, -40 + math.sin(a) * 130, 13, 0, 2 * PI)
            fo(ctx, [CRAFTGREEN, MAGENTA][k % 2], 3)
        ell(ctx, 0, -40, 28, 40)
        fo(ctx, c("1E88E5"), 4)
        ctx.arc(8, -92, 18, 0, 2 * PI)
        fo(ctx, c("1E88E5"), 4)
        poly(ctx, [(24, -94), (42, -88), (24, -84)])
        fo(ctx, SUN, 2)
        rr(ctx, -30, -6, 60, 12, 4)
        fo(ctx, BAMBOO_D, 3)
    ctx.restore()


def s5(ctx, lt, d, ov):
    u = lt
    z = 1.0 + 0.05 * eio(lt / d)
    ctx.save()
    cam(ctx, z, W / 2, 1150)
    blit(ctx, cached("bg5", bg5))
    bunting(ctx, 40, 1040, 600, 60, u)
    # ladder leaning at the left (reference: sturdy bamboo ladder)
    pl = back_out(prog(lt, 5.2, 5.8))
    if pl > 0:
        ladder(ctx, 130, 1250, 700 * pl, w=120, ang=0.08)
    # items pop onto the table one by one
    items = [
        (3.6, lambda: round_basket(ctx, 300, 1185, 0.95)),
        (4.4, lambda: chata(ctx, 560, 1060, 0.9, ang=-0.1, seed=1)),
        (4.7, lambda: chata(ctx, 780, 1080, 0.85, ang=0.15, seed=4)),
        (3.95, lambda: round_basket(ctx, 930, 1185, 0.7)),
        (6.25, lambda: figurine(ctx, 470, 1182, 0.8, 0, u)),
        (6.7, lambda: figurine(ctx, 700, 1182, 0.75, 1, u)),
    ]
    for t0, fn in items:
        p = prog(lt, t0, t0 + 0.5)
        if p <= 0:
            continue
        sc = back_out(p)
        ctx.save()
        ctx.translate(0, (1 - eout(p)) * -140)
        fn()
        ctx.restore()
    # stack of chatas on the ground in front (like the reference photo: five in a ring)
    pr = prog(lt, 8.0, 8.7)
    if pr > 0:
        for k in range(5):
            a = k * 2 * PI / 5 + 0.3
            chata(ctx, 540 + math.cos(a) * 170 * eout(pr), 1560 + math.sin(a) * 110 * eout(pr), 0.75, ang=a + PI / 2, seed=k)
    SELLER.draw(ctx, 900, 1860, 1.2, d=-1, u=u, pose="show", face=0.75, talk=0.0, lw=4)
    bx = -150 + (lt / d) * 520
    BUYER1.draw(ctx, bx, 1890, 1.15, d=1, u=u, pose="walk" if lt < d * 0.7 else "stand", face=0.5, lw=4)
    BUYER2.draw(ctx, bx - 150, 1900, 1.15, d=1, u=u + 0.3, pose="walk" if lt < d * 0.7 else "wave", face=0.6, lw=4)
    ctx.restore()
    chip(ov, "బుట్టలు", 230, 230, lt, 3.6, d - 0.5, dot=(226, 51, 142))
    chip(ov, "చేటలు", 540, 230, lt, 4.4, d - 0.5, dot=(30, 158, 74))
    chip(ov, "నిచ్చెనలు", 840, 230, lt, 5.15, d - 0.5, dot=(242, 194, 48))
    chip(ov, "అలంకరణ బొమ్మలు", W / 2, 330, lt, 6.2, d - 0.5, dot=(30, 136, 229))
    chip(ov, "పండుగలు • సంతల్లో ఆదరణ", W / 2, 1990 - 300, lt, d * 0.62, d - 0.4, bg=(226, 51, 142), fg=(255, 255, 255),
         dot=(242, 194, 48))


# ================================================================== scene 6: agency villages + closing
FAM = [Person(fem=True, top=c("1E9E4A"), bottom=c("E2338E"), seed=20), Person(fem=False, top=c("3FA9F5"), bottom=c("F7F3E8"), towel=TERRA, seed=21),
       Person(fem=True, top=c("F2C230"), bottom=c("7B4FC9"), seed=22, kid=True), Person(fem=False, top=c("FF8A3D"), bottom=c("1E9E4A"), seed=23, kid=True)]


def bg6(ctx):
    g = cairo.LinearGradient(0, 0, 0, 1150)
    g.add_color_stop_rgb(0, *c("6A5ACD"))
    g.add_color_stop_rgb(0.45, *c("FF8A65"))
    g.add_color_stop_rgb(1, *c("FFE0A3"))
    ctx.set_source(g)
    ctx.paint()
    sun(ctx, 540, 840, 90, 0.0, col=c("FFC04D"), rays=False)
    round_hills(ctx, 760, 70, 81, c("7E6AA8"), n=7)
    round_hills(ctx, 880, 70, 83, c("4E9A78"), n=6)
    for i, x in enumerate((60, 300, 820, 1040)):
        bamboo_clump(ctx, x, 1010, 380, 0.0, seed=90 + i, n=5, w=10, lw=2.4, sway=0, col=c("4FA04A"), leaf=c("2F8A45"))
    ctx.rectangle(-50, 1000, W + 100, 1500)
    src(ctx, c("8CC764"))
    ctx.fill()
    round_hills(ctx, 1020, 20, 85, c("8CC764"), n=7)
    hut(ctx, 220, 1180, 320, 200, lw=4)
    hut(ctx, 560, 1150, 360, 220, wall=c("F3C98B"), roof=c("B98A44"), lw=4)
    hut(ctx, 900, 1190, 320, 200, lw=4)
    for i in range(3):
        lattice(ctx, -20 + i * 380, 1200, 360, 150, prog=1.0, cell=40)
    grass_tufts(ctx, 12, 1380, 1900, 50, col=c("5E9E3E"))


def s6(ctx, lt, d, ov):
    u = lt
    z = 1.06 - 0.06 * eio(lt / d)
    ctx.save()
    cam(ctx, z, W / 2, 1100)
    blit(ctx, cached("bg6", bg6))
    # birds
    for k in range(5):
        bx = (u * 50 + k * 170) % 1300 - 100
        by = 420 + 40 * math.sin(k * 1.7) + 10 * math.sin(u * 2 + k)
        f = math.sin(u * 8 + k) * 10
        ctx.move_to(bx - 22, by - f)
        ctx.curve_to(bx - 10, by - 12, bx - 4, by - 4, bx, by)
        ctx.curve_to(bx + 4, by - 4, bx + 10, by - 12, bx + 22, by - f)
        src(ctx, c("3B2A50"))
        ctx.set_line_width(4)
        ctx.stroke()
    # baskets in the yard
    round_basket(ctx, 160, 1560, 0.55)
    chata(ctx, 930, 1530, 0.6, ang=0.2, seed=3)
    # family waving
    xs = [380, 560, 720, 870]
    for i, (p, x) in enumerate(zip(FAM, xs)):
        p.draw(ctx, x, 1790 + (i % 2) * 20, 1.15, d=-1 if x > 560 else 1, u=u + i * 0.3,
               pose="wave" if (i % 2 == 0 or lt > d * 0.6) else "stand", face=0.85, lw=4)
    ctx.restore()
    # place-name chips pop over the three huts (editor labels)
    chip(ov, "మారేడుమిల్లి", 230, 820, lt, VO_AT[5] - SCENES[5][1] + 0.9, d - 1.0, dot=(226, 51, 142))
    chip(ov, "చింతూరు", 560, 760, lt, VO_AT[5] - SCENES[5][1] + 1.85, d - 1.0, dot=(30, 158, 74))
    chip(ov, "కూనవరం", 880, 820, lt, VO_AT[5] - SCENES[5][1] + 2.65, d - 1.0, dot=(242, 194, 48))
    # outro
    t0 = d - END_HOLD - 3.2
    p = prog(lt, t0, t0 + 0.6)
    if p > 0:
        ov.append((sprite_text("మీకు ఎలా అనిపించిందో", 76, (255, 255, 255)), W / 2, 260, min(1, p * 3), back_out(p)))
        p2 = prog(lt, t0 + 0.4, t0 + 1.0)
        ov.append((sprite_text("కామెంట్‌లో చెప్పండి!", 92, (248, 222, 140)), W / 2, 380, min(1, p2 * 3), back_out(p2)))


SHOTS = [s1, s2, s3, s4, s5, s6]
XF = 0.35


# ================================================================== renderer
class Renderer:
    def __init__(self):
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
        self.vig = (1 - 0.18 * np.clip(r - 0.35, 0, 1) ** 1.5)[..., None].astype(np.float32)

    def layer(self, k, t):
        _, st, en = SCENES[k]
        ctx = cairo.Context(self.surf)
        ctx.set_source_rgb(1, 1, 1)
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
            # circular iris wipe from the centre (storybook transition)
            m = eio((t - SCENES[k][1]) / XF)
            b, ovb = self.layer(k - 1, t)
            yy, xx = np.ogrid[0:H, 0:W]
            rad = np.sqrt((xx - W / 2) ** 2 + (yy - H / 2) ** 2)
            R = m * 1150
            mask = np.clip((R - rad) / 30.0, 0, 1)[..., None].astype(np.float32)
            a = b * (1 - mask) + a * mask
            ov = ov if m > 0.5 else ovb
        a = a * self.vig
        for sp, x, y, op, sc in ov:
            a = overlay(a, sp, x, y, op, sc)
        for (t0, t1, txt) in SUBS:
            if t0 <= t < t1:
                p = prog(t, t0, t0 + 0.15)
                op = min(1, p * 2) * (1 - prog(t, t1 - 0.1, t1))
                a = overlay(a, sprite_sub(txt), W / 2, 1700, op, 0.92 + 0.08 * eout(p))
                break
        a = a * min(1.0, 0.25 + 0.75 * prog(t, 0, 0.4)) * (1 - prog(t, TOTAL - 0.7, TOTAL))
        return np.clip(a, 0, 1)


def worker(ids, bounds, outdir):
    R = Renderer()
    for i in ids:
        tmp = f"{outdir}/tmp_{i:02d}.mp4"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", tmp]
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
            Image.fromarray((R.frame(float(tt)) * 255).astype(np.uint8)).save(f"/tmp/claude-0/s/343804824573/scratchpad/b_{tt}.png")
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
    write_srt(f"{ROOT}/Bamboo_Crafts_Telugu.srt")
    print("done", TOTAL)
