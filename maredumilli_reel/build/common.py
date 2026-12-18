"""Shared helpers for the Maredumilli Ghat Road reel renderer."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30
ROOT = "/home/user/Saianu/maredumilli_reel"
FONT_HEAD = f"{ROOT}/fonts/Ramabhadra-Regular.ttf"
FONT_SUB = f"{ROOT}/fonts/NotoSansTelugu%5Bwdth,wght%5D.ttf"


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


def rgb255(c):
    return tuple(int(max(0, min(1, v)) * 255) for v in c)


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def sstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def ease(t):
    t = min(1.0, max(0.0, t))
    return 0.5 - 0.5 * math.cos(math.pi * t)


def noise2d(w, h, scale, octaves=4, seed=0, persistence=0.5):
    """Smooth fractal value noise in [0,1], shape (h, w)."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    s = scale
    for _ in range(octaves):
        gw, gh = max(2, int(w / s) + 3), max(2, int(h / s) + 3)
        g = rng.random((gh, gw)).astype(np.float32)
        im = Image.fromarray(g, mode="F").resize((int(gw * s), int(gh * s)), Image.BICUBIC)
        a = np.asarray(im)[:h, :w]
        out += amp * a
        tot += amp
        amp *= persistence
        s = max(1.0, s / 2)
    out /= tot
    out = (out - out.min()) / (out.max() - out.min() + 1e-6)
    return out


def noise1d(n, scale, octaves=4, seed=0):
    rng = np.random.default_rng(seed)
    x = np.arange(n, dtype=np.float32)
    out = np.zeros(n, np.float32)
    amp, tot, s = 1.0, 0.0, scale
    for _ in range(octaves):
        k = int(n / s) + 3
        pts = rng.random(k).astype(np.float32) * 2 - 1
        xi = x / s
        i0 = np.floor(xi).astype(int)
        f = xi - i0
        f = f * f * (3 - 2 * f)
        out += amp * (pts[i0] * (1 - f) + pts[i0 + 1] * f)
        tot += amp
        amp *= 0.5
        s /= 2
    return out / tot


def catmull(points, samples=40):
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = map(np.array, pts[i - 1:i + 3])
        for t in np.linspace(0, 1, samples, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(np.array(points[-1]))
    return np.array(out, np.float32)


def resample_path(path, step=2.0):
    d = np.sqrt(((path[1:] - path[:-1]) ** 2).sum(1))
    s = np.concatenate([[0], np.cumsum(d)])
    n = int(s[-1] / step)
    ss = np.linspace(0, s[-1], n)
    x = np.interp(ss, s, path[:, 0])
    y = np.interp(ss, s, path[:, 1])
    return np.stack([x, y], 1), ss


def to_arr(im):
    return np.asarray(im.convert("RGB"), np.float32) / 255.0


def to_img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))


def view(img, cx, cy, w, out=(W, H), resample=Image.BILINEAR):
    """Crop a 9:16 window of width w centered on (cx, cy) and scale to frame."""
    w = min(w, img.width, img.height * out[0] / out[1])
    h = w * out[1] / out[0]
    cx = min(max(cx, w / 2), img.width - w / 2)
    cy = min(max(cy, h / 2), img.height - h / 2)
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    return img.resize(out, resample=resample, box=box)


# ---------- colour grades ----------
SEP_S, SEP_M, SEP_H = hexc("201810"), hexc("86694a"), hexc("ecdcbc")


def lum(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def grade_sepia(a, green_keep=0.22):
    L = lum(a)[..., None]
    lo = np.clip(L * 2, 0, 1)
    hi = np.clip(L * 2 - 1, 0, 1)
    sep = np.where(L < 0.5, lerp(SEP_S, SEP_M, lo), lerp(SEP_M, SEP_H, hi))
    muted = lerp(L, a, 0.45) * np.array([0.92, 1.0, 0.86], np.float32)
    out = lerp(sep, muted, green_keep)
    out = (out - 0.5) * 1.06 + 0.5
    return out


def grade_lush(a, sat=1.18, warm=0.04):
    L = lum(a)[..., None]
    a = lerp(L, a, sat)
    a = a + warm * np.array([1.0, 0.45, -0.6], np.float32) * L
    a = np.clip(a, 0, 1)
    a = a * a * (3 - 2 * a) * 0.35 + a * 0.65  # gentle S-curve
    return a


_vig = None


def vignette(a, strength=0.45):
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
        _vig = np.clip(r, 0, 1.6)
    v = 1 - strength * smoothstep(0.55, 1.45, _vig)
    return a * v[..., None]


_grain = None


def grain(a, t, amt=0.035):
    global _grain
    if _grain is None:
        rng = np.random.default_rng(7)
        _grain = []
        for _ in range(8):
            g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
            g = np.asarray(Image.fromarray(g, "F").resize((W, H), Image.BILINEAR))
            _grain.append(g)
    g = _grain[int(t * FPS) % 8]
    return a + g[..., None] * amt


# ---------- text ----------
_font_cache = {}


def font(path, size, bold=False):
    key = (path, size, bold)
    if key not in _font_cache:
        f = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
        if bold:
            try:
                f.set_variation_by_axes([720, 100])
            except Exception:
                try:
                    f.set_variation_by_name("Bold")
                except Exception:
                    pass
        _font_cache[key] = f
    return _font_cache[key]


def wrap(text, fnt, max_w):
    words = text.split(" ")
    lines, cur = [], ""
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if d.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def text_sprite(text, fnt, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0),
                max_w=940, shadow=0.75, line_gap=1.25, align="center", glow=None):
    lines = wrap(text, fnt, max_w) if max_w else [text]
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    boxes = [d.textbbox((0, 0), ln, font=fnt, stroke_width=stroke) for ln in lines]
    asc, desc = fnt.getmetrics()
    lh = int((asc + desc) * line_gap)
    tw = max(b[2] - b[0] for b in boxes)
    pad = 40
    im = Image.new("RGBA", (tw + pad * 2, lh * len(lines) + pad * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for i, (ln, b) in enumerate(zip(lines, boxes)):
        lw = b[2] - b[0]
        x = pad + ((tw - lw) / 2 if align == "center" else 0) - b[0]
        y = pad + i * lh
        dr.text((x, y), ln, font=fnt, fill=fill + (255,), stroke_width=stroke, stroke_fill=stroke_fill + (255,))
    if shadow or glow:
        alpha = im.split()[3]
        base = Image.new("RGBA", im.size, (0, 0, 0, 0))
        if shadow:
            sh = alpha.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * shadow))
            base.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (3, 6), sh)
        if glow:
            gl = alpha.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.55))
            base.paste(Image.new("RGBA", im.size, glow + (255,)), (0, 0), gl)
        base.alpha_composite(im)
        im = base
    return im


def overlay(a, sprite, cx, cy, opacity=1.0, scale=1.0):
    """Alpha-blend an RGBA sprite (PIL) centred at (cx, cy) onto float frame a."""
    if opacity <= 0.003:
        return a
    if scale != 1.0:
        sprite = sprite.resize((max(1, int(sprite.width * scale)), max(1, int(sprite.height * scale))), Image.BICUBIC)
    s = np.asarray(sprite, np.float32) / 255.0
    sh, sw = s.shape[:2]
    x0, y0 = int(cx - sw / 2), int(cy - sh / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + sw), min(H, y0 + sh)
    if xa >= xb or ya >= yb:
        return a
    sub = s[ya - y0:yb - y0, xa - x0:xb - x0]
    al = sub[..., 3:4] * opacity
    a[ya:yb, xa:xb] = a[ya:yb, xa:xb] * (1 - al) + sub[..., :3] * al
    return a


def composite_rgba(a, layer_rgba):
    """layer_rgba: float array (H,W,4)."""
    al = layer_rgba[..., 3:4]
    return a * (1 - al) + layer_rgba[..., :3] * al
