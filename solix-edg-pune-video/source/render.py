"""Motion-graphics renderer for the Solix EDG Healthcare & Pharma video.
Clean dark-blue background (smooth gradient, no grid or background lines).
Usage: python3 render.py <worker_index> <worker_count> [--still t1,t2,...]
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1920, 1080, 30
TL = json.load(open(os.path.join(HERE, "vo", "timeline.json")))
TOTAL = TL["total"]
LN = {l["id"]: l for l in TL["lines"]}
ORDER = [l["id"] for l in TL["lines"]]

# ---------------------------------------------------------------- palette
WHITE = (240, 245, 252)
MUTED = (148, 168, 201)
DIM = (92, 112, 148)
RED = (230, 36, 48)
TEAL = (26, 188, 178)
AMBER = (247, 168, 38)
GREEN = (52, 206, 120)
CARD = (17, 37, 77)
CARD_HI = (24, 52, 104)
SLATE = (34, 44, 62)
SLATE_HI = (46, 58, 80)
BORDER = (52, 84, 140)

FONT_DIR = "/usr/share/fonts/opentype/inter"
FW = {"r": "Inter-Regular.otf", "m": "Inter-Medium.otf", "s": "Inter-SemiBold.otf",
      "b": "Inter-Bold.otf", "x": "Inter-ExtraBold.otf", "d": "InterDisplay-Bold.otf"}
_fc = {}
def F(size, w="m"):
    k = (int(size), w)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FONT_DIR, FW[w]), int(size))
    return _fc[k]

# ---------------------------------------------------------------- easing / timing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):
    x = clamp(x); return x * x * (3 - 2 * x)
def eout(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.4; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def prog(t, t0, d=0.45): return eout((t - t0) / d)
def lerp(a, b, k): return a + (b - a) * k
def lerpc(c1, c2, k): return tuple(int(lerp(a, b, k)) for a, b in zip(c1, c2))

def S(i): return LN[i]["start"]
def E(i): return LN[i]["end"]
def wt(lid, word, occ=0):
    """approximate time a word is spoken, by character position in the caption"""
    l = LN[lid]; txt = l["text"].lower(); idx = -1
    for _ in range(occ + 1):
        idx = txt.find(word.lower(), idx + 1)
    if idx < 0: idx = 0
    return l["start"] + (l["end"] - l["start"]) * (idx / len(txt)) * 0.97

# ---------------------------------------------------------------- background (smooth, no lines)
def make_bg(center, edge, glow=None):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W * 0.5) / (W * 0.75)) ** 2 + ((y - H * 0.42) / (H * 0.85)) ** 2)
    k = np.clip(d, 0, 1)[..., None] ** 1.4
    img = np.array(center, np.float32) * (1 - k) + np.array(edge, np.float32) * k
    if glow is not None:
        g = np.exp(-(((x - W * 0.5) / (W * 0.35)) ** 2 + ((y - H * 0.5) / (H * 0.45)) ** 2))[..., None]
        img = img + np.array(glow, np.float32) * g
    # tiny dither so the gradient never bands
    img += np.random.default_rng(3).uniform(-1.2, 1.2, img.shape)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

BG_WARM = make_bg((14, 38, 86), (4, 12, 32), (6, 10, 20))
BG_COOL = make_bg((20, 32, 56), (6, 10, 22))

def mood(t):
    """1 = problem beats (cool, desaturated), 0 = full Solix palette"""
    segs = [(S("hc1") - 0.3, S("hc3") - 0.2), (S("ph1") - 0.3, S("ph3") - 0.2)]
    m = 0.0
    for a, b in segs:
        m = max(m, ease((t - a) / 0.8) * (1 - ease((t - b) / 0.8)))
    return m

# ---------------------------------------------------------------- drawing context
class Ctx:
    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img, "RGBA")
        self.a = 1.0
    def c(self, col, a=1.0):
        return (col[0], col[1], col[2], int(255 * clamp(a * self.a)))
    def rect(self, box, fill, a=1.0, r=18, outline=None, oa=1.0, w=2):
        x0, y0, x1, y1 = box
        if x1 <= x0 or y1 <= y0: return
        self.d.rounded_rectangle(box, radius=min(r, (x1 - x0) / 2, (y1 - y0) / 2), fill=self.c(fill, a) if fill else None,
                                 outline=self.c(outline, oa * a) if outline else None, width=w)
    def text(self, xy, s, size, col=WHITE, a=1.0, w="m", anchor="la"):
        if a * self.a <= 0.01: return
        self.d.text(xy, s, font=F(size, w), fill=self.c(col, a), anchor=anchor)
    def tw(self, s, size, w="m"):
        return self.d.textlength(s, font=F(size, w))
    def circle(self, cx, cy, r, fill=None, a=1.0, outline=None, w=3):
        self.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=self.c(fill, a) if fill else None,
                       outline=self.c(outline, a) if outline else None, width=w)
    def line(self, pts, col, a=1.0, w=3):
        self.d.line(pts, fill=self.c(col, a), width=w, joint="curve")
    def poly(self, pts, col, a=1.0):
        self.d.polygon(pts, fill=self.c(col, a))

# ---------------------------------------------------------------- icons
def ic_check(c, cx, cy, r, col=GREEN, a=1.0, k=1.0):
    c.circle(cx, cy, r, fill=col, a=a)
    p = [(cx - r * .45, cy + r * .02), (cx - r * .12, cy + r * .35), (cx + r * .48, cy - r * .32)]
    if k < 1:
        if k < .5: p = [p[0], (lerp(p[0][0], p[1][0], k * 2), lerp(p[0][1], p[1][1], k * 2))]
        else: p = [p[0], p[1], (lerp(p[1][0], p[2][0], (k - .5) * 2), lerp(p[1][1], p[2][1], (k - .5) * 2))]
    c.line(p, WHITE, a, max(3, int(r * .2)))

def ic_cross(c, cx, cy, r, col=RED, a=1.0):
    c.circle(cx, cy, r, fill=col, a=a)
    q = r * .38; w = max(3, int(r * .2))
    c.line([(cx - q, cy - q), (cx + q, cy + q)], WHITE, a, w)
    c.line([(cx - q, cy + q), (cx + q, cy - q)], WHITE, a, w)

def ic_lock(c, cx, cy, s, col, a=1.0, open_=0.0):
    c.d.arc((cx - s * .32, cy - s * .62 - open_ * s * .25, cx + s * .32, cy + s * .02 - open_ * s * .25), 180, 360,
            fill=c.c(col, a), width=max(3, int(s * .1)))
    c.line([(cx - s * .32 + s * .05 - 1, cy - s * .3 - open_ * s * .25), (cx - s * .32 + s * .05 - 1, cy - s * .05)], col, a, max(3, int(s * .1)))
    c.line([(cx + s * .32 - s * .05, cy - s * .3), (cx + s * .32 - s * .05, cy - s * .05)], col, a, max(3, int(s * .1)))
    c.rect((cx - s * .45, cy - s * .1, cx + s * .45, cy + s * .55), col, a, r=int(s * .1))
    c.circle(cx, cy + s * .2, s * .08, fill=(10, 20, 40), a=a)

def ic_warn(c, cx, cy, s, col=AMBER, a=1.0):
    c.poly([(cx, cy - s * .55), (cx + s * .6, cy + s * .48), (cx - s * .6, cy + s * .48)], col, a)
    c.text((cx, cy + s * .12), "!", int(s * .62), (30, 20, 0), a, "x", "mm")

def ic_hospital(c, cx, cy, s, a=1.0, col=TEAL):
    c.rect((cx - s * .5, cy - s * .38, cx + s * .5, cy + s * .5), col, a, r=int(s * .1))
    c.rect((cx - s * .07, cy - s * .25, cx + s * .07, cy + s * .2), WHITE, a, r=2)
    c.rect((cx - s * .22, cy - s * .1, cx + s * .22, cy + s * .05), WHITE, a, r=2)

def ic_flask(c, cx, cy, s, a=1.0, col=(120, 150, 255)):
    c.rect((cx - s * .12, cy - s * .5, cx + s * .12, cy - s * .1), col, a, r=3)
    c.poly([(cx - s * .12, cy - s * .12), (cx + s * .12, cy - s * .12), (cx + s * .48, cy + s * .48), (cx - s * .48, cy + s * .48)], col, a)
    c.poly([(cx - s * .3, cy + s * .2), (cx + s * .3, cy + s * .2), (cx + s * .44, cy + s * .44), (cx - s * .44, cy + s * .44)], WHITE, a * .5)

def ic_clip(c, cx, cy, s, a=1.0, col=(255, 140, 90)):
    c.rect((cx - s * .4, cy - s * .45, cx + s * .4, cy + s * .5), col, a, r=int(s * .08))
    c.rect((cx - s * .18, cy - s * .55, cx + s * .18, cy - s * .38), WHITE, a, r=4)
    for i in range(3):
        y = cy - s * .18 + i * s * .2
        c.line([(cx - s * .25, y), (cx - s * .15, y + s * .06), (cx - s * .02, y - s * .07)], WHITE, a, max(2, int(s * .06)))
        c.line([(cx + s * .05, y), (cx + s * .28, y)], WHITE, a * .8, max(2, int(s * .05)))

def ic_spark(c, cx, cy, s, col=WHITE, a=1.0):
    pts = []
    for i in range(8):
        ang = i * math.pi / 4; r = s if i % 2 == 0 else s * .28
        pts.append((cx + r * math.cos(ang - math.pi / 2), cy + r * math.sin(ang - math.pi / 2)))
    c.poly(pts, col, a)

def ic_doc(c, cx, cy, s, col=WHITE, a=1.0, lines=3):
    c.rect((cx - s * .38, cy - s * .5, cx + s * .38, cy + s * .5), col, a, r=int(s * .08))
    for i in range(lines):
        c.line([(cx - s * .22, cy - s * .22 + i * s * .2), (cx + s * .22, cy - s * .22 + i * s * .2)], CARD, a, max(2, int(s * .06)))

def ic_box(c, cx, cy, s, col, a=1.0):
    c.rect((cx - s * .5, cy - s * .38, cx + s * .5, cy - s * .12), col, a, r=4)
    c.rect((cx - s * .42, cy - s * .08, cx + s * .42, cy + s * .48), col, a, r=4)
    c.rect((cx - s * .14, cy + s * .04, cx + s * .14, cy + s * .14), (10, 20, 40), a, r=3)

def ic_snow(c, cx, cy, s, col, a=1.0):
    for k in range(3):
        ang = k * math.pi / 3
        dx, dy = math.cos(ang) * s * .5, math.sin(ang) * s * .5
        c.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], col, a, max(3, int(s * .1)))
    c.circle(cx, cy, s * .12, fill=col, a=a)

def ic_bin(c, cx, cy, s, col, a=1.0):
    c.rect((cx - s * .45, cy - s * .42, cx + s * .45, cy - s * .3), col, a, r=3)
    c.rect((cx - s * .12, cy - s * .52, cx + s * .12, cy - s * .4), col, a, r=3)
    c.poly([(cx - s * .38, cy - s * .25), (cx + s * .38, cy - s * .25), (cx + s * .3, cy + s * .5), (cx - s * .3, cy + s * .5)], col, a)

def ic_eye(c, cx, cy, s, col, a=1.0):
    c.d.ellipse((cx - s * .5, cy - s * .28, cx + s * .5, cy + s * .28), outline=c.c(col, a), width=max(3, int(s * .08)))
    c.circle(cx, cy, s * .14, fill=col, a=a)

def ic_person(c, cx, cy, s, col, a=1.0):
    c.circle(cx, cy - s * .2, s * .2, fill=col, a=a)
    c.d.pieslice((cx - s * .38, cy + s * .02, cx + s * .38, cy + s * .7), 180, 360, fill=c.c(col, a))

def ic_clock(c, cx, cy, r, t, col, a=1.0, speed=1.0):
    c.circle(cx, cy, r, outline=col, a=a, w=max(3, int(r * .1)))
    ang = t * speed * 2 * math.pi
    c.line([(cx, cy), (cx + r * .7 * math.sin(ang), cy - r * .7 * math.cos(ang))], col, a, max(3, int(r * .09)))
    ang2 = ang / 12
    c.line([(cx, cy), (cx + r * .45 * math.sin(ang2), cy - r * .45 * math.cos(ang2))], col, a, max(3, int(r * .11)))
    c.circle(cx, cy, r * .09, fill=col, a=a)

# ---------------------------------------------------------------- shared components
def wordmark(c, cx, cy, size, a=1.0, sub=None, sub_a=1.0):
    """Solix wordmark in house typography (text lockup, not a reproduced logo)"""
    s = "SOLIX"
    tw = c.tw(s, size, "x") + size * 0.08 * (len(s) - 1)
    x = cx - tw / 2
    for ch in s:
        c.text((x, cy), ch, size, WHITE, a, "x", "ls")
        x += c.tw(ch, size, "x") + size * 0.08
    c.circle(x + size * 0.1, cy - size * 0.08, size * 0.09, fill=RED, a=a)
    if sub:
        c.text((cx, cy + size * 0.55), sub, int(size * 0.32), MUTED, sub_a, "m", "mm")

def section_tag(c, label, col, a):
    if a <= 0.01: return
    w = c.tw(label, 22, "b") + 44
    c.rect((60, 52, 60 + w, 96), col, a * .95, r=22)
    c.text((60 + w / 2, 74), label, 22, WHITE, a, "b", "mm")

def super_text(c, s, y, a, size=40, col=WHITE):
    if a <= 0.01: return
    c.text((W / 2, y), s, size, col, a, "s", "mm")

def edg_band(c, x0, x1, y, h, k, a=1.0, labels=None, glow=True):
    """red Solix EDG band sliding in from the left (k = 0..1)"""
    if k <= 0: return
    xe = lerp(x0, x1, eout(k))
    if glow:
        for g in range(4, 0, -1):
            c.rect((x0 - g * 6, y - g * 6, xe + g * 6, y + h + g * 6), RED, a * 0.05, r=h // 2 + g * 6)
    c.rect((x0, y, xe, y + h), RED, a, r=h // 2)
    lab_a = a * ease((k - .5) / .4)
    c.text((x0 + 34, y + h / 2), "Solix EDG", int(h * .45), WHITE, lab_a, "b", "lm")
    if labels:
        xs = x0 + 34 + c.tw("Solix EDG", int(h * .45), "b") + 50
        span = (x1 - 40) - xs
        n = len(labels)
        for i, lb in enumerate(labels):
            c.text((xs + span * (i + .5) / n, y + h / 2), lb, int(h * .32), (255, 225, 225), lab_a, "m", "mm")

def card(c, box, title=None, a=1.0, fill=CARD, border=BORDER, r=22):
    c.rect(box, fill, a, r=r, outline=border, oa=.9)
    if title:
        c.text((box[0] + 28, box[1] + 30), title, 22, MUTED, a, "s", "lm")

# ---------------------------------------------------------------- scenes
# each scene: fn(c, t) drawn with c.a set by the scene envelope

def sc_title(c, t):
    k = prog(t, 0.15, 0.9)
    size = int(lerp(150, 170, ease(t / 3)))
    wordmark(c, W / 2, H / 2 + 20, size, a=k)
    sub_k = prog(t, 0.8, 0.7)
    c.text((W / 2, H / 2 + 95 + (1 - sub_k) * 20), "Enterprise Data Governance", 46, MUTED, sub_k, "m", "mm")
    lk = prog(t, 1.2, 0.9)
    c.rect((W / 2 - 220 * lk, H / 2 + 150, W / 2 + 220 * lk, H / 2 + 156), RED, lk, r=3)

COLS = [("Hospitals", "Patient file", ic_hospital, TEAL),
        ("Pharma", "Batch record", ic_flask, (120, 150, 255)),
        ("Clinical research", "Trial master file", ic_clip, (255, 140, 90))]

def draw_stack(c, cx, cy, label, a, col, scale=1.0):
    for j in range(3, -1, -1):
        off = j * 12 * scale
        c.rect((cx - 120 * scale + off, cy - 70 * scale - off, cx + 120 * scale + off, cy + 70 * scale - off),
               CARD_HI if j == 0 else CARD, a * (1 - j * .18), r=int(14 * scale), outline=BORDER, oa=.7)
    c.rect((cx - 120 * scale, cy - 70 * scale, cx - 108 * scale, cy + 70 * scale), col, a, r=int(6 * scale))
    for i in range(3):
        c.rect((cx - 90 * scale, cy - 40 * scale + i * 26 * scale, cx + (70 - i * 30) * scale, cy - 32 * scale + i * 26 * scale), MUTED, a * .5, r=3)
    c.text((cx, cy + 42 * scale), label, int(24 * scale), WHITE, a, "s", "mm")

def sc_records(c, t):
    t0 = S("records")
    for i, (name, rec, icon, col) in enumerate(COLS):
        k = prog(t, t0 + 0.1 + i * 0.35, 0.7)
        cx = 480 + i * 480
        dy = (1 - k) * 80
        c.circle(cx, 270 + dy, 88, fill=CARD, a=k, outline=col, w=4)
        icon(c, cx, 268 + dy, 92, a=k, col=col)
        c.text((cx, 400 + dy), name, 40, WHITE, k, "b", "mm")
        draw_stack(c, cx, 560 + dy * 1.4, rec, k, col)
    # who records answer to
    for j, (wd, lab) in enumerate([("patients", "Patients"), ("regulators", "Regulators"), ("auditors", "Auditors")]):
        k = prog(t, wt("records", wd) - 0.1, 0.4)
        x = 690 + j * 270
        c.rect((x - 115, 735 + (1 - k) * 25, x + 115, 795 + (1 - k) * 25), RED if j == 0 else CARD_HI, k * (0.9 if j == 0 else 1), r=30,
               outline=None)
        c.text((x, 765 + (1 - k) * 25), lab, 28, WHITE, k, "s", "mm")

def answer_card(c, box, t, tq, ta, a=1.0, dim=0.0, show_ai=True):
    x0, y0, x1, y1 = box
    c.rect(box, CARD, a * (1 - dim * .45), r=26, outline=BORDER, oa=1 - dim * .5)
    ic_spark(c, x0 + 50, y0 + 50, 20, (140, 200, 255), a * (1 - dim * .5))
    c.text((x0 + 82, y0 + 50), "AI answer", 26, MUTED, a * (1 - dim * .5), "s", "lm")
    q = 'How many patients enrolled in Trial PX-204 across all sites?'
    n = int(len(q) * clamp((t - tq) / 1.2))
    if n > 0:
        c.rect((x0 + 36, y0 + 92, x1 - 36, y0 + 196), CARD_HI, a * (1 - dim * .5), r=16)
        wrap = q[:n]
        cut = q.rfind(" ", 0, 40)
        c.text((x0 + 60, y0 + 126), wrap[:cut], 28, WHITE, a * (1 - dim * .6), "m", "lm")
        if len(wrap) > cut:
            c.text((x0 + 60, y0 + 164), wrap[cut:].strip(), 28, WHITE, a * (1 - dim * .6), "m", "lm")
    ka = prog(t, ta, 0.5)
    c.text((x0 + 60, y0 + 290 + (1 - ka) * 20), "1,842", 96, WHITE, ka * a * (1 - dim * .55), "x", "lm")
    c.text((x0 + 60 + c.tw("1,842", 96, "x") + 20, y0 + 302 + (1 - ka) * 20), "patients", 38, MUTED, ka * a * (1 - dim * .55), "m", "lm")

def q_lines(c, x, y, a, dim=0.0):
    pass

def sc_ai(c, t):
    t0 = S("ai")
    # stacks slide to the left column
    k = prog(t, t0 - 0.2, 0.8)
    for i, (name, rec, icon, col) in enumerate(COLS):
        sx, sy = 480 + i * 480, 560
        tx, ty = 330, 300 + i * 200
        cx, cy = lerp(sx, tx, k), lerp(sy, ty, k)
        draw_stack(c, cx, cy, rec, 1, col, scale=lerp(1, .78, k))
    # flowing connectors into the AI card (foreground only)
    box = (820, 290, 1640, 700)
    fk = prog(t, t0 + 0.5, 0.6)
    for i in range(3):
        y = 300 + i * 200
        p0, p1 = (440, y), (box[0], 495)
        pts = []
        for s in range(0, 21):
            u = s / 20 * fk
            bx = (1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * (p0[0] + 200) + 3 * (1 - u) * u * u * (p1[0] - 200) + u ** 3 * p1[0]
            by = (1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * p0[1] + 3 * (1 - u) * u * u * p1[1] + u ** 3 * p1[1]
            pts.append((bx, by))
        if fk > 0.02: c.line(pts, (90, 150, 230), .55 * fk, 3)
        # travelling pulse
        if fk >= 1:
            u = ((t - t0) * 0.7 + i * 0.33) % 1
            bx = (1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * (p0[0] + 200) + 3 * (1 - u) * u * u * (p1[0] - 200) + u ** 3 * p1[0]
            by = (1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * p0[1] + 3 * (1 - u) * u * u * p1[1] + u ** 3 * p1[1]
            c.circle(bx, by, 7, fill=(150, 210, 255), a=.9)
    ck = prog(t, t0 + 0.2, 0.6)
    c.a *= ck
    answer_card(c, (box[0] + (1 - ck) * 60, box[1], box[2] + (1 - ck) * 60, box[3]), t, t0 + 0.5, t0 + 1.7)

def sc_asks(c, t):
    t0 = S("asks")
    k = prog(t, t0 - 0.25, 0.7)
    x_off = lerp(0, -520, k)
    dim = ease((t - t0 - 0.6) / 0.8) * 0.8
    for i, (name, rec, icon, col) in enumerate(COLS):
        draw_stack(c, 330 + x_off * 0.6, 300 + i * 200, rec, 1 - k, col, scale=.78)
    answer_card(c, (820 + x_off, 290, 1640 + x_off, 700), 99, -9, -9, dim=dim)
    reqs = [("Regulator", "Please evidence this figure.", wt("asks", "regulator")),
            ("Board", "Can we rely on this?", wt("asks", "board"))]
    for i, (who, msg, ts) in enumerate(reqs):
        kk = prog(t, ts - 0.1, 0.55)
        x = 1180 + (1 - kk) * 300
        y = 300 + i * 210
        c.rect((x, y, x + 560, y + 170), CARD_HI, kk, r=22, outline=AMBER, oa=.8)
        ic_person(c, x + 62, y + 72, 64, AMBER, kk)
        c.text((x + 120, y + 58), who, 26, AMBER, kk, "b", "lm")
        c.text((x + 120, y + 106), msg, 32, WHITE, kk, "s", "lm")
    ek = prog(t, wt("asks", "isn't") - 0.1, 0.5)
    super_text(c, "A good answer isn't enough.", 815, ek, 44)

_stamp_cache = {}
def stamp(c, cx, cy, txt, t0, t, rot):
    k = clamp((t - t0) / 0.28)
    if k <= 0: return
    key = (txt, rot)
    if key not in _stamp_cache:
        f = F(40, "x"); pad = 26
        tw = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(txt, font=f))
        im = Image.new("RGBA", (tw + pad * 2 + 20, 110), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((6, 6, im.width - 6, im.height - 6), radius=14, outline=RED + (255,), width=6, fill=(60, 8, 14, 200))
        dd.text((im.width / 2, im.height / 2), txt, font=f, fill=(255, 90, 96, 255), anchor="mm")
        _stamp_cache[key] = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    sp = _stamp_cache[key]
    sc = lerp(1.7, 1.0, eout(k))
    w, h = int(sp.width * sc), int(sp.height * sc)
    s2 = sp.resize((w, h), Image.BILINEAR)
    al = s2.getchannel("A").point(lambda v: int(v * k * c.a))
    c.img.paste(s2.convert("RGB"), (int(cx - w / 2), int(cy - h / 2)), al)

def sc_stamps(c, t):
    t0 = S("stamps")
    k = prog(t, t0 - 0.3, 0.7)
    x = lerp(300, 550, k)
    answer_card(c, (x, 290, x + 820, 700), 99, -9, -9, dim=0.8)
    stamp(c, 760, 380, "WHERE DID IT COME FROM?", wt("stamps", "where"), t, 6)
    stamp(c, 1180, 520, "WHO COULD SEE IT?", wt("stamps", "who could"), t, -5)
    stamp(c, 830, 650, "WHICH RULES APPLIED?", wt("stamps", "which rules"), t, 3)

def sc_dpdp(c, t):
    t0 = S("dpdp")
    section_tag(c, "DPDP ACT", (70, 96, 150), prog(t, t0, .5))
    k1 = prog(t, wt("dpdp", "dpdp") - 0.15, 0.6)
    c.text((200 + (1 - k1) * 40, 330), "Digital Personal Data Protection Act", 62, WHITE, k1, "b", "lm")
    kt = prog(t, wt("dpdp", "2027") - 0.2, 0.5)
    c.rect((200, 390, 200 + c.tw("In full force from 2027", 28, "s") + 50, 444), TEAL, kt, r=27)
    c.text((225, 417), "In full force from 2027", 28, WHITE, kt, "s", "lm")
    k2 = prog(t, wt("dpdp", "ndct") - 0.15, 0.6)
    c.text((200 + (1 - k2) * 40, 560), "NDCT Rules, 2019", 62, WHITE, k2, "b", "lm")
    c.text((200 + (1 - k2) * 40, 620), "New Drugs and Clinical Trials Rules", 30, MUTED, k2, "m", "lm")
    kq = prog(t, wt("dpdp", "rules") + 0.2, 0.8)
    qs = int(lerp(200, 300, kq))
    pulse = 1 + 0.03 * math.sin((t - t0) * 4) * kq
    c.text((1580, 480), "?", int(qs * pulse), RED, kq, "x", "mm")
    ka = prog(t, E("dpdp") - 0.3, 0.6)
    super_text(c, "Are you ready?", 790, ka, 52)

HC_SYS = ["EHR", "Lab", "Imaging", "Billing"]
HC_X = [360, 760, 1160, 1560]
LOCK_COLS = [(150, 160, 180), (120, 140, 170), (170, 150, 120), (140, 130, 160)]

def section_wipe(c, t, t0, name, col):
    """big section name card that wipes in then hands over to the corner tag"""
    k_in = clamp((t - t0) / 0.45)
    k_out = clamp((t - t0 - 1.0) / 0.4)
    if k_out < 1:
        a = 1 - k_out
        wx = lerp(-W * .1, W, eout(k_in))
        c.rect((0, H / 2 - 90, wx, H / 2 + 90), col, a * .95, r=0)
        if k_in > .4:
            c.text((W / 2, H / 2), name, 110, WHITE, a * ease((k_in - .4) / .4), "x", "mm")
    section_tag(c, name.upper(), col, ease(k_out))
    return ease(k_out)

def breach_clock(c, t, x, y, a, stopped=None):
    """running clock: counts days while nobody can answer"""
    th = S("hc1") + 1.0
    run = max(0, (stopped if stopped else t) - th)
    days = run * 2.2
    col = GREEN if stopped and t > stopped else AMBER
    ic_clock(c, x, y, 58, run, col, a, speed=1.6)
    lab = "Answered" if stopped and t > stopped + .1 else ("Day %d" % (1 + int(days)) if days < 7 else "Week %d" % (1 + int(days / 7)))
    c.text((x, y + 92), lab, 34, col, a, "b", "mm")
    c.text((x, y + 128), "time to answer", 20, MUTED, a, "m", "mm")

def sc_hc1(c, t):
    t0 = S("hc1")
    sk = section_wipe(c, t, t0, "Healthcare", TEAL)
    ka = prog(t, wt("hc1", "breach") - 0.2, 0.5)
    x0, y0 = 460, 300
    c.rect((x0, y0 + (1 - ka) * 30, x0 + 900, y0 + 240 + (1 - ka) * 30), SLATE_HI, ka, r=26, outline=AMBER, oa=.9 * (0.6 + .4 * math.sin(t * 6) ** 2))
    ic_warn(c, x0 + 110, y0 + 120 + (1 - ka) * 30, 110, AMBER, ka)
    c.text((x0 + 210, y0 + 95 + (1 - ka) * 30), "Suspected breach", 52, AMBER, ka, "b", "lm")
    c.text((x0 + 210, y0 + 160 + (1 - ka) * 30), "Patient record 20417", 36, WHITE, ka, "m", "lm")
    kc = prog(t, t0 + 1.0, 0.5)
    breach_clock(c, t, 1600, 330, kc)
    kq = prog(t, wt("hc1", "who accessed") - 0.1, 0.5)
    super_text(c, "Who accessed this record?", 700, kq, 50)

def hc_boxes(c, t, k_split, warm, a=1.0, yb=400):
    for i, (name, x) in enumerate(zip(HC_SYS, HC_X)):
        kk = clamp(k_split * 1.3 - i * .1)
        cx = lerp(W / 2, x, eout(kk))
        fill = lerpc(SLATE_HI, CARD_HI, warm)
        bd = lerpc((80, 92, 118), (70, 120, 200), warm)
        c.rect((cx - 160, yb, cx + 160, yb + 190), fill, a * max(.25, kk), r=22, outline=bd, oa=1)
        c.text((cx, yb + 50), name, 40, WHITE, a * max(.25, kk), "b", "mm")
        ic_doc(c, cx - 70, yb + 125, 70, MUTED, a * max(.25, kk) * .8)
        lc = lerpc(LOCK_COLS[i], (120, 200, 255), warm)
        ic_lock(c, cx + 70, yb + 125, 64, lc, a * max(.25, kk) * (1 - warm * 0.0))

def sc_hc2(c, t):
    t0 = S("hc2")
    section_tag(c, "HEALTHCARE", TEAL, 1)
    breach_clock(c, t, 1720, 200, 1)
    ks = prog(t, t0 - 0.1, 1.0)
    # the single record splitting
    c.rect((W / 2 - 160, 400, W / 2 + 160, 590), SLATE_HI, 1 - ks, r=22, outline=AMBER, oa=.8)
    c.text((W / 2, 495), "Record 20417", 34, WHITE, 1 - ks, "s", "mm")
    hc_boxes(c, t, ks, 0)
    # separate access logs piling up
    for i, x in enumerate(HC_X):
        n = int(clamp((t - t0 - 0.8 - i * .2) / 2.6) * 6)
        for j in range(n):
            c.rect((x - 110 + j * 6, 640 + j * 16, x + 110 + j * 6, 672 + j * 16), (54, 66, 90), .95, r=6, outline=(90, 104, 130), oa=1)
            c.rect((x - 90 + j * 6, 652 + j * 16, x + 40 + j * 6, 660 + j * 16), MUTED, .4, r=3)
    kq = prog(t, wt("hc2", "weeks") - 0.3, 0.5)
    super_text(c, "Four systems. Four rulebooks.", 270, kq, 48)

def sc_hc3(c, t):
    t0 = S("hc3")
    section_tag(c, "HEALTHCARE", TEAL, 1)
    warm = ease((t - t0 + 0.3) / 0.8)
    hc_boxes(c, t, 1, warm, yb=300)
    kb = clamp((t - t0 - 0.1) / 0.9)
    edg_band(c, 160, 1760, 600, 74, kb)
    # governance lines rising from band into every system
    for i, x in enumerate(HC_X):
        lk = prog(t, t0 + 0.8 + i * .08, .5)
        if lk > 0: c.line([(x, 600), (x, 600 - 110 * lk)], RED, .85, 5)
    # personal data tags drop
    tt = wt("hc3", "tagged")
    for i, x in enumerate(HC_X):
        k = clamp((t - tt - i * .12) / .4)
        if k > 0:
            y = lerp(220, 272, back(k))
            c.rect((x - 105, y - 22, x + 105, y + 22), TEAL, k, r=22)
            c.text((x, y), "Personal data", 22, WHITE, k, "b", "mm")
    # role policy
    tr = wt("hc3", "role")
    kr = prog(t, tr - 0.2, 0.5)
    c.rect((360, 720, 940, 800), CARD_HI, kr, r=40, outline=GREEN, oa=.9)
    ic_check(c, 405, 760, 26, GREEN, kr)
    c.text((450, 760), "Care team", 30, WHITE, kr, "s", "lm")
    c.text((900, 760), "Access", 28, GREEN, kr, "b", "rm")
    kr2 = prog(t, tr + 0.3, 0.5)
    c.rect((980, 720, 1560, 800), CARD_HI, kr2, r=40, outline=(200, 80, 90), oa=.9)
    ic_cross(c, 1025, 760, 26, (200, 60, 70), kr2)
    c.text((1070, 760), "Other user", 30, WHITE, kr2, "s", "lm")
    c.text((1520, 760), "No access", 28, (255, 120, 128), kr2, "b", "rm")
    # every view recorded
    kv = prog(t, wt("hc3", "every view") - 0.1, 0.5)
    for i, x in enumerate(HC_X):
        blink = 0.6 + 0.4 * math.sin((t - i * .2) * 7) ** 2
        c.circle(x + 135, 325, 9, fill=RED, a=kv * blink)
    ksup = prog(t, t0 + 0.4, .5) * (1 - prog(t, wt("hc3", "every view") - 0.2, .4))
    super_text(c, "Tagged as personal data, in place  ·  Access applied by role", 150, ksup, 36)
    kev = prog(t, wt("hc3", "every view") + 0.3, .5)
    super_text(c, "Every view, recorded", 150, kev, 40)

AUDIT = [("Dr. R. Menon", "Attending physician", "EHR", "09:14"),
         ("S. Kulkarni", "Lab technician", "Lab", "10:02"),
         ("Dr. P. Shah", "Radiologist", "Imaging", "11:37"),
         ("A. Desai", "Billing officer", "Billing", "14:21"),
         ("J. Thomas", "Contractor", "EHR", "22:48")]

def sc_hc4(c, t):
    t0 = S("hc4")
    section_tag(c, "HEALTHCARE", TEAL, 1)
    kq = prog(t, t0 - 0.35, .4)
    c.rect((360, 140, 1560, 220), CARD_HI, kq, r=40, outline=(90, 150, 230), oa=1)
    ic_spark(c, 410, 180, 16, (140, 200, 255), kq)
    q = "Who accessed record 20417?"
    n = int(len(q) * clamp((t - t0 + 0.3) / .5))
    c.text((445, 180), q[:n], 32, WHITE, kq, "m", "lm")
    edg_band(c, 360, 1560, 236, 10, kq, glow=False)
    # header
    cols = [400, 760, 1140, 1400]
    kh = prog(t, t0 - 0.1, .3)
    for x, hname in zip(cols, ["Name", "Role", "System", "Time"]):
        c.text((x, 290), hname, 22, MUTED, kh, "s", "lm")
    for i, row in enumerate(AUDIT):
        kr = prog(t, t0 + i * .14, .35)
        y = 340 + i * 72
        c.rect((360 + (1 - kr) * 60, y - 28, 1560 + (1 - kr) * 60, y + 28), CARD, kr, r=14, outline=BORDER, oa=.6)
        for x, v in zip(cols, row):
            c.text((x + (1 - kr) * 60, y), v, 28, WHITE, kr, "s" if x == cols[0] else "m", "lm")
    breach_clock(c, t, 1720, 200, 1, stopped=t0 + 0.5)
    ks = prog(t, t0 + 0.7, .4)
    super_text(c, "Every view on the audit trail", 735, ks, 42)
    c.text((W / 2, 785), "DPDP Rules: access logs kept for at least a year", 22, MUTED, ks, "m", "mm")

PH_SYS = ["EDC", "Trial management", "Safety database", "Archive"]
PH_X = [330, 750, 1170, 1590]
LABS = [("Keep", ic_box, (110, 170, 255)), ("Freeze", ic_snow, (150, 220, 255)), ("Dispose", ic_bin, (255, 150, 120))]

def sc_ph1(c, t):
    t0 = S("ph1")
    section_wipe(c, t, t0, "Pharma", (40, 70, 150))
    kf = prog(t, t0 + 1.1, .6)
    # trial master file folder
    fx, fy = 560, 470
    c.rect((fx - 190, fy - 175, fx - 40, fy - 135), SLATE_HI, kf, r=12)
    c.rect((fx - 190, fy - 150, fx + 190, fy + 170), SLATE_HI, kf, r=20, outline=(90, 104, 130), oa=1)
    ic_doc(c, fx, fy + 10, 150, (190, 200, 220), kf)
    c.text((fx, fy + 220), "Trial master file", 34, WHITE, kf, "s", "mm")
    for i, (wd, (lab, icon, col)) in enumerate(zip(["kept", "frozen", "disposed"], LABS)):
        k = prog(t, wt("ph1", wd) - 0.15, .45)
        y = 300 + i * 150
        x = 900 + (1 - k) * 60
        c.rect((x, y, x + 520, y + 110), SLATE_HI, k, r=24, outline=col, oa=.8)
        icon(c, x + 70, y + 55, 60, col, k)
        c.text((x + 140, y + 55), lab, 46, WHITE, k, "b", "lm")
    ks = prog(t, wt("ph1", "disposed") + 0.6, .5)
    super_text(c, "Keep.  Freeze.  Dispose.", 830, ks, 46)

def sheet(c, x, y, a, t, seed, flash):
    rng = np.random.default_rng(seed)
    for r in range(5):
        for q in range(4):
            gap = flash and rng.random() < .22
            col = AMBER if gap else (70, 84, 110)
            al = a * ((0.45 + 0.55 * (math.sin(t * 9) > 0)) if gap else .9)
            c.rect((x + q * 58, y + r * 30, x + q * 58 + 52, y + r * 30 + 24), col, al, r=4)

def sc_ph2(c, t):
    t0 = S("ph2")
    section_tag(c, "PHARMA", (40, 70, 150), 1)
    for i, (name, x) in enumerate(zip(PH_SYS, PH_X)):
        k = prog(t, t0 - 0.3 + i * .15, .5)
        y = 330 + (1 - k) * 40
        c.rect((x - 180, y, x + 180, y + 300), SLATE_HI, k, r=22, outline=(90, 104, 130), oa=1)
        c.text((x, y + 44), name, 30, WHITE, k, "b", "mm")
        lab, icon, col = LABS[i % 3]
        icon(c, x - 120, y + 104, 36, col, k)
        c.text((x - 90, y + 104), lab, 24, col, k, "s", "lm")
        sheet(c, x - 115, y + 140, k, t, i, t > wt("ph2", "risk") - 0.3)
    ki = prog(t, wt("ph2", "inspection") - 0.6, .7)
    ix = lerp(W + 40, 1440, ki)
    c.rect((ix, 140, ix + 380, 250), (60, 40, 16), ki, r=22, outline=AMBER, oa=1)
    ic_warn(c, ix + 60, 195, 60, AMBER, ki)
    c.text((ix + 110, 195), "Inspection", 40, AMBER, ki, "b", "lm")

LANES = ["Trial master file", "Safety reports", "Site records"]

def sc_ph3(c, t):
    t0 = S("ph3")
    section_tag(c, "PHARMA", (40, 70, 150), 1)
    warm = ease((t - t0 + 0.3) / .8)
    kb = clamp((t - t0 - 0.1) / .9)
    edg_band(c, 120, 1800, 760, 70, kb)
    th = wt("ph3", "legal hold")
    td = wt("ph3", "disposes")
    tr = wt("ph3", "records every")
    te = wt("ph3", "inspection evidence")
    kl = prog(t, t0 + 0.2, .6)
    super_text(c, "Retention & legal hold, enforced in place", 150, kl * (1 - prog(t, te - 0.3, .4)), 38)
    super_text(c, "The audit that prepares itself", 150, prog(t, te - 0.1, .5), 42)
    # timeline lanes
    for li, name in enumerate(LANES):
        y = 270 + li * 140
        k = prog(t, t0 + 0.2 + li * .15, .5)
        c.text((140, y + 40), name, 28, WHITE, k, "s", "lm")
        c.rect((440, y + 36, 1250, y + 44), BORDER, k * .7, r=4)
        for j in range(6):
            x = 470 + j * 130
            expired = j < 2 and li != 0
            held = (li == 0 and j == 3)
            a = k
            yy = y + 40
            if expired:
                dk = clamp((t - td - j * .15) / .6)
                a = k * (1 - dk)
                yy = y + 40 - dk * 30
            col = lerpc(SLATE_HI, CARD_HI, warm)
            c.rect((x - 46, yy - 32, x + 46, yy + 32), col, a, r=12, outline=(90, 150, 230), oa=.8 * warm)
            ic_doc(c, x, yy, 40, MUTED, a * .9)
            if held:
                hk = prog(t, th - 0.1, .4)
                c.rect((x - 46, yy - 32, x + 46, yy + 32), None, hk, r=12, outline=RED, oa=1, w=4)
                ic_lock(c, x + 40, yy - 34, 38, RED, hk)
                c.rect((x - 110, yy + 44, x + 110, yy + 84), RED, hk, r=20)
                c.text((x, yy + 64), "Legal hold: Investigation", 18, WHITE, hk, "b", "mm")
    # audit rows gathering into report
    rows = ["Retention applied · TMF-0081", "Hold placed · Investigation", "Disposed on schedule · SR-2207",
            "Disposed on schedule · SITE-114", "Access reviewed · EDC export"]
    rk = clamp((t - te + 0.1) / .8)
    if rk > 0:
        c.rect((1310, 230, 1800, 520), CARD_HI, rk, r=22, outline=GREEN, oa=1, w=3)
        c.text((1340, 270), "Inspection evidence", 30, WHITE, rk, "b", "lm")
        ic_check(c, 1760, 270, 22, GREEN, rk, k=clamp((t - te - 0.4) / .4))
    for i, rtxt in enumerate(rows):
        k = prog(t, tr + i * .25, .35)
        y0 = 280 + i * 62
        y1 = lerp(y0, 330 + i * 38, rk)
        x = 1320 + (1 - k) * 60 + rk * 10
        c.rect((x, y1 - 17, x + 450, y1 + 17), CARD, k * (1 - rk * .3), r=10, outline=BORDER, oa=.7)
        c.text((x + 20, y1), rtxt, 20, WHITE, k, "m", "lm")
    ki = prog(t, te - 0.4, 1.4)
    ix = lerp(W + 40, 1420, ki)
    c.rect((ix, 560, ix + 340, 650), (60, 40, 16), ki * .9, r=20, outline=AMBER, oa=.9)
    c.text((ix + 30, 605), "Inspection", 34, AMBER, ki, "b", "lm")
    rd = prog(t, te + 0.6, .5)
    c.text((ix + 320, 605), "Ready", 26, GREEN, rd, "b", "rm")

CHECKS = [("Consistent", "one definition across every system", "consistent"),
          ("Traceable", "who changed what, and when", "traceable"),
          ("Reliable", "alert when a lab feed stops", "reliable"),
          ("Governed", "patient data tagged, rules applied", "governed"),
          ("Accountable", "an owner and approver for every dataset", "accountable")]

def sc_checks(c, t):
    t0 = S("checks")
    kh = prog(t, t0 - 0.2, .5)
    c.text((W / 2, 150), "Every answer passes five checks", 50, WHITE, kh, "b", "mm")
    for i, (name, ex, wd) in enumerate(CHECKS):
        ts = wt("checks", wd) - 0.15
        k = prog(t, ts, .4)
        y = 270 + i * 112
        x = 520 + (1 - k) * 40
        c.rect((x, y - 44, x + 880, y + 44), CARD, max(.25, k), r=44, outline=BORDER, oa=.6)
        ic_check(c, x + 48, y, 26, GREEN if k > 0 else DIM, max(.3, k), k=clamp((t - ts) / .35))
        c.text((x + 96, y), name, 36, WHITE, max(.3, k), "b", "lm")
        c.text((x + 96 + c.tw(name, 36, "b") + 24, y + 2), ex, 26, MUTED, k, "m", "lm")

CUST = ["EHR", "Lab", "Imaging", "Billing", "Clinical trial systems", "Cloud data platforms"]
SOLIX = ["Enterprise Archiving", "Enterprise Content Services", "Solix EAI"]

def sc_arch(c, t):
    t0 = S("arch")
    BAND_Y = 620
    cust = [(250 + i * 284, 250) for i in range(6)]
    sol = [(400 + i * 560, 420) for i in range(3)]
    lk = prog(t, t0 + 1.0, .8)
    if lk > 0:  # governance lines rise from the band (drawn behind the pills)
        for (px, py) in cust + sol:
            ytop = lerp(BAND_Y, py, lk)
            c.line([(px, BAND_Y), (px, ytop)], RED, .75, 4)
            c.circle(px, ytop, 6, fill=RED, a=lk)
    c.text((120, 185), "Your systems", 26, MUTED, prog(t, t0 - .2, .4), "s", "lm")
    for i, (n, (x, y)) in enumerate(zip(CUST, cust)):
        k = prog(t, t0 - 0.2 + i * .1, .45)
        yy = y + (1 - k) * 30
        c.rect((x - 132, yy - 38, x + 132, yy + 38), CARD_HI, k, r=18, outline=(90, 150, 230), oa=.8)
        c.text((x, yy), n, 24 if len(n) > 12 else 28, WHITE, k, "s", "mm")
    c.text((120, 355), "Solix", 26, MUTED, prog(t, t0 + .2, .4), "s", "lm")
    for i, (n, (x, y)) in enumerate(zip(SOLIX, sol)):
        k = prog(t, t0 + 0.3 + i * .12, .45)
        c.rect((x - 200, y - 34, x + 200, y + 34), (70, 22, 36), k, r=16, outline=RED, oa=.8)
        c.text((x, y), n, 24, WHITE, k, "s", "mm")
    kb = clamp((t - t0 - 0.4) / .8)
    edg_band(c, 120, 1800, BAND_Y, 84, kb, labels=["Catalog", "Metadata & quality", "Knowledge graph (Preview)", "Privacy & security"])
    ks = prog(t, t0 + 1.6, .5)
    super_text(c, "Your systems and ours, one governance layer", 800, ks, 42)

STEPS = ["Records", "Archives", "Data platforms", "AI"]

def timeline_nodes(c, t, t0, cx, cy, sc, a, band=True):
    xs = [cx + (i - 1.5) * 380 * sc for i in range(4)]
    if band: edg_band(c, cx - 760 * sc, cx + 760 * sc, cy + 120 * sc, int(56 * sc), prog(t, t0 + .2, .8) * a, glow=False)
    for i, (x, n) in enumerate(zip(xs, STEPS)):
        k = prog(t, t0 + 0.3 + i * .55, .5) * a
        if i:
            c.line([(xs[i - 1] + 90 * sc, cy), (lerp(xs[i - 1] + 90 * sc, x - 90 * sc, k), cy)], (110, 160, 230), k, max(2, int(4 * sc)))
        col = RED if i == 3 else CARD_HI
        c.circle(x, cy, 78 * sc, fill=col, a=k, outline=(110, 160, 230) if i < 3 else None, w=3)
        if i == 3: ic_spark(c, x, cy, 36 * sc, WHITE, k)
        elif i == 0: ic_doc(c, x, cy, 60 * sc, WHITE, k)
        elif i == 1: ic_box(c, x, cy, 64 * sc, WHITE, k)
        if i == 2:
            for j in range(3):
                c.rect((x - 34 * sc, cy - 30 * sc + j * 22 * sc, x + 34 * sc, cy - 14 * sc + j * 22 * sc), WHITE, k * .9, r=int(6 * sc))
        c.text((x, cy - 115 * sc), n, int(32 * sc), WHITE, k, "s", "mm")

def sc_decades(c, t):
    t0 = S("decades")
    kh = prog(t, t0 - .2, .5)
    c.text((W / 2, 180), "From records to AI", 54, WHITE, kh, "b", "mm")
    timeline_nodes(c, t, t0 - 0.3, W / 2, 500, 1.0, 1)
    ks = prog(t, t0 + 1.8, .5)
    super_text(c, "Two decades governing enterprise records", 800, ks, 42)

def sc_context(c, t):
    t0 = S("context")
    k = ease((t - t0 + 0.2) / 1.2)
    sc = lerp(1, .12, k)
    timeline_nodes(c, 999, 0, W / 2, lerp(500, H / 2, k), sc, 1 - ease((k - .6) / .4))
    kw = ease((t - t0 - 0.6) / .7)
    wordmark(c, W / 2, H / 2 + 40, int(lerp(60, 150, kw)), a=kw)

def sc_end(c, t):
    t0 = S("tag1")
    k = prog(t, t0 - 0.4, .6)
    wordmark(c, W / 2 - 230, 470, 150, a=1)
    c.text((W / 2 + 120, 470), "EDG", 150, RED, k, "x", "ls")
    kt = prog(t, S("tag2") - 0.1, .6)
    c.text((W / 2, 570 + (1 - kt) * 20), "Governed context for every answer", 50, WHITE, kt, "s", "mm")
    ke = prog(t, S("tag2") + 0.8, .6)
    # event lockup (text placeholder) + QR placeholder
    c.rect((W / 2 - 520, 700, W / 2 + 60, 800), CARD, ke, r=24, outline=BORDER, oa=.8)
    c.text((W / 2 - 490, 735), "EMPOWER ’26", 32, WHITE, ke, "x", "lm")
    c.text((W / 2 - 490, 775), "Pune · Healthcare & Life Sciences", 22, MUTED, ke, "m", "lm")
    c.rect((W / 2 + 120, 660, W / 2 + 300, 840), WHITE, ke, r=14)
    c.text((W / 2 + 210, 735), "QR", 44, (10, 20, 40), ke, "x", "mm")
    c.text((W / 2 + 210, 790), "placeholder", 16, (60, 70, 90), ke, "m", "mm")
    c.text((W / 2 + 330, 750), "Book a demo", 34, WHITE, ke, "b", "lm")

SCENES = [  # (scene fn, start line id) – a scene runs until the next one starts
    (sc_title, None), (sc_records, "records"), (sc_ai, "ai"), (sc_asks, "asks"), (sc_stamps, "stamps"),
    (sc_dpdp, "dpdp"), (sc_hc1, "hc1"), (sc_hc2, "hc2"), (sc_hc3, "hc3"), (sc_hc4, "hc4"),
    (sc_ph1, "ph1"), (sc_ph2, "ph2"), (sc_ph3, "ph3"), (sc_checks, "checks"), (sc_arch, "arch"),
    (sc_decades, "decades"), (sc_context, "context"), (sc_end, "tag1")]
XF = 0.4  # crossfade
def scene_spans():
    sp = []
    for i, (fn, lid) in enumerate(SCENES):
        st = 0 if lid is None else S(lid) - 0.35
        sp.append([fn, st])
    out = []
    for i, (fn, st) in enumerate(sp):
        en = sp[i + 1][1] + XF if i + 1 < len(sp) else TOTAL + 1
        out.append((fn, st, en))
    return out
SPANS = scene_spans()

# ---------------------------------------------------------------- captions
def caption_chunks():
    ch = []
    for l in TL["lines"]:
        words = l["text"].split()
        n = max(1, math.ceil(len(words) / 9))
        per = math.ceil(len(words) / n)
        parts = [" ".join(words[i:i + per]) for i in range(0, len(words), per)]
        tot = sum(len(p) for p in parts)
        t = l["start"]
        for p in parts:
            d = (l["end"] - l["start"]) * len(p) / tot
            ch.append((t, t + d, p, l["speaker"]))
            t += d
    return ch
CAPS = caption_chunks()

def draw_caption(c, t):
    for (a, b, txt, spk) in CAPS:
        if a - 0.05 <= t <= b + 0.25:
            k = ease((t - a + 0.05) / .15) * (1 - ease((t - b - 0.1) / .15))
            w = c.tw(txt, 34, "m")
            c.a = 1
            c.rect((W / 2 - w / 2 - 28, 948, W / 2 + w / 2 + 28, 1012), (4, 10, 26), .72 * k, r=14)
            c.text((W / 2, 980), txt, 34, WHITE, k, "m", "mm")
            return

def write_srt(path):
    def ts(x):
        h, m = int(x // 3600), int(x % 3600 // 60); s = x % 60
        return "%02d:%02d:%06.3f" % (h, m, s)
    with open(path, "w") as f:
        for i, (a, b, txt, spk) in enumerate(CAPS, 1):
            f.write(f"{i}\n{ts(a).replace('.', ',')} --> {ts(b + 0.2).replace('.', ',')}\n{txt}\n\n")

# ---------------------------------------------------------------- frame
def frame(t, captions=True):
    m = mood(t)
    img = BG_WARM.copy() if m <= 0.001 else (BG_COOL.copy() if m >= .999 else Image.blend(BG_WARM, BG_COOL, m))
    c = Ctx(img)
    for fn, st, en in SPANS:
        if st - 0.01 <= t <= en:
            fa = ease((t - st) / XF) if st > 0 else 1.0
            fb = 1 - ease((t - (en - XF)) / XF) if en < TOTAL else 1.0
            c.a = clamp(fa * fb)
            if c.a > 0.01:
                fn(c, t)
    # global fade in / out
    if captions:
        draw_caption(c, t)
    fade = min(ease(t / 0.5), 1 - ease((t - (TOTAL - 0.6)) / 0.6))
    if fade < 1:
        img = Image.blend(Image.new("RGB", (W, H), (2, 6, 16)), img, fade)
    return img

def main():
    if "--still" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")]
        os.makedirs(os.path.join(HERE, "stills"), exist_ok=True)
        for t in ts:
            frame(t).save(os.path.join(HERE, "stills", f"t{t:06.2f}.jpg"), quality=85)
        return
    if "--srt" in sys.argv:
        write_srt(os.path.join(HERE, "out", "captions.srt")); return
    wi, wn = int(sys.argv[1]), int(sys.argv[2])
    caps = "--clean" not in sys.argv
    nf = int(TOTAL * FPS)
    a, b = nf * wi // wn, nf * (wi + 1) // wn
    os.makedirs(os.path.join(HERE, "parts"), exist_ok=True)
    out = os.path.join(HERE, "parts", f"{'cap' if caps else 'clean'}_{wi}.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(frame(f / FPS, caps).tobytes())
    p.stdin.close(); p.wait()
    print("part", wi, "done", b - a)

if __name__ == "__main__":
    main()
