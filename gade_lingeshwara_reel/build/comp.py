"""Compositor / motion graphics for the Sri Gaade Rama Lingeshwara Swamy reel.
Takes the Blender EXR renders (beauty + depth + light positions) and builds the final frames:
2.5D depth-parallax camera moves, colour grade + filmic tonemap, bloom, flickering diya glows,
god rays, particles (dust / embers / incense smoke), light-leak transitions, animated Telugu titles,
subtitles and film grain.

usage:  python3 comp.py <workers>          (renders chunks + concatenates to build/video_noaudio.mp4)
        python3 comp.py still <t> [t...]   (writes preview stills to the scratchpad)
"""
import json
import math
import os
import subprocess
import sys
import zlib
from functools import lru_cache

import cv2
import numpy as np
import OpenEXR
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import timeline as TL  # noqa: E402

W, H, FPS = TL.W, TL.H, TL.FPS
FONTS = "/home/user/Saianu/maredumilli_reel/fonts"
F_SUB = f"{FONTS}/NotoSansTelugu%5Bwdth,wght%5D.ttf"
F_HEAD = f"{FONTS}/Ramabhadra-Regular.ttf"
SCRATCH = "/tmp/claude-0/s/343804824573/scratchpad"
CHUNKS = os.path.join(os.path.dirname(__file__), "chunks")
GOLD = (255, 196, 92)


def seed(s):
    return zlib.crc32(s.encode()) & 0xFFFFFFFF


def prog(t, a, b):
    return float(np.clip((t - a) / max(1e-6, b - a), 0, 1))


def eio(x):
    return x * x * (3 - 2 * x)


def eout(x):
    return 1 - (1 - x) ** 3


# ------------------------------------------------------------------ shot loading
def _read_exr(path):
    f = OpenEXR.File(path)
    ch = f.channels()
    a = ch[list(ch.keys())[0]].pixels.astype(np.float32)
    return a


def _cover(a, interp=cv2.INTER_CUBIC):
    h, w = a.shape[:2]
    s = max(W / w, H / h)
    a = cv2.resize(a, (int(round(w * s)), int(round(h * s))), interpolation=interp)
    y0 = (a.shape[0] - H) // 2
    x0 = (a.shape[1] - W) // 2
    return a[y0:y0 + H, x0:x0 + W]


GRADES = {
    #        key   lift(rgb)              gain(rgb)            sat   bias for lights
    "dawn": (0.17, (0.015, 0.012, 0.02), (1.06, 0.97, 0.86), 1.08),
    "earth": (0.15, (0.012, 0.008, 0.006), (1.05, 0.98, 0.88), 1.0),
    "warm": (0.17, (0.01, 0.008, 0.006), (1.05, 0.99, 0.9), 1.05),
    "mist": (0.18, (0.02, 0.016, 0.014), (1.07, 0.98, 0.86), 0.95),
    "gold": (0.18, (0.012, 0.008, 0.004), (1.08, 0.98, 0.82), 1.08),
    "night": (0.055, (0.004, 0.006, 0.016), (1.02, 0.98, 1.02), 1.15),
    "lamp": (0.075, (0.008, 0.005, 0.004), (1.08, 0.95, 0.82), 1.05),
}


class Shot:
    def __init__(self, name, grade):
        self.name = name
        rgb = _read_exr(f"{TL.REN}/{name}.exr")[..., :3]
        dep = _read_exr(f"{TL.REN}/{name}_depth.exr")[..., 0]
        dep = np.where(dep <= 1e-4, 5000.0, dep)
        self.rgb = np.clip(np.nan_to_num(_cover(rgb), nan=0.0, posinf=500.0), 0, 500).astype(np.float32)
        self.dep = _cover(dep, cv2.INTER_NEAREST)
        L = self.rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        key, lift, gain, sat = GRADES[grade]
        g = float(np.exp(np.mean(np.log(L + 1e-4))))
        self.expo = key / g
        self.grade = grade
        self.dref = float(np.median(self.dep[self.dep < 4000])) if np.any(self.dep < 4000) else 50.0
        try:
            pts = json.load(open(f"{TL.REN}/{name}_pts.json"))
        except FileNotFoundError:
            pts = []
        self.pts = np.array(pts, np.float32).reshape(-1, 3)
        # brightest region (sun / lamp cluster) for god rays
        small = cv2.GaussianBlur(cv2.resize(L, (W // 8, H // 8)), (0, 0), 6)
        small[int(small.shape[0] * 0.6):] = 0
        yx = np.unravel_index(np.argmax(small), small.shape)
        self.sun = ((yx[1] + 0.5) * 8, (yx[0] + 0.5) * 8)


@lru_cache(maxsize=3)
def get_shot(name, grade):
    return Shot(name, grade)


# ------------------------------------------------------------------ grading
def tonemap(x):
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)


def grade(rgb, preset):
    key, lift, gain, sat = GRADES[preset]
    y = tonemap(rgb)
    m = y.mean(-1, keepdims=True)
    y = np.clip(m + (y - m) * sat, 0, 1)
    y = y * np.array(gain, np.float32) + np.array(lift, np.float32) * (1 - y)
    return np.clip(y, 0, 1) ** (1 / 2.2)


_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)
_VIG = (1 - 0.42 * (((_XX - W / 2) / (W * 0.62)) ** 2 + ((_YY - H * 0.48) / (H * 0.6)) ** 2)).clip(0.45, 1)[..., None]


# ------------------------------------------------------------------ 2.5D camera move
def warp(shot, mv, p, rgb=None, t=0.0):
    z = mv.get("z0", 1.0) + (mv.get("z1", 1.0) - mv.get("z0", 1.0)) * p
    # camera move + gentle hand-held drift
    panx = mv.get("px", 0.0) * (p - 0.5) * W + 5.0 * math.sin(t * 0.9 + 1.3) + 2.5 * math.sin(t * 2.3)
    pany = mv.get("py", 0.0) * (p - 0.5) * H + 4.0 * math.sin(t * 0.7) + 2.0 * math.sin(t * 1.9 + 0.5)
    z = z * (1.0 + 0.006 * math.sin(t * 0.5))
    par = mv.get("par", 0.8)
    cx, cy = W / 2, H / 2
    ux, uy = _XX - cx - panx, _YY - cy - pany
    m0x, m0y = (cx + ux / z).astype(np.float32), (cy + uy / z).astype(np.float32)
    D = cv2.remap(shot.dep, m0x, m0y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
    rel = np.clip(shot.dref / D - 1.0, -0.6, 1.5)
    dz = (z - 1.0)
    S = z * (1 + par * 0.55 * dz * rel)
    S = np.maximum(S, 1.0)
    shift = par * 0.35 * rel
    mx = cx + (ux - panx * shift) / S
    my = cy + (uy - pany * shift) / S
    out = cv2.remap(shot.rgb if rgb is None else rgb, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    def fwd(px_, py_, d):
        r = float(np.clip(shot.dref / max(d, 1e-3) - 1.0, -0.6, 1.5))
        s_ = max(1.0, z * (1 + par * 0.55 * dz * r))
        sh = par * 0.35 * r
        return cx + (px_ - cx) * s_ + panx * (1 + sh), cy + (py_ - cy) * s_ + pany * (1 + sh), s_

    return out, fwd, z


# ------------------------------------------------------------------ effects
def bloom(img, strength=0.35, thr=0.75):
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    hi = np.clip(small - thr, 0, None)
    b = cv2.GaussianBlur(hi, (0, 0), 6) + 0.6 * cv2.GaussianBlur(hi, (0, 0), 18)
    b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
    return img + strength * b


def glows(img, shot, fwd, t, kind):
    if not len(shot.pts):
        return img
    small = np.zeros((H // 4, W // 4), np.float32)
    rs = np.random.RandomState(seed(shot.name))
    ph = rs.uniform(0, 100, len(shot.pts))
    sp = rs.uniform(5, 11, len(shot.pts))
    for i, (x, y, d) in enumerate(shot.pts):
        xs_, ys_ = int(np.clip(x * W, 0, W - 1)), int(np.clip(y * H, 0, H - 1))
        if shot.dep[max(0, ys_ - 2):ys_ + 3, max(0, xs_ - 2):xs_ + 3].max() < d * 0.9:
            continue  # lamp hidden behind something
        X, Y, s_ = fwd(x * W, y * H, d * 1.0)
        if not (-40 < X < W + 40 and -40 < Y < H + 40):
            continue
        fl = 0.78 + 0.14 * math.sin(t * sp[i] + ph[i]) + 0.08 * math.sin(t * 23.7 + ph[i] * 3)
        if kind == "night":
            fl = 0.85 + 0.15 * math.sin(t * 2.0 + ph[i])
        xi, yi = int(X / 4), int(Y / 4)
        if 0 <= xi < small.shape[1] and 0 <= yi < small.shape[0]:
            small[yi, xi] += fl * (1.0 if kind != "night" else 0.35)
    core = cv2.GaussianBlur(small, (0, 0), 1.6) * 14
    halo = cv2.GaussianBlur(small, (0, 0), 7) * 22
    col_c = np.array([1.0, 0.82, 0.55], np.float32)
    col_h = np.array([1.0, 0.55, 0.2], np.float32)
    g = core[..., None] * col_c + halo[..., None] * col_h
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    return img + g * (0.55 if kind != "night" else 0.4)


def god_rays(img, sun, amount=0.35):
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    L = small.mean(-1)
    hi = np.clip(L - 0.72, 0, None)[..., None] * np.array([1.0, 0.8, 0.55], np.float32)
    sx, sy = sun[0] / 4, sun[1] / 4
    acc = np.zeros_like(hi)
    h, w = hi.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n = 14
    for k in range(n):
        s = 1 - 0.035 * k
        mx = (sx + (xx - sx) * s).astype(np.float32)
        my = (sy + (yy - sy) * s).astype(np.float32)
        acc += cv2.remap(hi, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * (1 - k / n)
    acc = cv2.GaussianBlur(acc / n, (0, 0), 2)
    return img + amount * 2.2 * cv2.resize(acc, (W, H))


class Particles:
    def __init__(self, name, n, kind):
        rs = np.random.RandomState(seed(name + kind))
        self.kind = kind
        self.p = rs.uniform(0, 1, (n, 2)).astype(np.float32)
        self.z = rs.uniform(0.2, 1.0, n).astype(np.float32)
        self.ph = rs.uniform(0, 6.28, n).astype(np.float32)

    def draw(self, img, t, amt=1.0):
        small = np.zeros((H // 2, W // 2), np.float32)
        if self.kind == "dust":
            x = (self.p[:, 0] + 0.012 * t * self.z + 0.01 * np.sin(t * 0.7 + self.ph)) % 1.0
            y = (self.p[:, 1] - 0.006 * t * self.z + 0.008 * np.cos(t * 0.5 + self.ph)) % 1.0
            v = 0.5 + 0.5 * np.sin(t * 1.3 + self.ph * 2)
            col = np.array([1.0, 0.9, 0.7], np.float32)
            sig = 1.2
        else:  # embers / fireflies rising
            y = (self.p[:, 1] - 0.03 * t * self.z) % 1.0
            x = (self.p[:, 0] + 0.02 * np.sin(t * 1.1 + self.ph + y * 6)) % 1.0
            v = (0.5 + 0.5 * np.sin(t * 3.0 + self.ph)) * (y > 0.25)
            col = np.array([1.0, 0.6, 0.22], np.float32)
            sig = 1.0
        xi = (x * (W // 2 - 1)).astype(int)
        yi = (y * (H // 2 - 1)).astype(int)
        np.add.at(small, (yi, xi), v * self.z)
        b = cv2.GaussianBlur(small, (0, 0), sig) * 6
        b = cv2.resize(b, (W, H))
        return img + amt * b[..., None] * col * 0.35


@lru_cache(maxsize=1)
def smoke_tex():
    rs = np.random.RandomState(7)
    acc = np.zeros((512, 512), np.float32)
    for o, a in ((8, 1.0), (16, 0.5), (32, 0.25), (64, 0.12)):
        n = rs.rand(o, o).astype(np.float32)
        acc += a * cv2.resize(n, (512, 512), interpolation=cv2.INTER_CUBIC)
    acc = (acc - acc.min()) / (acc.max() - acc.min())
    return np.tile(acc, (2, 2))


def smoke(img, x0, y0, t, amt=0.22):
    tex = smoke_tex()
    sh = int(t * 40) % 512
    sx = int(30 * math.sin(t * 0.3)) % 512
    tile = np.roll(np.roll(tex, sh, 0), sx, 1)
    tile = cv2.resize(tile, (W, int(W * 1.0)))
    th = tile.shape[0]
    mask = np.zeros((H, W), np.float32)
    ys = np.arange(H, dtype=np.float32)[:, None]
    xs = np.arange(W, dtype=np.float32)[None, :]
    spread = 40 + np.clip(y0 - ys, 0, None) * 0.35
    col = np.exp(-((xs - x0 - 0.12 * np.clip(y0 - ys, 0, None) * np.sin(ys / 140 + t * 0.6)) ** 2) / (2 * spread ** 2))
    col *= (ys < y0) * np.clip((y0 - ys) / 80, 0, 1) * np.clip(ys / (y0 * 0.6 + 1), 0, 1)
    tt = np.tile(tile, (int(np.ceil(H / th)), 1))[:H]
    mask = col * np.clip(tt * 1.6 - 0.5, 0, 1)
    return img * (1 - amt * mask[..., None]) + amt * mask[..., None] * np.array([0.75, 0.72, 0.7], np.float32)


def zoom_blur(img, amt):
    if amt <= 0.002:
        return img
    acc = np.zeros_like(img)
    n = 8
    for k in range(n):
        s = 1 + amt * k / n
        M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]])
        acc += cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return acc / n


def light_leak(img, k, side=0):
    if k <= 0:
        return img
    g = np.exp(-(((_XX - (W * (0.1 + 0.8 * side))) / (W * 0.55)) ** 2 + ((_YY - H * 0.35) / (H * 0.5)) ** 2))
    col = np.array([1.0, 0.62, 0.25], np.float32)
    return img + k * 0.9 * g[..., None] * col


def grain(img, t):
    rs = np.random.RandomState(int(t * FPS) % 100000)
    n = rs.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)
    return img + n[..., None] * 0.012


# ------------------------------------------------------------------ text sprites (RGBA float images)
@lru_cache(maxsize=64)
def font(path, size, bold=False):
    f = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    if bold and "Noto" in path:
        try:
            f.set_variation_by_axes([100, 700])
        except Exception:
            pass
    return f


def _bbox(text, f):
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    return d.textbbox((0, 0), text, font=f)


@lru_cache(maxsize=256)
def text_sprite(text, path, size, fill=(255, 255, 255), glow=None, shadow=0.75, bold=True, grad=None):
    f = font(path, size, bold)
    b = _bbox(text, f)
    tw, th = b[2] - b[0], b[3] - b[1]
    pad = 40
    im = Image.new("RGBA", (tw + 2 * pad, th + 2 * pad), (0, 0, 0, 0))
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).text((pad - b[0], pad - b[1]), text, font=f, fill=255)
    out = np.zeros((im.size[1], im.size[0], 4), np.float32)
    if shadow:
        sh = np.asarray(m.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255
        sh = np.roll(np.roll(sh, 4, 0), 2, 1)
        out[..., 3] = np.clip(sh * shadow * 1.4, 0, 1)
    if glow is not None:
        gl = np.asarray(m.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
        ga = np.clip(gl * 1.3, 0, 1) * glow[3]
        out[..., :3] = out[..., :3] * (1 - ga[..., None]) + np.array(glow[:3], np.float32) / 255 * ga[..., None]
        out[..., 3] = np.maximum(out[..., 3], ga)
    a = np.asarray(m, np.float32) / 255
    if grad is not None:
        t_ = np.linspace(0, 1, a.shape[0])[:, None, None]
        c = np.array(grad[0], np.float32) / 255 * (1 - t_) + np.array(grad[1], np.float32) / 255 * t_
        c = np.broadcast_to(c, a.shape + (3,))
    else:
        c = np.broadcast_to(np.array(fill, np.float32) / 255, a.shape + (3,))
    out[..., :3] = out[..., :3] * (1 - a[..., None]) + c * a[..., None]
    out[..., 3] = np.maximum(out[..., 3], a)
    return out


@lru_cache(maxsize=64)
def pill(text, size=40, dot=GOLD, bg=(14, 18, 16, 185)):
    f = font(F_SUB, size, True)
    b = _bbox(text, f)
    tw, th = b[2] - b[0], b[3] - b[1]
    pw, ph, dr_ = 26, 18, 10
    wd, hg = tw + 2 * pw + 2 * dr_ + 14, th + 2 * ph
    im = Image.new("RGBA", (wd + 12, hg + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, wd + 6, hg + 6), hg // 2, fill=bg, outline=(255, 214, 140, 120), width=2)
    cy = 6 + hg // 2
    d.ellipse((6 + pw - 2, cy - dr_, 6 + pw - 2 + 2 * dr_, cy + dr_), fill=dot + (255,))
    d.text((6 + pw + 2 * dr_ + 12 - b[0], 6 + ph - b[1]), text, font=f, fill=(255, 255, 255, 255))
    return np.asarray(im, np.float32) / 255


def blit(img, spr, cx, cy, op=1.0, scale=1.0, anchor="c", reveal=None, sweep=None):
    if op <= 0.003:
        return img
    s = spr
    if scale != 1.0:
        s = cv2.resize(spr, (max(1, int(spr.shape[1] * scale)), max(1, int(spr.shape[0] * scale))), interpolation=cv2.INTER_AREA)
    h, w = s.shape[:2]
    x0 = int(cx - w / 2) if anchor == "c" else int(cx)
    y0 = int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb:
        return img
    sub = s[ya - y0:yb - y0, xa - x0:xb - x0]
    a = sub[..., 3:4] * op
    if reveal is not None:  # soft left-to-right wipe
        xs = (np.arange(xa, xb, dtype=np.float32) - x0) / w
        a = a * np.clip((reveal * 1.25 - xs) / 0.25, 0, 1)[None, :, None]
    col = sub[..., :3]
    if sweep is not None:  # diagonal light sweep (0..1 across the sprite)
        yy, xx = np.mgrid[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32)
        u = (xx + 0.5 * yy) / (w + 0.5 * h)
        band = np.exp(-((u - sweep) / 0.06) ** 2)[..., None]
        col = np.clip(col + band * 0.8 * (sub[..., 3:4] > 0.5), 0, 1)
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - a) + col * a
    return img


# ------------------------------------------------------------------ overlays
SUBS = TL.subtitle_lines()


def overlays(img, t):
    for (a, b, kind, text) in TL.OVER:
        if t < a - 0.01 or t > b + 0.6:
            continue
        lt = t - a
        out = 1 - prog(t, b, b + 0.5)
        if kind == "chip":
            p = eout(prog(lt, 0, 0.5))
            img = blit(img, pill(text, 42), W / 2, 300 + 30 * (1 - p), op=p * out)
        elif kind == "big":
            p = eout(prog(lt, 0, 0.6))
            spr = text_sprite(text, F_HEAD, 92, glow=(255, 170, 60, 0.85), grad=((255, 236, 190), (255, 178, 70)))
            img = blit(img, spr, W / 2, 330, op=p * out, scale=1.08 - 0.08 * p, sweep=(lt - 0.5) / 1.0 if 0.5 < lt < 1.7 else None)
            # measuring gauge (motion graphic): vertical bar growing to 16 ft
            g = eio(prog(lt, 0.1, 1.4)) * out
            if g > 0:
                x, y_bot, y_top = 96, 1430, 640
                yt = y_bot - (y_bot - y_top) * g
                img[int(yt):y_bot, x - 3:x + 3] = img[int(yt):y_bot, x - 3:x + 3] * 0.3 + np.array([1, 0.85, 0.55]) * 0.7
                for k in range(17):
                    yk = int(y_bot - (y_bot - y_top) * k / 16)
                    if yk >= yt:
                        L = 26 if k % 4 == 0 else 14
                        img[yk - 1:yk + 2, x:x + L] = np.array([1, 0.85, 0.55])
                lab = text_sprite("16 ft", F_SUB, 40, glow=None, shadow=0.8)
                img = blit(img, lab, x + 70, yt - 34, op=g)
        elif kind == "title":
            p = prog(lt, 0.0, 1.3)
            spr = text_sprite(text, F_HEAD, 96, glow=(255, 150, 40, 0.9), grad=((255, 240, 200), (255, 172, 60)))
            img = blit(img, spr, W / 2, 330, op=out, reveal=eio(p), scale=1.0 + 0.02 * prog(lt, 0, 5),
                       sweep=(lt - 1.3) / 1.2 if 1.3 < lt < 2.8 else None)
            sub = pill("ఛట్టి గ్రామం", 40)
            img = blit(img, sub, W / 2, 445, op=out * eout(prog(lt, 0.9, 1.5)))
        elif kind == "hook":
            # kinetic words: each word pops in (scale + blur-free overshoot)
            words_ = text.split("|")
            for k, wd in enumerate(words_):
                tk = lt - k * 0.55
                if tk < 0:
                    continue
                q = prog(tk, 0, 0.35)
                sc_ = 1.0 + 0.35 * (1 - eout(q)) - 0.05 * math.sin(q * math.pi)
                spr = text_sprite(wd, F_HEAD, 104 if k == 0 else 80, glow=(255, 150, 40, 0.8),
                                  grad=((255, 244, 210), (255, 180, 70)) if k == 0 else None)
                img = blit(img, spr, W / 2, 300 + k * 118, op=eout(q) * out, scale=sc_)
        elif kind == "states":
            p = eout(prog(lt, 0, 0.5))
            hd = text_sprite(text, F_HEAD, 78, glow=(255, 150, 40, 0.8), grad=((255, 240, 200), (255, 172, 60)))
            img = blit(img, hd, W / 2, 280 - 20 * (1 - p), op=p * out)
            for k, (nm, at) in enumerate(TL.STATES):
                q = eout(prog(t, TL.VO_AT[4] + at - 0.1, TL.VO_AT[4] + at + 0.35))
                img = blit(img, pill(nm, 40), W / 2 + 60 * (1 - q), 400 + k * 92, op=q * out)
        elif kind == "end":
            p = prog(lt, 0.0, 1.4)
            spr = text_sprite(text, F_HEAD, 84, glow=(255, 150, 40, 0.9), grad=((255, 240, 200), (255, 172, 60)))
            img = blit(img, spr, W / 2, 300, op=1.0, reveal=eio(p), sweep=(lt - 1.4) / 1.2 if 1.4 < lt < 2.9 else None)
            s2 = text_sprite("ఛట్టి గ్రామం • మహా శివరాత్రి జాతర", F_SUB, 40, shadow=0.8)
            img = blit(img, s2, W / 2, 400, op=eout(prog(lt, 0.8, 1.4)))
            q = eout(prog(lt, 1.6, 2.1))
            pulse = 1 + 0.04 * math.sin(max(0, lt - 2.1) * 5)
            img = blit(img, pill("ఫ్రెండ్స్‌తో షేర్ చేయండి", 44), W / 2, 1380, op=q, scale=pulse)
    return img


@lru_cache(maxsize=128)
def sub_sprite(text):
    f = font(F_SUB, 54, True)
    b = _bbox(text, f)
    tw, th = b[2] - b[0], b[3] - b[1]
    px, py = 34, 20
    im = Image.new("RGBA", (tw + 2 * px + 8, th + 2 * py + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, tw + 2 * px + 4, th + 2 * py + 4), 22, fill=(0, 0, 0, 150))
    d.text((4 + px - b[0], 4 + py - b[1]), text, font=f, fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(255, 255, 255, 255))
    return np.asarray(im, np.float32) / 255


def subtitles(img, t):
    for (a, b, text) in SUBS:
        if a - 0.05 <= t <= b + 0.12:
            op = prog(t, a - 0.05, a + 0.08) * (1 - prog(t, b - 0.08, b))
            spr = sub_sprite(text)
            img = blit(img, spr, W / 2, 1630, op=op)
    return img


# ------------------------------------------------------------------ frame
TABLE = TL.shot_table()
SCENE_EDGES = TL.SCENES[1:]
XF = 0.16  # half cross-dissolve


ANIM_FPS = 12
ANIM_PRE = 0.25


@lru_cache(maxsize=8)
def people_frame(d, f):
    fp = f"{d}/f{f:04d}.exr"
    if not os.path.exists(fp) or not os.path.exists(fp[:-4] + "_z.exr"):
        return None
    a = np.nan_to_num(_read_exr(fp), nan=0.0)
    z = np.nan_to_num(_read_exr(fp[:-4] + "_z.exr")[..., 0], nan=1e4)
    a = _cover(a, cv2.INTER_LINEAR)
    z = _cover(z, cv2.INTER_NEAREST)
    a[..., 3] = np.clip(a[..., 3], 0, 1)
    a[..., :3] = np.clip(a[..., :3], 0, 500)
    z[a[..., 3] < 0.02] = 1e4
    return np.dstack([a, z]).astype(np.float32)


@lru_cache(maxsize=64)
def _nframes(d):
    return len([f for f in os.listdir(d) if f.endswith(".exr") and not f.endswith("_z.exr")])


def people_layer(i, t, sh):
    t0, t1, name, mv = TABLE[i]
    k = sum(1 for j in range(i) if TABLE[j][2] == name)
    d = f"{TL.REN}/anim/{name}_{k}"
    if not os.path.isdir(d) or _nframes(d) == 0:
        return None
    x = float(np.clip((t - (t0 - ANIM_PRE)) * ANIM_FPS, 0, _nframes(d) - 1))
    f0 = int(math.floor(x))
    w = x - f0
    a = people_frame(d, f0)
    if a is None:
        return None
    b = people_frame(d, f0 + 1) if w > 0.02 else None
    if b is not None:
        z = np.minimum(a[..., 4], b[..., 4])
        a = a * (1 - w) + b * w
        a[..., 4] = z
    # occlusion by the static background (depth test)
    occ = sh.dep < a[..., 4] * 0.97 - 0.05
    alpha = a[..., 3] * (~occ)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.7)
    return a[..., :3] * (alpha / np.maximum(a[..., 3], 1e-4))[..., None], alpha


def shot_frame(i, t):
    t0, t1, name, mv = TABLE[i]
    sh = get_shot(name, mv["g"])
    p = eio(prog(t, t0 - XF, t1 + XF)) * 0.85 + 0.15 * prog(t, t0 - XF, t1 + XF)
    pl = people_layer(i, t, sh)
    rgb = None
    if pl is not None:
        prgb, pa = pl
        rgb = sh.rgb * (1 - pa[..., None]) + prgb
    img, fwd, z = warp(sh, mv, p, rgb, t)
    img = img * sh.expo * 2.0 ** mv.get("ev", 0.0)
    if mv["g"] in ("lamp", "warm", "gold", "earth", "night"):
        img = glows(img, sh, fwd, t, "night" if mv["g"] == "night" else "lamp")
    img = grade(img, mv["g"])
    img = bloom(img, 0.45 if mv["g"] in ("night", "lamp") else 0.28)
    if mv.get("rays"):
        img = god_rays(img, sh.sun, 0.4)
    kind = "ember" if mv["g"] in ("night", "lamp") else "dust"
    img = Particles(name, 110 if kind == "dust" else 120, kind).draw(img, t, 0.45 if kind == "dust" else 1.0)
    if name == "s6_close" and len(sh.pts):
        x, y, d = sh.pts[-1]
        X, Y, _ = fwd(x * W, y * H, d)
        img = smoke(img, X, Y, t, 0.2)
    return img


def frame(t):
    idx = [i for i, (a, b, *_r) in enumerate(TABLE) if a - XF <= t < b + XF]
    if not idx:
        idx = [len(TABLE) - 1]
    if len(idx) == 1:
        img = shot_frame(idx[0], t)
    else:
        i, j = idx[0], idx[-1]
        edge = TABLE[j][0]
        k = eio(prog(t, edge - XF, edge + XF))
        img = shot_frame(i, t) * (1 - k) + shot_frame(j, t) * k
    for e_i, e in enumerate(SCENE_EDGES):
        d = abs(t - e)
        if d < 0.3:
            img = zoom_blur(img, (1 - d / 0.3) ** 1.5 * 0.09)
        if d < 0.45:
            img = light_leak(img, (1 - d / 0.45) ** 2 * 0.55, side=e_i % 2)
    img = img * _VIG
    # fade in / out
    img = img * min(1.0, prog(t, 0, 0.5) * 0.7 + 0.3 * (t > 0)) * (1 - 0.85 * prog(t, TL.TOTAL - 0.8, TL.TOTAL))
    img = overlays(img, t)
    img = subtitles(img, t)
    img = grain(img, t)
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


# ------------------------------------------------------------------ render
def render_chunk(ci, n_chunks):
    nf = int(round(TL.TOTAL * FPS))
    a = ci * nf // n_chunks
    b = (ci + 1) * nf // n_chunks
    os.makedirs(CHUNKS, exist_ok=True)
    out = f"{CHUNKS}/c{ci:03d}.mp4"
    if os.path.exists(out):
        return out
    tmp = out + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", tmp],
                         stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close()
    p.wait()
    os.rename(tmp, out)
    return out


def _worker(args):
    return render_chunk(*args)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "still":
        for ts in sys.argv[2:]:
            t = float(ts)
            Image.fromarray(frame(t)).save(f"{SCRATCH}/g_{t:.1f}.png")
            print("saved", f"{SCRATCH}/g_{t:.1f}.png")
        return
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    n_chunks = 24
    from multiprocessing import Pool
    with Pool(workers) as pool:
        outs = pool.map(_worker, [(i, n_chunks) for i in range(n_chunks)], chunksize=1)
    lst = f"{CHUNKS}/list.txt"
    with open(lst, "w") as f:
        for o in outs:
            f.write(f"file '{o}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    os.path.join(os.path.dirname(__file__), "video_noaudio.mp4")], check=True)
    print("done")


if __name__ == "__main__":
    main()
