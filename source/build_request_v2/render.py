# Motion-graphics renderer for "The Request" (SAP & Oracle EBS) - my version.
# Usage: python3 render.py <out.mp4> [start_frame end_frame]   (or: still <t> <png>)
import sys, math, random, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
sys.path.insert(0, __import__("os").path.dirname(__file__))
from script import TL, TOTAL, cue, FPS, W, H

ASSETS = "/home/user/Saianu/source/assets"
FD = "/usr/share/fonts/opentype/inter/"

# ---------------------------------------------------------------- utilities
@functools.lru_cache(None)
def F(w, size):
    names = {"r": "Inter-Regular.otf", "m": "Inter-Medium.otf", "s": "Inter-SemiBold.otf",
             "b": "Inter-Bold.otf", "x": "InterDisplay-ExtraBold.otf", "d": "InterDisplay-Bold.otf",
             "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
             "monob": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"}
    n = names[w]
    path = n if n.startswith("/") else FD + n
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(FD + "Inter-Bold.otf", size)

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def eback(x, s=1.7):
    x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)
def lerp(a, b, x): return a + (b - a) * x
def lerpc(c1, c2, x): return tuple(int(lerp(a, b, x)) for a, b in zip(c1, c2))

RED = (238, 52, 44); RED2 = (255, 96, 70); BLUE = (0, 136, 207); BLUE2 = (64, 170, 255)
GOLD = (255, 196, 64); GREEN = (46, 204, 113); WHITE = (255, 255, 255); INK = (14, 18, 40)
MUTE = (150, 165, 200)

def paste(C, el, x, y, a=1.0, center=True):
    if el is None or a <= 0.003: return
    if center: x, y = x - el.width // 2, y - el.height // 2
    x, y = int(round(x)), int(round(y))
    m = el.getchannel("A")
    if a < 0.999:
        m = m.point(lambda v, a=a: int(v * a))
    C.paste(el.convert("RGB") if el.mode == "RGBA" else el, (x, y), m)


class BDraw(ImageDraw.ImageDraw):
    """RGBA-blending draw whose text() honours fill alpha (Pillow ignores it for text)."""
    def __init__(self, im):
        super().__init__(im, "RGBA"); self._C = im
    def text(self, xy, s, fill=None, font=None, anchor=None, **kw):
        if fill is None or len(fill) != 4 or fill[3] >= 255:
            return super().text(xy, s, fill=fill, font=font, anchor=anchor, **kw)
        a = fill[3] / 255.0
        if a <= 0.004: return
        x0, y0, x1, y1 = font.getbbox(s, anchor=anchor or "la")
        pad = 4
        im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((pad - x0, pad - y0), s, font=font, fill=tuple(fill[:3]) + (255,), anchor=anchor or "la")
        paste(self._C, im, xy[0] + x0 - pad, xy[1] + y0 - pad, a, center=False)

def scaled(el, s):
    if abs(s - 1) < 0.004: return el
    w, h = max(1, int(el.width * s)), max(1, int(el.height * s))
    return el.resize((w, h), Image.BILINEAR)

def glow(el, r=18, k=1.6):
    """element plus blurred halo (returns larger RGBA)"""
    pad = r * 3
    big = Image.new("RGBA", (el.width + 2 * pad, el.height + 2 * pad), (0, 0, 0, 0))
    big.paste(el, (pad, pad), el)
    halo = big.filter(ImageFilter.GaussianBlur(r))
    a = halo.getchannel("A").point(lambda v: min(255, int(v * k)))
    halo.putalpha(a)
    halo.alpha_composite(big)
    return halo

def text_img(s, font, fill=WHITE, pad=4, stroke=0):
    bb = font.getbbox(s, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), s, font=font, fill=fill, stroke_width=stroke)
    return im

def grad_text(s, font, c1, c2, pad=6):
    m = text_img(s, font, (255, 255, 255, 255), pad).getchannel("A")
    g = Image.new("RGBA", m.size)
    arr = np.zeros((m.height, m.width, 4), np.uint8)
    xs = np.linspace(0, 1, m.width)[None, :, None]
    arr[..., :3] = (np.array(c1)[None, None, :] * (1 - xs) + np.array(c2)[None, None, :] * xs).astype(np.uint8)
    arr[..., 3] = np.array(m)
    return Image.fromarray(arr, "RGBA")

def ss_layer(w, h, k=3):
    """supersampled drawing surface; call .done() to get antialiased RGBA"""
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    def done(): return im.resize((w, h), Image.LANCZOS)
    return im, d, done, k

@functools.lru_cache(None)
def panel(w, h, r=22, fill=(18, 24, 58, 235), outline=(255, 255, 255, 40), shadow=26, ow=2):
    pad = shadow * 2
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + shadow // 2, pad + w, pad + h + shadow // 2), r, fill=(0, 0, 0, 150))
        im = sh.filter(ImageFilter.GaussianBlur(shadow * 0.6))
    L, d, done, k = ss_layer(w, h)
    d.rounded_rectangle((0, 0, w * k - 1, h * k - 1), r * k, fill=fill, outline=outline, width=ow * k)
    im.alpha_composite(done(), (pad, pad))
    return im

@functools.lru_cache(None)
def pill(s, bg, fg=WHITE, size=26, w="b", padx=22, pady=11, outline=None):
    f = F(w, size)
    bb = f.getbbox(s)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = tw + 2 * padx, th + 2 * pady
    L, d, done, k = ss_layer(pw, ph)
    d.rounded_rectangle((0, 0, pw * k - 1, ph * k - 1), ph * k // 2, fill=bg,
                        outline=outline, width=(2 * k if outline else 0))
    im = done()
    ImageDraw.Draw(im).text((padx - bb[0], pady - bb[1]), s, font=f, fill=fg)
    return im

# ---------------------------------------------------------------- icons
@functools.lru_cache(None)
def icon_db(size, col, alpha=255):
    w, h = size, int(size * 1.15)
    L, d, done, k = ss_layer(w, h)
    W_, H_ = w * k, h * k
    eh = int(W_ * 0.28)
    c = col + (alpha,)
    dark = tuple(int(v * 0.6) for v in col) + (alpha,)
    d.rectangle((0, eh // 2, W_ - 1, H_ - eh // 2), fill=c)
    d.ellipse((0, H_ - eh - 1, W_ - 1, H_ - 1), fill=c)
    for i in (1, 2):
        y = eh // 2 + (H_ - eh) * i // 3
        d.arc((0, y - eh // 2, W_ - 1, y + eh // 2), 0, 180, fill=dark, width=4 * k)
    d.ellipse((0, 0, W_ - 1, eh), fill=tuple(min(255, int(v * 1.25 + 30)) for v in col) + (alpha,))
    return done()

@functools.lru_cache(None)
def icon_server(w, h, col, lit=True):
    L, d, done, k = ss_layer(w, h)
    W_, H_ = w * k, h * k
    d.rounded_rectangle((0, 0, W_ - 1, H_ - 1), 14 * k, fill=(16, 20, 40, 255), outline=col + (255,), width=3 * k)
    n = 7
    for i in range(n):
        y0 = int(H_ * 0.06 + i * H_ * 0.88 / n)
        y1 = y0 + int(H_ * 0.88 / n * 0.72)
        d.rounded_rectangle((W_ * 0.08, y0, W_ * 0.92, y1), 6 * k, fill=(30, 36, 66, 255))
        for j in range(3):
            cx = W_ * 0.16 + j * 14 * k
            d.ellipse((cx - 4 * k, (y0 + y1) / 2 - 4 * k, cx + 4 * k, (y0 + y1) / 2 + 4 * k),
                      fill=(col + (255,)) if lit else (70, 70, 90, 255))
        for j in range(4):
            x0 = W_ * 0.5 + j * 22 * k
            d.rectangle((x0, (y0 + y1) / 2 - 2 * k, x0 + 14 * k, (y0 + y1) / 2 + 2 * k), fill=(80, 90, 130, 255))
    return done()

@functools.lru_cache(None)
def icon_lock(size, col=RED):
    L, d, done, k = ss_layer(size, size)
    s = size * k
    d.arc((s * 0.25, s * 0.05, s * 0.75, s * 0.6), 180, 360, fill=WHITE + (255,), width=int(s * 0.09))
    d.line((s * 0.25 + s * 0.045, s * 0.33, s * 0.25 + s * 0.045, s * 0.5), fill=WHITE + (255,), width=int(s * 0.09))
    d.line((s * 0.75 - s * 0.045, s * 0.33, s * 0.75 - s * 0.045, s * 0.5), fill=WHITE + (255,), width=int(s * 0.09))
    d.rounded_rectangle((s * 0.12, s * 0.42, s * 0.88, s * 0.97), s * 0.1, fill=col + (255,))
    d.ellipse((s * 0.44, s * 0.58, s * 0.56, s * 0.7), fill=(30, 10, 10, 255))
    d.rectangle((s * 0.48, s * 0.66, s * 0.52, s * 0.82), fill=(30, 10, 10, 255))
    return done()

@functools.lru_cache(None)
def icon_person(size, col):
    L, d, done, k = ss_layer(size, int(size * 1.2))
    s = size * k
    d.ellipse((s * 0.3, 0, s * 0.7, s * 0.4), fill=col + (255,))
    d.rounded_rectangle((s * 0.1, s * 0.48, s * 0.9, s * 1.2), s * 0.3, fill=col + (255,))
    return done()

@functools.lru_cache(None)
def icon_check(size, bg=GREEN):
    L, d, done, k = ss_layer(size, size)
    s = size * k
    d.ellipse((0, 0, s - 1, s - 1), fill=bg + (255,))
    d.line([(s * 0.27, s * 0.52), (s * 0.44, s * 0.68), (s * 0.74, s * 0.34)], fill=WHITE + (255,), width=int(s * 0.1), joint="curve")
    return done()

@functools.lru_cache(None)
def icon_search(size, col=WHITE):
    L, d, done, k = ss_layer(size, size)
    s = size * k
    d.ellipse((s * 0.08, s * 0.08, s * 0.66, s * 0.66), outline=col + (255,), width=int(s * 0.11))
    d.line((s * 0.58, s * 0.58, s * 0.92, s * 0.92), fill=col + (255,), width=int(s * 0.13))
    return done()

@functools.lru_cache(None)
def icon_clock(size, col=WHITE):
    L, d, done, k = ss_layer(size, size)
    s = size * k
    d.ellipse((s * 0.06, s * 0.06, s * 0.94, s * 0.94), outline=col + (255,), width=int(s * 0.1))
    return done()

def draw_clock_hands(C, cx, cy, r, ang, col=WHITE):
    d = BDraw(C)
    d.line((cx, cy, cx + r * 0.75 * math.sin(ang), cy - r * 0.75 * math.cos(ang)), fill=col, width=3)
    d.line((cx, cy, cx + r * 0.45 * math.sin(ang / 12), cy - r * 0.45 * math.cos(ang / 12)), fill=col, width=4)

LOGO = Image.open(ASSETS + "/logo_white.png").convert("RGBA")
LOGO = LOGO.crop(LOGO.getbbox())
ICON = Image.open(ASSETS + "/icon.png").convert("RGBA")
ICON = ICON.crop(ICON.getbbox())

@functools.lru_cache(None)
def logo(width):
    return LOGO.resize((width, int(LOGO.height * width / LOGO.width)), Image.LANCZOS)

# ---------------------------------------------------------------- background
def _radial(cx, cy, c_in, c_out, rad, extra=()):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - cx) / rad) ** 2 + ((yy - cy) / (rad * 0.8)) ** 2)
    k = np.clip(d, 0, 1)[..., None] ** 1.3
    img = np.array(c_in, np.float32) * (1 - k) + np.array(c_out, np.float32) * k
    for (ex, ey, ec, er, ea) in extra:
        dd = np.sqrt((xx - ex) ** 2 + (yy - ey) ** 2) / er
        g = np.exp(-dd * dd * 2.2)[..., None] * ea
        img = img + np.array(ec, np.float32) * g
    return np.clip(img, 0, 255)

BG_RED = _radial(960, 420, (58, 12, 22), (6, 3, 9), 1300,
                 [(200, 300, (120, 20, 20), 500, 0.35), (1750, 800, (90, 15, 30), 600, 0.3)])
BG_BLUE = _radial(960, 420, (20, 46, 140), (3, 7, 26), 1300,
                  [(250, 250, (0, 90, 200), 520, 0.35), (1700, 850, (60, 30, 160), 650, 0.35)])
BG_RED_U8 = BG_RED.astype(np.uint8); BG_BLUE_U8 = BG_BLUE.astype(np.uint8)

def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    a = np.clip((d - 0.55) / 0.6, 0, 1) ** 1.6 * 200
    v = np.zeros((H, W, 4), np.uint8); v[..., 3] = a.astype(np.uint8)
    return Image.fromarray(v, "RGBA")
VIG = vignette()

@functools.lru_cache(None)
def bokeh(r, col):
    s = r * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r), fill=col + (255,))
    im = im.filter(ImageFilter.GaussianBlur(r * 0.35))
    return im

rng = random.Random(7)
PARTS = [dict(x=rng.uniform(0, W), y=rng.uniform(0, H), r=rng.choice([6, 9, 14, 22, 34]),
              vx=rng.uniform(-14, 14), vy=rng.uniform(-22, -4), a=rng.uniform(0.08, 0.3),
              ph=rng.uniform(0, 6.28)) for _ in range(46)]

def mood(t):
    """0 = problem (red), 1 = solution (blue)"""
    s3 = TL[2]["start"]
    return eio(prog(t, s3 - 0.1, s3 + 1.8))

def background(t):
    m = mood(t)
    if m <= 0.001: arr = BG_RED_U8
    elif m >= 0.999: arr = BG_BLUE_U8
    else: arr = (BG_RED * (1 - m) + BG_BLUE * m).astype(np.uint8)
    C = Image.fromarray(arr, "RGB")
    # problem tension: slow red pulse
    if m < 1:
        pulse = (0.5 + 0.5 * math.sin(t * 2 * math.pi * 0.9)) * (1 - m) * 0.10
        if pulse > 0.01:
            ov = Image.new("RGB", (W, H), (120, 0, 0))
            C = Image.blend(C, ov, pulse)
    pc = lerpc((255, 90, 70), (90, 170, 255), m)
    for p in PARTS:
        x = (p["x"] + p["vx"] * t) % (W + 200) - 100
        y = (p["y"] + p["vy"] * t) % (H + 200) - 100
        a = p["a"] * (0.7 + 0.3 * math.sin(t * 1.3 + p["ph"]))
        paste(C, bokeh(p["r"], pc if p["r"] > 10 else WHITE), x, y, a)
    return C

# ---------------------------------------------------------------- reusable pieces
def audit_card(stamp=None):
    w, h = 760, 330
    im = panel(w, h, 26, (247, 244, 238, 255), (255, 255, 255, 255), 30).copy()
    pad = (im.width - w) // 2
    d = ImageDraw.Draw(im)
    x0, y0 = pad + 44, pad + 38
    d.text((x0, y0), "G R O U P   A U D I T   R E Q U E S T", font=F("s", 17), fill=(120, 120, 130))
    ic = icon_clock(22, (60, 60, 70)); im.alpha_composite(ic, (pad + w - 190, y0 - 2))
    d.text((pad + w - 160, y0 - 1), "Due Friday", font=F("b", 19), fill=(40, 40, 50))
    d.text((x0, y0 + 46), "Invoices paid without a", font=F("d", 44), fill=INK)
    d.text((x0, y0 + 98), "goods receipt", font=F("d", 44), fill=INK)
    d.text((x0, y0 + 160), "FY 2021-22", font=F("b", 26), fill=(50, 50, 60))
    yb = y0 + 214
    for i, (s, c) in enumerate([("Oracle E-Business Suite", RED), ("SAP ECC", BLUE)]):
        bx = x0 + i * 360
        d.rounded_rectangle((bx, yb + 4, bx + 26, yb + 30), 5, outline=(150, 150, 160), width=2, fill=WHITE)
        p = pill(s, c + (255,), WHITE, 20, "b", 18, 9)
        im.alpha_composite(p, (bx + 38, yb))
    return im

AUDIT = audit_card()

def stamp_img(s, col, rot=-12, size=64):
    t = text_img(s, F("x", size), col + (255,), 18)
    w, h = t.width + 30, t.height + 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, w - 4, h - 4), 14, outline=col + (255,), width=6)
    im.alpha_composite(t, (15, 12))
    return im.rotate(rot, Image.BICUBIC, expand=True)

STAMP_FRIDAY = stamp_img("DUE FRIDAY", RED2)
STAMP_DONE = stamp_img("DONE ✓", GREEN, rot=-8, size=70)

def headline(C, s, y, a, size=78, col=WHITE, accent=None, x=W // 2):
    if a <= 0: return
    f = F("x", size)
    if accent:
        a1, a2 = s.split("|")
        t1 = text_img(a1, f, col + (255,)); t2 = text_img(a2, f, accent + (255,))
        im = Image.new("RGBA", (t1.width + t2.width - 8, max(t1.height, t2.height)), (0, 0, 0, 0))
        im.alpha_composite(t1, (0, 0)); im.alpha_composite(t2, (t1.width - 8, 0))
    else:
        im = text_img(s, f, col + (255,))
    paste(C, im, x, y + (1 - eo(a)) * 30, a)

# ---------------------------------------------------------------- scenes
def sc_request(C, t):
    L = TL[0]; T = t - L["s0"]
    # flying invoices in background
    r = random.Random(3)
    d = BDraw(C)
    for i in range(26):
        sp = r.uniform(30, 80)
        x = (r.uniform(0, W) + sp * T * r.choice([-1, 1])) % (W + 300) - 150
        y = (r.uniform(0, H) - sp * 0.6 * T) % (H + 300) - 150
        a = int(r.uniform(18, 45) * prog(T, 0, 1.5))
        ang = r.uniform(-0.6, 0.6) + T * r.uniform(-0.2, 0.2)
        w, h = 110, 140
        pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        pts = [(x + px * math.cos(ang) - py * math.sin(ang), y + px * math.sin(ang) + py * math.cos(ang)) for px, py in pts]
        d.polygon(pts, fill=(255, 220, 210, a))
        for k in range(4):
            yy = -h / 2 + 30 + k * 22
            p1 = (x + (-w / 2 + 16) * math.cos(ang) - yy * math.sin(ang), y + (-w / 2 + 16) * math.sin(ang) + yy * math.cos(ang))
            p2 = (x + (w / 2 - 16) * math.cos(ang) - yy * math.sin(ang), y + (w / 2 - 16) * math.sin(ang) + yy * math.cos(ang))
            d.line([p1, p2], fill=(255, 120, 100, a + 20), width=3)
    # top label: Monday clock
    a0 = eo(prog(T, 0.2, 1.0))
    paste(C, pill("MON  09:00", (255, 255, 255, 30), WHITE, 26, "b", 26, 12, (255, 255, 255, 80)), W // 2, 120, a0)
    ck = icon_clock(64, WHITE)
    paste(C, ck, W // 2, 205, a0)
    draw_clock_hands(C, W // 2, 205, 28, T * 2.6, (255, 255, 255, int(255 * a0)))
    # audit card drops in
    k = eback(prog(T, 1.0, 1.9))
    y = lerp(-300, 560, k)
    shake = 0
    ts = cue(0, 3) - L["s0"]
    if T > ts + 0.25:
        e = max(0, 1 - (T - ts - 0.25) / 0.5)
        shake = math.sin(T * 90) * 14 * e
    paste(C, AUDIT, W // 2 + shake, y)
    # "five years" counter tag
    t5 = cue(0, 1) - L["s0"]
    a5 = eo(prog(T, t5 + 1.2, t5 + 1.8))
    if a5 > 0:
        paste(C, pill("5 YEARS OF INVOICES", (255, 255, 255, 235), RED, 24, "x", 22, 12), W // 2 - 260, 360, a5)
    # stamp slam
    if T > ts + 0.05:
        p = prog(T, ts + 0.05, ts + 0.3)
        s = lerp(2.6, 1.0, eo(p))
        paste(C, scaled(STAMP_FRIDAY, s), W // 2 + 210 + shake, 640, min(1, p * 2))
        if p < 1:
            ov = Image.new("RGB", (W, H), (255, 40, 30))
            C.paste(Image.blend(C, ov, 0.25 * (1 - p)))

def towers(C, T, a, x_ora, x_sap, lit=1.0, glitch=0.0, locked=0.0, ycen=520):
    for (x, col, name, tables) in [(x_ora, RED, "Oracle E-Business Suite", ["AP_INVOICES_ALL", "RCV_TRANSACTIONS", "AP_CHECKS_ALL"]),
                                   (x_sap, BLUE, "SAP ECC", ["RBKP", "EKBE", "BSEG"])]:
        srv = icon_server(300, 470, col, lit > 0.5)
        flick = 1.0
        if glitch > 0:
            flick = 1 - glitch * (0.45 if math.sin(T * 37 + x) > 0.6 else 0)
        paste(C, srv, x, ycen, a * flick)
        paste(C, pill(name, col + (255,), WHITE, 24, "b"), x, ycen - 285, a)
        d = BDraw(C)
        for i, tb in enumerate(tables):
            aa = int(170 * a * (0.6 + 0.4 * math.sin(T * 5 + i * 2 + x)))
            d.text((x - 120, ycen + 270 + i * 30), tb, font=F("mono", 21), fill=(170, 190, 230, aa))
        if locked > 0:
            s = lerp(1.8, 1.0, eo(locked))
            paste(C, scaled(icon_lock(110, RED if col == RED else (60, 120, 220)), s), x, ycen - 10, min(1, locked * 2) * a)

def sc_legacy(C, t):
    L = TL[1]; T = t - L["s0"]
    k = eo(prog(T, 0.0, 1.2))
    # card shrinks to center top
    s = lerp(1.0, 0.42, k)
    paste(C, scaled(AUDIT, s), W // 2, lerp(560, 470, k), 1.0)
    tro = cue(1, 1) - L["s0"]
    ka = eo(prog(T, 0.4, 1.6))
    towers(C, T, ka, lerp(-300, 470, ka), lerp(W + 300, W - 470, ka), glitch=prog(T, cue(1, 3) - L["s0"], 99),
           locked=prog(T, cue(1, 2) - L["s0"] + 0.1, cue(1, 2) - L["s0"] + 0.5))
    # headline read-only
    tr = cue(1, 2) - L["s0"]
    a = eo(prog(T, tr, tr + 0.5))
    headline(C, "Read-only |since 2023", 120, a, 70, WHITE, (255, 140, 120))
    # cost meter
    tc = cue(1, 3) - L["s0"]
    ac = eo(prog(T, tc, tc + 0.5))
    if ac > 0:
        p = panel(400, 150, 20, (40, 8, 14, 235), (255, 90, 80, 160), 20)
        paste(C, p, W // 2, 725, ac)
        d = BDraw(C)
        d.text((W // 2, 687), "COST TO KEEP THEM RUNNING", font=F("b", 18), fill=(255, 170, 160, int(255 * ac)), anchor="mm")
        val = 40000 + (T - tc) * 61000
        d.text((W // 2 - 30, 740), "$%s" % format(int(val), ","), font=F("x", 54), fill=(255, 255, 255, int(255 * ac)), anchor="mm")
        # up arrow
        ax, ay = W // 2 + 145, 740 + math.sin(T * 6) * 5
        d.polygon([(ax, ay - 28), (ax - 20, ay), (ax - 8, ay), (ax - 8, ay + 22), (ax + 8, ay + 22), (ax + 8, ay), (ax + 20, ay)],
                  fill=(255, 80, 70, int(255 * ac)))
    # people vanish
    tp = cue(1, 4) - L["s0"]
    ap = eo(prog(T, tp - 0.2, tp + 0.4))
    if ap > 0:
        for i in range(6):
            x = W // 2 - 225 + i * 90
            fade = 1 - eo(prog(T, tp + 0.5 + i * 0.32, tp + 0.9 + i * 0.32)) if i != 2 else 1
            col = (255, 200, 190) if i == 2 else (200, 200, 220)
            paste(C, icon_person(52, col), x, 865, ap * fade)
        if T > tp + 2.4:
            paste(C, text_img("?", F("x", 46), (255, 200, 190, 255)), W // 2 - 45, 800, eo(prog(T, tp + 2.4, tp + 2.8)))

def sc_breath(C, t):
    L = TL[2]; T = t - L["s0"]
    # leftovers of problem fly away
    k = eio(prog(T, 0.0, 1.2))
    if k < 1:
        towers(C, T, 1 - k, 470 - k * 600, W - 470 + k * 600, lit=0)
        paste(C, scaled(AUDIT, 0.42 * (1 - k * 0.5)), W // 2, 470 - k * 200, 1 - k)
    # light sweep ring
    if 0.2 < T < 2.4:
        p = prog(T, 0.2, 2.4)
        d = BDraw(C)
        r = 60 + p * 1300
        d.ellipse((W / 2 - r, 470 - r, W / 2 + r, 470 + r), outline=(120, 190, 255, int(150 * (1 - p))), width=int(10 + 30 * (1 - p)))
    # logo reveal
    tl = cue(2, 1) - L["s0"]
    a = eo(prog(T, tl - 0.4, tl + 0.4))
    if a > 0:
        lg = GLOW_LOGO
        paste(C, scaled(lg, lerp(0.85, 1.0, a)), W // 2, 330, a)
        headline(C, "Solix CDP", 500, eo(prog(T, tl + 0.5, tl + 1.1)), 120, WHITE)
        d = BDraw(C)
        lw = 520 * eo(prog(T, tl + 0.9, tl + 1.6))
        d.rounded_rectangle((W / 2 - lw / 2, 585, W / 2 + lw / 2, 591), 3, fill=BLUE2 + (255,))
    ty = cue(2, 2) - L["s0"]
    ay = eo(prog(T, ty - 0.1, ty + 0.4))
    if ay > 0:
        n = int(round(20 * eo(prog(T, ty, ty + 1.6))))
        num = grad_text("%d+" % n, F("x", 150), (255, 255, 255), (140, 200, 255))
        yrs = text_img("years", F("d", 64), (190, 215, 255, 255))
        im = Image.new("RGBA", (num.width + yrs.width + 10, num.height), (0, 0, 0, 0))
        im.alpha_composite(num, (0, 0)); im.alpha_composite(yrs, (num.width + 10, num.height - yrs.height - 18))
        paste(C, im, W // 2, 705, ay)
        headline(C, "of enterprise application archiving", 815, eo(prog(T, ty + 0.6, ty + 1.2)), 38, (200, 220, 255))

def flow_dots(C, x0, y0, x1, y1, T, col, n=6, speed=0.6, a=1.0, size=7):
    d = BDraw(C)
    for i in range(n):
        p = (T * speed + i / n) % 1
        x, y = lerp(x0, x1, p), lerp(y0, y1, p) - math.sin(p * math.pi) * 30
        al = int(255 * a * math.sin(p * math.pi))
        d.ellipse((x - size, y - size, x + size, y + size), fill=col + (al,))

def sc_archive(C, t):
    L = TL[3]; T = t - L["s0"]
    d = BDraw(C)
    # divider
    dl = eo(prog(T, 0.1, 0.9))
    d.rectangle((W / 2 - 1, 540 - 380 * dl, W / 2 + 1, 540 + 380 * dl), fill=(200, 220, 255, 140))
    t_arch = cue(3, 1) - L["s0"]; t_ret = cue(3, 2) - L["s0"]; t_good = cue(3, 3) - L["s0"]
    for side, (cx, col, nm, sub, tgt) in enumerate([(W // 4 + 20, RED, "Oracle", "Oracle Validated Integration", "Oracle Cloud"),
                                                     (3 * W // 4 - 20, BLUE, "SAP", "Native to SAP's Archive Development Kit", "S/4HANA")]):
        a = eo(prog(T, 0.2 + side * 0.25, 0.8 + side * 0.25))
        # header "For X"
        f1 = text_img("For", F("x", 66)); p = pill(nm, col + (255,), WHITE, 58, "x", 26, 10)
        hd = Image.new("RGBA", (f1.width + p.width + 18, max(f1.height, p.height)), (0, 0, 0, 0))
        hd.alpha_composite(f1, (0, (hd.height - f1.height) // 2)); hd.alpha_composite(p, (f1.width + 18, 0))
        paste(C, hd, cx, 170 + (1 - a) * 30, a)
        paste(C, pill(sub, (255, 255, 255, 28), (220, 230, 255), 19, "s", 16, 8, (255, 255, 255, 70)), cx, 250, a)
        # archive card + retire card
        ac = eo(prog(T, t_arch - 0.3 + side * 0.15, t_arch + 0.3 + side * 0.15))
        ret_off = eo(prog(T, t_ret + side * 0.15, t_ret + 0.6 + side * 0.15))
        for j, label in enumerate(["Retire", "Archive"]):
            x = cx + (110 if j == 0 else -110)
            pa = a if j == 0 else ac
            pn = panel(190, 230, 22, (22, 28, 66, 240), col + (130,), 22)
            paste(C, pn, x, 470, pa)
            if j == 0:
                srv = icon_server(76, 112, col, ret_off < 0.5)
                paste(C, srv, x, 440, pa * (1 - 0.6 * ret_off))
            else:
                paste(C, icon_db(84, col), x, 445, pa)
            d.text((x, 545), label, font=F("b", 28), fill=(255, 255, 255, int(255 * pa * (1 - 0.4 * ret_off * (j == 0)))), anchor="mm")
        # data flow from legacy (retire card) into archive
        fa = ac * (1 - ret_off * 0.8)
        if fa > 0:
            flow_dots(C, cx + 110, 450, cx - 110, 450, T, lerpc(col, WHITE, 0.4), 7, 0.7, fa)
        if ret_off > 0:
            paste(C, pill("Switched off", (0, 0, 0, 160), (200, 255, 210), 18, "b", 14, 7, GREEN + (200,)), cx + 110, 610, ret_off)
            paste(C, pill("→ " + tgt, col + (255,), WHITE, 22, "b", 18, 9), cx + 110, 670, ret_off)
        g = eback(prog(T, t_good + side * 0.15, t_good + 0.45 + side * 0.15))
        if g > 0:
            paste(C, scaled(icon_check(78), max(0.01, g)), cx, 800, min(1, g))
            d.text((cx, 870), "Retired for good", font=F("b", 30), fill=(200, 255, 215, int(255 * min(1, g))), anchor="mm")
    # sparkles on "for good"
    if T > t_good:
        r = random.Random(11)
        for i in range(40):
            p = prog(T, t_good + r.uniform(0, 0.4), t_good + 1.6)
            if 0 < p < 1:
                ang = r.uniform(0, 6.28); dist = r.uniform(60, 300) * eo(p)
                cx = r.choice([W // 4 + 20, 3 * W // 4 - 20])
                x, y = cx + math.cos(ang) * dist, 800 + math.sin(ang) * dist * 0.6
                s = 6 * (1 - p)
                d.ellipse((x - s, y - s, x + s, y + s), fill=(lerpc(GOLD, WHITE, r.random())) + (int(255 * (1 - p)),))

def sc_policy(C, t):
    L = TL[4]; T = t - L["s0"]
    d = BDraw(C)
    t_big = cue(4, 2) - L["s0"]
    dim = eo(prog(T, t_big - 0.2, t_big + 0.4))
    srcs = [("Oracle Applications", RED, 300), ("SAP", BLUE, 420), ("IBM Mainframe", (120, 130, 170), 540), ("Every other application", (120, 130, 170), 660)]
    hub = (900, 480)
    for i, (nm, col, y) in enumerate(srcs):
        a = eo(prog(T, 0.1 + i * 0.15, 0.6 + i * 0.15))
        paste(C, pill(nm, col + (255,) if i < 2 else (40, 50, 90, 255), WHITE, 21, "b", 16, 8), 180, y, a)
        paste(C, icon_db(46, lerpc(col, WHITE, 0.15)), 380, y, a)
        # curve
        if a > 0:
            pts = []
            for k in range(30):
                u = k / 29
                x = lerp(410, hub[0] - 110, u)
                yy = lerp(y, hub[1], eio(u))
                pts.append((x, yy))
            d.line(pts, fill=lerpc(col, WHITE, 0.3) + (int(150 * a),), width=3)
            for j in range(4):
                p = (T * 0.55 + j / 4 + i * 0.13) % 1
                q = pts[int(p * 29)]
                d.ellipse((q[0] - 6, q[1] - 6, q[0] + 6, q[1] + 6), fill=(255, 255, 255, int(230 * a)))
    ah = eo(prog(T, 0.6, 1.2))
    paste(C, pill("Closed fiscal years", (255, 255, 255, 235), INK, 21, "b", 16, 9), hub[0] - 110, hub[1], ah)
    # archive panel
    ap = eo(prog(T, 0.8, 1.6))
    px, py = 1400, 480
    paste(C, panel(640, 520, 26, (16, 24, 66, 240), (110, 170, 255, 120), 30), px + (1 - ap) * 80, py, ap)
    if ap > 0:
        al = int(255 * ap)
        d.text((px - 280, py - 220), "S O L I X   A R C H I V E", font=F("b", 18), fill=(160, 190, 255, al))
        t_srch = cue(4, 1) - L["s0"]
        sa = eo(prog(T, t_srch - 0.2, t_srch + 0.4))
        d.rounded_rectangle((px - 280, py - 175, px + 280, py - 115), 30, fill=(255, 255, 255, int(30 + 200 * sa)))
        paste(C, icon_search(28, INK if sa > 0.5 else WHITE), px - 245, py - 145, max(0.4, sa) * ap)
        d.text((px - 215, py - 145), "Searchable", font=F("b", 26), fill=(INK if sa > 0.5 else WHITE) + (al,), anchor="lm")
        # rows fill in
        for r_ in range(6):
            ra = eo(prog(T, 1.4 + r_ * 0.35, 1.8 + r_ * 0.35)) * ap
            y = py - 80 + r_ * 50
            cols = [RED, BLUE, (140, 150, 190)]
            d.rounded_rectangle((px - 280, y, px - 140, y + 26), 6, fill=cols[r_ % 3] + (int(200 * ra),))
            d.rounded_rectangle((px - 125, y, px + 60, y + 26), 6, fill=(255, 255, 255, int(60 * ra)))
            d.rounded_rectangle((px + 75, y, px + 280, y + 26), 6, fill=(255, 255, 255, int(35 * ra)))
        for i, b in enumerate(["Retention policy", "Legal hold", "Purge when due"]):
            ba = eo(prog(T, t_srch + 0.5 + i * 0.3, t_srch + 0.9 + i * 0.3)) * ap
            paste(C, pill(b, (0, 136, 207, 255), WHITE, 18, "b", 14, 7), px - 190 + i * 190, py + 225, ba)
    # big 30-60% smaller
    if dim > 0:
        C.paste(Image.blend(C, Image.new("RGB", (W, H), (2, 6, 24)), 0.72 * dim))
        # shrinking database
        sh = lerp(1.0, 0.5, eio(prog(T, t_big + 0.2, t_big + 1.8)))
        db = icon_db(int(240 * sh), (0, 150, 230))
        paste(C, db, 470, 560 + (1 - sh) * 120, dim)
        dd = BDraw(C)
        dd.text((470, 800), "Databases", font=F("b", 40), fill=(200, 220, 255, int(255 * dim)), anchor="mm")
        lo = int(round(lerp(0, 30, eo(prog(T, t_big, t_big + 1.0)))))
        hi = int(round(lerp(0, 60, eo(prog(T, t_big, t_big + 1.3)))))
        big = GLOW_CACHE.get(("pct", lo, hi))
        if big is None:
            big = glow(grad_text("%d–%d%%" % (lo, hi), F("x", 200), (255, 214, 90), (255, 150, 60)), 16, 0.9)
            GLOW_CACHE[("pct", lo, hi)] = big
        paste(C, big, 1150, 480, dim)
        headline(C, "smaller", 660, eo(prog(T, t_big + 0.6, t_big + 1.1)), 110, WHITE, x=1150)

GLOW_CACHE = {}

def sc_datasense(C, t):
    L = TL[5]; T = t - L["s0"]
    d = BDraw(C)
    headline(C, "Data Sense", 110, eo(prog(T, 0.0, 0.6)), 80, WHITE)
    dl = eo(prog(T, 0.3, 1.0))
    d.rectangle((W / 2 - 1, 540 - 320 * dl, W / 2 + 1, 560 + 320 * dl), fill=(200, 220, 255, 110))
    t_morph = cue(5, 0) - L["s0"] + 2.0
    t_terms = cue(5, 1) - L["s0"]
    t_sweep = cue(5, 2) - L["s0"]
    terms = ["Invoice", "Goods receipt", "Payment"]
    for side, (cx, col, src, tabs) in enumerate([(W // 4 + 20, RED, "Oracle E-Business Suite", ["AP_INVOICES_ALL", "RCV_TRANSACTIONS", "AP_CHECKS_ALL"]),
                                                 (3 * W // 4 - 20, BLUE, "SAP ECC", ["RBKP", "EKBE", "BSEG"])]):
        a = eo(prog(T, 0.3, 0.9))
        paste(C, pill(src, col + (255,), WHITE, 20, "b", 16, 8), cx, 230, a)
        tri = [(cx, 360), (cx - 230, 650), (cx + 230, 650)]
        scat = [(cx - 160, 330), (cx - 130, 720), (cx + 150, 520)]
        r = random.Random(side)
        # lines of triangle (drawn after morph)
        lp = eo(prog(T, t_terms - 0.1, t_terms + 1.4))
        if lp > 0:
            gl = lerpc(GOLD, WHITE, 0.15)
            for (p0, p1) in [(tri[0], tri[1]), (tri[1], tri[2]), (tri[0], tri[2])]:
                x1, y1 = lerp(p0[0], p1[0], lp), lerp(p0[1], p1[1], lp)
                d.line((p0[0], p0[1], x1, y1), fill=gl + (90,), width=12)
                d.line((p0[0], p0[1], x1, y1), fill=gl + (255,), width=4)
                p = (T * 0.5) % 1
                if lp >= 1:
                    q = (lerp(p0[0], p1[0], p), lerp(p0[1], p1[1], p))
                    d.ellipse((q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7), fill=(255, 255, 255, 230))
        for i in range(3):
            m = eio(prog(T, t_morph + i * 0.25, t_morph + 0.9 + i * 0.25))
            jit = (1 - m) * 6
            x = lerp(scat[i][0], tri[i][0], m) + math.sin(T * 7 + i) * jit
            y = lerp(scat[i][1], tri[i][1], m) + math.cos(T * 6 + i) * jit
            # cryptic name (fading out, glitchy)
            ca = a * (1 - m)
            if ca > 0.01:
                txt = tabs[i]
                if math.sin(T * 23 + i * 3) > 0.85:
                    txt = "".join(rr if r.random() > 0.3 else "#" for rr in txt)
                im = text_img(txt, F("monob", 30), (170, 190, 235, 255))
                bg = panel(im.width + 30, im.height + 18, 18, (10, 14, 34, 220), (255, 255, 255, 50), 0)
                paste(C, bg, x, y, ca); paste(C, im, x, y, ca)
            if m > 0:
                pm = PILL_CACHE.get((terms[i], side))
                if pm is None:
                    pm = glow(pill(terms[i], (12, 14, 38, 255), WHITE, 32, "b", 30, 14, col + (255,)), 14, 1.1)
                    PILL_CACHE[(terms[i], side)] = pm
                paste(C, scaled(pm, lerp(0.7, 1.0, m)), x, y, m)
                d.text((x, y + 52), tabs[i], font=F("mono", 17), fill=(160, 180, 220, int(170 * m)), anchor="mm")
    # light sweep: dark data becomes readable
    if T > t_sweep:
        p = prog(T, t_sweep, t_sweep + 1.3)
        if p < 1:
            x = lerp(-300, W + 300, eio(p))
            sw = SWEEP
            paste(C, sw, x, H // 2, 0.55)
        headline(C, "Dark data → readable", 860, eo(prog(T, t_sweep + 0.2, t_sweep + 0.8)), 46, (255, 225, 140))

PILL_CACHE = {}
def _sweep():
    w = 360
    arr = np.zeros((H, w, 4), np.uint8)
    xs = np.linspace(-1, 1, w)
    a = np.exp(-xs * xs * 5) * 120
    arr[..., :3] = 255; arr[..., 3] = a[None, :].astype(np.uint8)
    return Image.fromarray(arr, "RGBA").rotate(-12, Image.BICUBIC, expand=True)
SWEEP = _sweep()

QUESTION = "Which FY 2021-22 invoices were paid without a goods receipt?"

def search_bar(C, T, y, typed, a, caret=True, width=1300):
    pn = panel(width, 88, 44, (255, 255, 255, 245), (150, 200, 255, 255), 24, 3)
    paste(C, pn, W // 2, y, a)
    x0 = W // 2 - width // 2 + 40
    paste(C, icon_search(34, (40, 60, 120)), x0 + 10, y, a)
    d = BDraw(C)
    d.text((x0 + 50, y), typed, font=F("m", 32), fill=INK + (int(255 * a),), anchor="lm")
    if caret and (int(T * 2.2) % 2 == 0):
        tw = F("m", 32).getlength(typed)
        d.rectangle((x0 + 52 + tw, y - 20, x0 + 55 + tw, y + 20), fill=(0, 110, 220, int(255 * a)))

def sc_ask(C, t):
    L = TL[6]; T = t - L["s0"]
    a = eo(prog(T, 0.0, 0.7))
    paste(C, scaled(AUDIT, 0.55), W // 2, lerp(140, 250, a), a)
    tq = cue(6, 1) - L["s0"]
    n = int(len(QUESTION) * clamp((T - tq + 0.2) / (L["dur"] - (tq - 0.25) - 0.9)))
    search_bar(C, T, 560, QUESTION[:n], eo(prog(T, 0.3, 0.9)))
    # sparkle "Ask in plain English"
    ha = eo(prog(T, 0.8, 1.4))
    paste(C, pill("Ask your archive in plain English", (255, 255, 255, 30), (210, 230, 255), 24, "s", 22, 10, (255, 255, 255, 80)), W // 2, 680, ha)

def result_card(title, col, total, rows, src):
    w, h = 720, 330
    im = panel(w, h, 24, (16, 22, 62, 245), (120, 170, 255, 110), 28).copy()
    pad = (im.width - w) // 2
    d = ImageDraw.Draw(im)
    x0, y0 = pad + 34, pad + 28
    d.text((x0, y0), "D A T A   A S K", font=F("b", 16), fill=(150, 180, 240))
    p = pill(title, col + (255,), WHITE, 17, "b", 14, 7)
    im.alpha_composite(p, (pad + w - 34 - p.width, y0 - 6))
    return im, (pad, x0, y0, w, rows, src, total)

ORA_ROWS = [("INV-21-0614", "14 Jun 2021", 416100), ("INV-21-1103", "3 Nov 2021", 382700), ("INV-22-0221", "21 Feb 2022", 449500)]
SAP_ROWS = [("5105004417", "22 Jul 2021", 624150), ("5105005298", "9 Oct 2021", 598800), ("5105006631", "16 Feb 2022", 649500)]

def inr(v):
    s = "%.2f" % v
    whole, dec = s.split(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        whole = ",".join(parts) + "," + tail
    return whole + "." + dec

CARD_ORA = result_card("Oracle E-Business Suite", RED, 1248300, ORA_ROWS, "Source: E-Business Suite Payables and Receiving")
CARD_SAP = result_card("SAP ECC", BLUE, 1872450, SAP_ROWS, "Source: SAP FI and MM documents")

def draw_result(C, card, cx, cy, a, cnt):
    im, (pad, x0, y0, w, rows, src, total) = card
    paste(C, im, cx, cy, a)
    if a <= 0: return
    ox, oy = cx - im.width // 2, cy - im.height // 2
    d = BDraw(C)
    al = int(255 * a)
    d.text((ox + x0, oy + y0 + 40), "3 invoices", font=F("b", 30), fill=(255, 255, 255, al))
    d.text((ox + x0 + 170, oy + y0 + 30), "₹" + inr(total * cnt), font=F("x", 46), fill=(255, 210, 90, al))
    yy = oy + y0 + 110
    for c, h in zip([0, 200, 470], ["DOCUMENT", "PAID ON", "AMOUNT (₹)"]):
        d.text((ox + x0 + c, yy), h, font=F("b", 14), fill=(130, 150, 200, al))
    for i, (doc, dt, amt) in enumerate(rows):
        ra = int(al * eo(clamp(cnt * 3 - i)))
        y = yy + 30 + i * 34
        d.text((ox + x0, y), doc, font=F("mono", 20), fill=(220, 230, 255, ra))
        d.text((ox + x0 + 200, y), dt, font=F("m", 20), fill=(220, 230, 255, ra))
        d.text((ox + x0 + 650, y), inr(amt), font=F("mono", 20), fill=(220, 230, 255, ra), anchor="ra")
    d.text((ox + x0, yy + 145), "↳ " + src, font=F("m", 15), fill=(140, 160, 210, al))
    d.text((ox + x0 + 650, yy + 145), "SAMPLE DATA", font=F("b", 13), fill=(120, 140, 190, al), anchor="ra")

def sc_answer(C, t):
    L = TL[7]; T = t - L["s0"]
    paste(C, scaled(AUDIT, 0.55), W // 2, 250, 1 - eo(prog(T, 0, 0.5)))
    k = eio(prog(T, 0.0, 0.7))
    search_bar(C, T, lerp(560, 150, k), QUESTION, 1.0, caret=False)
    for i, card in enumerate([CARD_ORA, CARD_SAP]):
        a = eo(prog(T, 0.4 + i * 0.2, 1.1 + i * 0.2))
        cnt = eo(prog(T, 0.6 + i * 0.2, 2.2 + i * 0.2))
        draw_result(C, card, W // 2 - 400 + i * 800, 470 + (1 - a) * 60, a, cnt)
    for i, b in enumerate(["✓  Cites its source", "✓  Permission-checked", "✓  Audit-logged"]):
        tb = cue(7, 1) - L["s0"] + (0 if i == 0 else (cue(7, 2) - cue(7, 1)) * (0.0 if i == 1 else 0.0) + (0.9 if i == 1 else 2.2))
        ba = eback(prog(T, tb, tb + 0.4))
        if ba > 0:
            pb = pill(b, (255, 255, 255, 240), (0, 90, 170), 26, "b", 24, 12)
            paste(C, scaled(pb, max(0.05, ba)), W // 2 - 400 + i * 400, 780, min(1, ba))

def sc_relief(C, t):
    L = TL[8]; T = t - L["s0"]
    a = eo(prog(T, 0.0, 0.6))
    paste(C, scaled(AUDIT, lerp(0.55, 0.8, a)), W // 2, lerp(250, 320, a), a)
    ts = 0.5
    p = prog(T, ts, ts + 0.3)
    if p > 0:
        paste(C, scaled(STAMP_DONE, lerp(2.4, 1.0, eo(p))), W // 2 + 230, 410, min(1, p * 2))
        paste(C, pill("Sent to auditors · Monday", (46, 204, 113, 255), WHITE, 22, "b", 18, 9), W // 2, 500, eo(prog(T, ts + 0.5, ts + 1.0)))
    th = cue(8, 2) - L["s0"]
    ha = eo(prog(T, th - 0.3, th + 0.3))
    if ha > 0:
        headline(C, "Not dead weight.", 590, eo(prog(T, cue(8, 1) - L["s0"], cue(8, 1) - L["s0"] + 0.5)), 54, (190, 210, 255))
        paste(C, scaled(GLOW_AI, lerp(0.8, 1.0, ha)), W // 2, 720, ha)
    # confetti
    tc = cue(8, 2) - L["s0"]
    if T > tc:
        r = random.Random(5)
        d = BDraw(C)
        for i in range(140):
            t0 = tc + r.uniform(0, 0.3)
            pt = T - t0
            if pt < 0: continue
            vx = r.uniform(-700, 700); vy = r.uniform(-1100, -400)
            x = W / 2 + vx * pt; y = 720 + vy * pt + 900 * pt * pt
            if y > H + 20: continue
            col = r.choice([GOLD, BLUE2, RED2, GREEN, WHITE])
            ang = pt * r.uniform(4, 10)
            s = r.uniform(6, 12)
            pts = [(x + s * math.cos(ang + k * math.pi / 2) * (1 if k % 2 == 0 else 0.45),
                    y + s * math.sin(ang + k * math.pi / 2) * (1 if k % 2 == 0 else 0.45)) for k in range(4)]
            d.polygon(pts, fill=col + (230,))

def sc_close(C, t):
    L = TL[9]; T = t - L["s0"]
    a = eo(prog(T, 0.0, 0.8))
    paste(C, scaled(GLOW_LOGO, lerp(0.9, 1.0, a)), W // 2, 250, a)
    headline(C, "Solix CDP. |Built for enterprise applications.", 440, eo(prog(T, 0.3, 0.9)), 64, WHITE, (140, 195, 255))
    d = BDraw(C)
    lw = 900 * eo(prog(T, 0.8, 1.6))
    d.rounded_rectangle((W / 2 - lw / 2, 492, W / 2 + lw / 2, 497), 3, fill=BLUE2 + (220,))
    tp = cue(9, 1) - L["s0"]
    for i, (s, c) in enumerate([("Oracle Applications", RED), ("SAP", BLUE)]):
        pa = eback(prog(T, tp - 0.2 + i * 0.2, tp + 0.3 + i * 0.2))
        if pa > 0:
            pp = pill(s, c + (255,), WHITE, 34, "x", 34 if i == 0 else 80, 14)
            paste(C, scaled(pp, max(0.05, pa)), W // 2 - 190 + i * 380, 575, min(1, pa))
    ma = eo(prog(T, tp + 0.6, tp + 1.2))
    d.text((W // 2, 665), "IBM Mainframe  ·  Dynamics 365  ·  Baan  ·  Salesforce  ·  and many more",
           font=F("m", 30), fill=(180, 200, 240, int(255 * ma)), anchor="mm")
    tb = cue(9, 2) - L["s0"]
    ba = eo(prog(T, tb - 0.2, tb + 0.4))
    if ba > 0:
        pulse = 1 + 0.035 * math.sin(T * 5) * prog(T, tb + 0.5, tb + 1)
        btn = BOOTH_BTN
        paste(C, scaled(btn, pulse), W // 2, 790, ba)
    da = eo(prog(T, 1.5, 2.5))
    d.text((W // 2, 1015), "SAP, SAP ECC and SAP S/4HANA are trademarks or registered trademarks of SAP SE. Oracle and E-Business Suite are trademarks or registered trademarks of Oracle and/or its affiliates.",
           font=F("r", 14), fill=(130, 150, 200, int(200 * da)), anchor="mm")
    d.text((W // 2, 1036), "IBM, Dynamics 365, Baan and Salesforce are trademarks of their respective owners. Figures shown are sample data.",
           font=F("r", 14), fill=(130, 150, 200, int(200 * da)), anchor="mm")

GLOW_LOGO = glow(logo(620), 26, 0.7)
GLOW_AI = glow(grad_text("AI-activated", F("x", 150), (255, 220, 100), (255, 160, 60)), 22, 1.0)
BOOTH_BTN = glow(pill("Talk to us at the booth  →", (12, 16, 48, 255), WHITE, 38, "b", 40, 20, (150, 200, 255, 255)), 16, 0.9)

SCENES = [sc_request, sc_legacy, sc_breath, sc_archive, sc_policy, sc_datasense, sc_ask, sc_answer, sc_relief, sc_close]

# ---------------------------------------------------------------- overlays
def subtitles(C, t):
    for L in TL:
        n = len(L["chunks"])
        for ci, ch in enumerate(L["chunks"]):
            last = ci == n - 1
            end = ch["end"] + (0.25 if last else 0)
            if ch["start"] - 0.05 <= t < end:
                a = eo(prog(t, ch["start"] - 0.05, ch["start"] + 0.12)) if ci == 0 else 1.0
                if last: a = min(a, 1 - prog(t, end - 0.2, end))
                col = (255, 120, 105) if L["spk"] == "F" else (110, 185, 255)
                key = ("sub", ch["text"], L["spk"])
                im = SUB_CACHE.get(key)
                if im is None:
                    f = F("s", 36)
                    txt = text_img(ch["text"], f, WHITE + (255,), 6)
                    sh = Image.new("RGBA", (txt.width + 60, txt.height + 40), (0, 0, 0, 0))
                    sh.alpha_composite(txt, (30, 20))
                    blur = sh.filter(ImageFilter.GaussianBlur(10))
                    ba = blur.getchannel("A").point(lambda v: min(255, v * 3))
                    shadow = Image.new("RGBA", sh.size, (0, 0, 0, 255)); shadow.putalpha(ba)
                    shadow.alpha_composite(sh)
                    # speaker marker
                    tag = pill("●  " + ("FINANCE LEAD" if L["spk"] == "F" else "SOLIX"), (0, 0, 0, 140), col, 17, "b", 14, 6)
                    im = Image.new("RGBA", (max(shadow.width, tag.width), shadow.height + tag.height), (0, 0, 0, 0))
                    im.alpha_composite(tag, ((im.width - tag.width) // 2, 0))
                    im.alpha_composite(shadow, ((im.width - shadow.width) // 2, tag.height - 8))
                    SUB_CACHE[key] = im
                paste(C, im, W // 2, 985, a)
SUB_CACHE = {}

def corner(C, t):
    m = mood(t)
    if m > 0.5:
        paste(C, logo(170), W - 140, 60, eo(prog(m, 0.5, 1)) * (1 - prog(t, TL[9]["s0"], TL[9]["s0"] + 0.5)))
    else:
        # countdown clock for the problem act
        a = (1 - m * 2) * prog(t, 0.6, 1.4)
        paste(C, pill("AUDIT DUE: FRIDAY", (255, 60, 50, 60), (255, 190, 180), 18, "b", 16, 8, (255, 90, 80, 160)), 150, 58, a)

def frame(t):
    C = background(t)
    for i, L in enumerate(TL):
        if L["s0"] - 0.35 <= t < L["s1"] + 0.35:
            # crossfade between scenes
            sa = eo(prog(t, L["s0"] - 0.35, L["s0"] + 0.15)) if i > 0 else 1
            sb = 1 - eo(prog(t, L["s1"] - 0.15, L["s1"] + 0.35)) if i < len(TL) - 1 else 1
            a = min(sa, sb)
            if a <= 0: continue
            if a >= 0.999:
                SCENES[i](C, t)
            else:
                base = C.copy()
                SCENES[i](C, t)
                C = Image.blend(base, C, a)
    # camera drift
    z = 1.0 + 0.025 * (0.5 + 0.5 * math.sin(t * 0.21))
    if z > 1.001:
        cw, ch = W / z, H / z
        ox = clamp((W - cw) / 2 + math.sin(t * 0.17) * 8, 0, W - cw)
        oy = clamp((H - ch) / 2 + math.cos(t * 0.13) * 6, 0, H - ch)
        C = C.resize((W, H), Image.BILINEAR, box=(ox, oy, ox + cw, oy + ch))
    C.paste(VIG.convert("RGB"), (0, 0), VIG.getchannel("A"))
    corner(C, t)
    subtitles(C, t)
    # fade in / out
    f = min(prog(t, 0, 0.6), 1 - prog(t, TOTAL - 0.9, TOTAL - 0.05))
    if f < 1:
        C = Image.blend(Image.new("RGB", (W, H)), C, max(0, f))
    return C

if __name__ == "__main__":
    if sys.argv[1] == "still":
        frame(float(sys.argv[2])).save(sys.argv[3]); sys.exit()
    out = sys.argv[1]
    n = int(math.ceil(TOTAL * FPS))
    f0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    f1 = int(sys.argv[3]) if len(sys.argv) > 3 else n
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(f0, min(f1, n)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
