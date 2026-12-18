"""Procedural cinematic scenes for the Maredumilli Ghat Road reel (9:16)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *  # noqa


def leaf_texture(a, seed, fine=2.2, amt=0.42):
    h, w = a.shape[:2]
    n1 = noise2d(w, h, fine, 2, seed)
    n2 = noise2d(w, h, fine * 5, 2, seed + 1)
    return a * (1 - amt / 2 + amt * (0.6 * n1 + 0.4 * n2))[..., None]


# =====================================================================
# Aerial ghat-road canvas (Scene 1 and Scene 4)
# =====================================================================
CW, CH = 1500, 2700
RIDGE_Y = 560


def _crowns_aerial(rng, top, W_, H_, rmin, rmax):
    crowns = []
    y = top - rmin
    while y < H_ + rmax:
        f = max(0.0, (y - top) / (H_ - top))
        r = rmin + (rmax - rmin) * f ** 1.15
        x = -r
        while x < W_ + r:
            rr = r * rng.uniform(0.7, 1.3)
            crowns.append((x + rng.uniform(-0.4, 0.4) * r, y + rng.uniform(-0.35, 0.35) * r, rr, rng.uniform(0.75, 1.2)))
            x += r * rng.uniform(1.05, 1.5)
        y += r * 0.82
    return crowns


def _draw_crown(d, x, y, r, shade, pal, rng, light_dir=(-0.35, -0.45)):
    dk, md, lt, hl = [rgb255(c * shade) for c in pal]
    lx, ly = light_dir
    # bumpy outline from sub-blobs
    for k in range(5):
        ang = rng.uniform(0, 2 * math.pi)
        rr = r * rng.uniform(0.45, 0.6)
        cx, cy = x + math.cos(ang) * r * 0.55, y + math.sin(ang) * r * 0.5
        d.ellipse((cx - rr, cy - rr * 0.9, cx + rr, cy + rr * 0.9), fill=dk)
    d.ellipse((x - r, y - r * 0.88, x + r, y + r * 0.88), fill=dk)
    r2 = r * 0.74
    d.ellipse((x + lx * r * 0.3 - r2, y + ly * r * 0.3 - r2 * 0.85, x + lx * r * 0.3 + r2, y + ly * r * 0.3 + r2 * 0.85), fill=md)
    r3 = r * 0.42
    d.ellipse((x + lx * r * 0.55 - r3, y + ly * r * 0.55 - r3 * 0.85, x + lx * r * 0.55 + r3, y + ly * r * 0.55 + r3 * 0.85), fill=lt)
    n = 4 if r < 12 else 9
    for _ in range(n):
        ang = rng.uniform(0, 2 * math.pi)
        rad = r * rng.uniform(0.1, 0.75)
        cx, cy = x + math.cos(ang) * rad + lx * r * 0.2, y + math.sin(ang) * rad * 0.85 + ly * r * 0.2
        rr = r * rng.uniform(0.1, 0.24)
        lit = (math.cos(ang) * lx + math.sin(ang) * ly) > 0
        c = (hl if rng.random() < 0.35 else lt) if lit else (md if rng.random() < 0.6 else dk)
        d.ellipse((cx - rr, cy - rr * 0.85, cx + rr, cy + rr * 0.85), fill=c)


ROAD_PTS = [(760, 2800), (980, 2520), (1230, 2300), (1150, 2140), (620, 2000), (300, 1860), (380, 1700),
            (900, 1560), (1120, 1440), (1020, 1320), (640, 1220), (470, 1110), (620, 1000), (900, 900),
            (980, 820), (820, 740), (700, 660)]


def build_aerial(style="new", seed=11):
    rng = np.random.default_rng(seed)
    if style == "new":
        pal = [hexc("0c2410"), hexc("1d4a21"), hexc("3a7a33"), hexc("78b257")]
    else:
        pal = [hexc("142412"), hexc("29461f"), hexc("4b6e33"), hexc("86a35c")]
    img = Image.new("RGB", (CW, CH), rgb255(pal[0]))
    d = ImageDraw.Draw(img)
    crowns = _crowns_aerial(rng, RIDGE_Y - 40, CW, CH, 7, 58)
    for (x, y, r, s) in crowns:
        _draw_crown(d, x, y, r, s, pal, rng)
    img = img.filter(ImageFilter.GaussianBlur(0.8))

    # Road ---------------------------------------------------------
    path = catmull(ROAD_PTS, 50)
    path, ss = resample_path(path, 2.0)
    wfun = lambda y: 10 + 105 * np.clip((y - RIDGE_Y) / (CH - RIDGE_Y), 0, 1) ** 1.2
    if style == "old":
        wfun0 = wfun
        wfun = lambda y: wfun0(y) * 0.5
    # canopy gap shadow
    sh = Image.new("L", (CW, CH), 0)
    ds = ImageDraw.Draw(sh)
    for (x, y) in path[::3]:
        w = wfun(y) * 1.05
        ds.ellipse((x - w, y - w * 0.85, x + w, y + w * 0.85), fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    a = to_arr(img)
    a *= 1 - 0.5 * (np.asarray(sh, np.float32) / 255.0)[..., None]
    img = to_img(a)
    d = ImageDraw.Draw(img)

    if style == "new":
        shoulder, asphalt, line = (122, 108, 84), (44, 45, 47), (236, 214, 120)
    else:
        shoulder, asphalt, line = (126, 96, 62), (150, 116, 78), None
    for (x, y) in path:
        w = wfun(y) * 0.5 * 1.28
        d.ellipse((x - w, y - w * 0.86, x + w, y + w * 0.86), fill=shoulder)
    for (x, y) in path:
        w = wfun(y) * 0.5
        d.ellipse((x - w, y - w * 0.86, x + w, y + w * 0.86), fill=asphalt)
    tang = np.gradient(path, axis=0)
    tang /= np.linalg.norm(tang, axis=1, keepdims=True) + 1e-6
    nrm = np.stack([-tang[:, 1], tang[:, 0]], 1)
    if style == "new":
        for i in range(0, len(path)):
            x, y = path[i]
            w = wfun(y)
            # edge lines
            for sgn in (-1, 1):
                ex, ey = x + nrm[i, 0] * sgn * w * 0.42, y + nrm[i, 1] * sgn * w * 0.42 * 0.86
                rr = max(0.6, w * 0.018)
                d.ellipse((ex - rr, ey - rr, ex + rr, ey + rr), fill=(220, 220, 214))
            # dashed centre line
            period = 14 + w * 0.9
            if (ss[i] % period) < period * 0.5:
                rr = max(0.6, w * 0.022)
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=line)
        # parapet posts (black & white) along outer edge
        for i in range(0, len(path), 9):
            x, y = path[i]
            w = wfun(y)
            ex, ey = x + nrm[i, 0] * w * 0.66, y + nrm[i, 1] * w * 0.66 * 0.86
            pw = max(1, w * 0.045)
            col = (240, 240, 236) if (i // 9) % 2 == 0 else (30, 30, 30)
            d.rectangle((ex - pw, ey - pw * 1.6, ex + pw, ey + pw * 0.6), fill=col)
    else:
        for i in range(len(path)):
            x, y = path[i]
            w = wfun(y)
            for sgn in (-1, 1):
                ex, ey = x + nrm[i, 0] * sgn * w * 0.22, y + nrm[i, 1] * sgn * w * 0.22 * 0.86
                rr = max(0.6, w * 0.06)
                d.ellipse((ex - rr, ey - rr, ex + rr, ey + rr), fill=(104, 78, 50))
    # overhanging crowns along the road edges
    rng2 = np.random.default_rng(seed + 5)
    n_over = 1 if style == "new" else 2
    for i in range(0, len(path), 6):
        x, y = path[i]
        w = wfun(y)
        for _ in range(n_over):
            if rng2.random() < (0.55 if style == "new" else 0.85):
                sgn = rng2.choice([-1, 1])
                off = w * rng2.uniform(0.55, 0.95 if style == "new" else 0.75)
                cx, cy = x + nrm[i, 0] * sgn * off, y + nrm[i, 1] * sgn * off
                r = (7 + 51 * np.clip((y - RIDGE_Y) / (CH - RIDGE_Y), 0, 1) ** 1.15) * rng2.uniform(0.6, 1.0)
                _draw_crown(d, cx, cy, r, rng2.uniform(0.8, 1.1), pal, rng2)

    a = to_arr(img)
    # terrain relief
    relief = noise2d(CW, CH, 420, 3, seed + 1)
    a *= (0.72 + 0.55 * relief)[..., None]
    a = leaf_texture(a, seed + 7, 2.0, 0.45)
    # sky & distant ridges above RIDGE_Y
    y = np.arange(CH, dtype=np.float32)[:, None, None]
    sky = lerp(hexc("8fa9b8"), hexc("f1e5c8"), np.clip(y / RIDGE_Y, 0, 1))
    xs = np.arange(CW)
    ridge_cols = [hexc("a9bcbc"), hexc("7f9a90"), hexc("587a62")]
    ridge_base = [RIDGE_Y - 150, RIDGE_Y - 80, RIDGE_Y - 5]
    canvas_top = np.broadcast_to(sky, (CH, CW, 3)).copy()
    for k, (rc, rb) in enumerate(zip(ridge_cols, ridge_base)):
        prof = rb + 70 * noise1d(CW, 380, 4, seed + 20 + k) - 25
        mask = (y[..., 0] >= prof[None, :])
        canvas_top[mask] = rc
    ridge_near = RIDGE_Y + 30 * noise1d(CW, 300, 4, seed + 30)
    m_canopy = smoothstep(-3, 3, y[..., 0] - ridge_near[None, :])[..., None]
    # atmospheric haze, strong near horizon
    haze = hexc("b4c4be") if style == "new" else hexc("b8bba6")
    hz = np.clip(1 - (y - RIDGE_Y) / 1100.0, 0, 1) ** 2.2 * 0.85
    a = lerp(a, haze, hz)
    a = canvas_top * (1 - m_canopy) + a * m_canopy
    return to_img(a)


class FogTex:
    def __init__(self, seed=3, w=1600, h=2600):
        self.tex = noise2d(w, h, 260, 4, seed)
        self.tex = smoothstep(0.35, 0.85, self.tex)
        self.w, self.h = w, h

    def get(self, ox, oy, scale=1.0):
        bw, bh = W / 1.6 * scale, H / 1.6 * scale
        ox = ox % (self.w - bw - 2)
        oy = min(max(oy, 0), self.h - bh - 2)
        im = Image.fromarray(self.tex, "F").resize((W // 2, H // 2), Image.BILINEAR, box=(ox, oy, ox + bw, oy + bh))
        return np.asarray(im.resize((W, H), Image.BILINEAR))


_Y = None


def yy():
    global _Y
    if _Y is None:
        _Y = np.mgrid[0:H, 0:W].astype(np.float32)
    return _Y


def sun_rays(t, sx, sy, strength=0.22, col=(1.0, 0.9, 0.7)):
    Y, X = yy()
    ang = np.arctan2(Y - sy, X - sx)
    r = np.sqrt((X - sx) ** 2 + (Y - sy) ** 2)
    p = (np.sin(ang * 23 + 0.4 * t) * 0.5 + np.sin(ang * 41 - 0.25 * t + 1.3) * 0.35 + np.sin(ang * 67 + 0.15 * t + 2.1) * 0.25)
    p = np.clip(p, 0, None)
    fall = np.exp(-r / 1500.0)
    return (p * fall * strength)[..., None] * np.array(col, np.float32)


class Scene1:
    """Aerial hook: winding ghat road in morning mist, slow zoom-in."""
    dur = 10.6

    def __init__(self):
        self.canvas = build_aerial("new")
        self.fog = FogTex(3)

    def frame(self, t):
        p = ease(t / self.dur)
        w = lerp(1500, 1060, p)
        cx = lerp(750, 760, p)
        cy = lerp(1350, 1640, p)
        a = to_arr(view(self.canvas, cx, cy, w))
        f = self.fog.get(40 + t * 18, 600 + t * 6)
        Y, _ = yy()
        dens = 0.18 + 0.32 * np.clip(1 - Y / H, 0, 1)
        a = lerp(a, hexc("dfe4dc"), (f * dens)[..., None])
        a = a + sun_rays(t, 980, -260, 0.2)
        a = grade_lush(a, 1.1, 0.03)
        return a


# =====================================================================
# Scene 2: dense untouched teak forest, narrow muddy trail (sepia 1920s)
# =====================================================================
LW, LH = 1350, 2400
VP = (675, 1250)


def _trail(y):
    f = np.clip((y - VP[1]) / (LH - VP[1]), 0, 1)
    cx = VP[0] + 120 * np.sin((y - VP[1]) / 260.0 + 0.6) * f ** 0.8 - 40 * f
    hw = 6 + 330 * f ** 1.35
    return cx, hw


def build_forest_layers(seed=21):
    rng = np.random.default_rng(seed)
    fogc = hexc("c9cdbd")
    # background (opaque): fog sky + ground + trail
    y = np.arange(LH, dtype=np.float32)[:, None]
    x = np.arange(LW, dtype=np.float32)[None, :]
    sky = np.zeros((LH, LW, 3), np.float32)
    tcol = np.clip(np.arange(LH) / VP[1], 0, 1)[:, None, None]
    sky[:] = lerp(hexc("e6e5d6"), hexc("b6bca6"), tcol)
    ground_n = noise2d(LW, LH, 30, 4, seed + 1)
    g = lerp(hexc("2a2a1a"), hexc("5a5132"), ground_n[..., None])
    gf = np.clip((y - VP[1]) / (LH - VP[1]), 0, 1)[..., None]
    g = lerp(fogc * 0.9, g, np.clip(gf * 3.0, 0, 1))
    cx, hw = _trail(y[:, 0])
    dist = np.abs(x - cx[:, None]) / (hw[:, None] + 1e-3)
    mud = lerp(hexc("7b6646"), hexc("a08a62"), noise2d(LW, LH, 18, 3, seed + 2)[..., None])
    rn = noise2d(LW, LH, 6, 2, seed + 3)
    rut = (smoothstep(0.1, 0.0, np.abs(dist - 0.45 - 0.08 * (rn - 0.5))) * 0.4)[..., None]
    puddle = smoothstep(0.78, 0.86, noise2d(LW, LH, 40, 2, seed + 4))[..., None] * 0.25
    mud = mud * (1 - rut) + puddle
    mud = lerp(fogc * 0.92, mud, np.clip(gf * 3.0, 0, 1))
    tm = smoothstep(1.0, 0.8, dist)[..., None]
    g = lerp(g, mud, tm)
    gm = (y >= VP[1] - 4).astype(np.float32)[..., None]
    bgarr = sky * (1 - gm) + g * gm
    layers = [np.concatenate([bgarr, np.ones((LH, LW, 1), np.float32)], 2)]

    specs = [  # count, wmin, wmax, ground_y, fog amount
        (34, 8, 16, VP[1] + 40, 0.72),
        (20, 20, 38, VP[1] + 170, 0.5),
        (11, 44, 80, VP[1] + 480, 0.28),
        (5, 110, 190, LH + 60, 0.08),
    ]
    trunk_c, leaf_c, leaf_l = hexc("5d5444"), hexc("2c3a1c"), hexc("55663a")
    for li, (n, wmin, wmax, gy, fa) in enumerate(specs):
        im = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        tc = rgb255(lerp(trunk_c, fogc, fa))
        tcd = rgb255(lerp(trunk_c * 0.6, fogc, fa))
        lc = rgb255(lerp(leaf_c, fogc, fa))
        ll = rgb255(lerp(leaf_l, fogc, fa))
        xs = []
        tries = 0
        while len(xs) < n and tries < 2000:
            tries += 1
            xx = rng.uniform(-60, LW + 60)
            cxg, hwg = _trail(np.array([min(gy, LH - 1)], np.float32))
            if abs(xx - cxg[0]) < hwg[0] * 1.25 + wmax:
                continue
            if any(abs(xx - o) < wmax * 1.4 for o in xs):
                continue
            xs.append(xx)
        for xx in xs:
            w = rng.uniform(wmin, wmax)
            top = -20
            lean = rng.uniform(-0.03, 0.03) * gy
            poly = [(xx - w * 0.38 + lean, top), (xx + w * 0.38 + lean, top), (xx + w * 0.5, gy), (xx - w * 0.5, gy)]
            d.polygon(poly, fill=tc)
            # bark shading: darker right half
            d.polygon([(xx + lean, top), (xx + w * 0.38 + lean, top), (xx + w * 0.5, gy), (xx, gy)], fill=tcd)
            # root flare
            d.ellipse((xx - w * 0.9, gy - w * 0.25, xx + w * 0.9, gy + w * 0.12), fill=tcd)
            # branches
            for _ in range(rng.integers(1, 4)):
                by = rng.uniform(80, gy * 0.45)
                s = rng.choice([-1, 1])
                L = w * rng.uniform(2, 4)
                d.line([(xx + lean * by / gy, by), (xx + s * L, by - L * 0.6)], fill=tc, width=max(2, int(w * 0.18)))
        # foliage: large teak leaf clusters near the top
        for _ in range(int(420 * (1 + li))):
            fx = rng.uniform(-80, LW + 80)
            fy = rng.uniform(-60, min(gy, LH) * 0.38) * rng.uniform(0.3, 1.0)
            r = rng.uniform(8, 22) * (1 + li * 0.45)
            d.ellipse((fx - r, fy - r * 0.7, fx + r, fy + r * 0.7), fill=lc)
            if rng.random() < 0.5:
                d.ellipse((fx - r * 0.5 - r * 0.2, fy - r * 0.45 - r * 0.2, fx + r * 0.5 - r * 0.2, fy + r * 0.45 - r * 0.2), fill=ll)
        # undergrowth along this layer's ground line
        if gy < LH:
            for _ in range(int(60 + 40 * li)):
                ux = rng.uniform(-40, LW + 40)
                cxg, hwg = _trail(np.array([gy], np.float32))
                if abs(ux - cxg[0]) < hwg[0] * 1.1:
                    continue
                r = rng.uniform(14, 30) * (1 + li)
                d.ellipse((ux - r, gy - r * 1.2, ux + r, gy + r * 0.3), fill=lc)
        else:
            # very-near layer: fern fronds at bottom corners
            for _ in range(70):
                ux = rng.choice([rng.uniform(-80, 330), rng.uniform(1020, LW + 80)])
                uy = rng.uniform(LH - 420, LH + 40)
                r = rng.uniform(40, 90)
                d.ellipse((ux - r, uy - r * 0.5, ux + r, uy + r * 0.5), fill=lc)
        im = im.filter(ImageFilter.GaussianBlur([1.6, 1.0, 0.6, 2.2][li]))
        arr = np.asarray(im, np.float32) / 255.0
        bark = noise2d(LW, LH, 1.0, 1, seed + 50 + li)
        streak = np.asarray(Image.fromarray(bark, "F").resize((LW, LH // 40), Image.BILINEAR).resize((LW, LH), Image.BICUBIC))
        tex = 0.8 + 0.25 * noise2d(LW, LH, 2.5, 2, seed + 60 + li) + 0.2 * (streak - 0.5)
        arr[..., :3] *= np.clip(tex, 0.5, 1.3)[..., None] * (1 - [0.6, 0.45, 0.25, 0.0][li]) + [0.6, 0.45, 0.25, 0.0][li]
        layers.append(arr)
    return layers


class Scene2:
    dur = 14.0

    def __init__(self):
        self.layers = [Image.fromarray((np.clip(l, 0, 1) * 255).astype(np.uint8), "RGBA") for l in build_forest_layers()]
        self.rates = [0.05, 0.09, 0.14, 0.24, 0.42]
        self.fog = FogTex(9)

    def frame(self, t):
        p = ease(t / self.dur) * 0.6 + 0.4 * (t / self.dur)
        a = None
        for i, (lay, k) in enumerate(zip(self.layers, self.rates)):
            s = 1.0 + k * p
            bw, bh = LW / s, LH / s
            ax, ay = VP[0], VP[1] + 50
            fx, fy = ax / LW, ay / LH
            box = (ax - fx * bw, ay - fy * bh, ax + (1 - fx) * bw, ay + (1 - fy) * bh)
            im = lay.resize((W, H), Image.BILINEAR, box=box)
            arr = np.asarray(im, np.float32) / 255.0
            if a is None:
                a = arr[..., :3].copy()
            else:
                a = composite_rgba(a, arr)
            if i == 2:
                f = self.fog.get(t * 22, 900)
                a = lerp(a, hexc("d4d5c6"), (f * 0.35)[..., None])
        # god rays from upper left through canopy
        a = a + sun_rays(t, 160, -200, 0.16, (1.0, 0.95, 0.82))
        a = grade_sepia(a, 0.25)
        return a


# =====================================================================
# Scene 3: colonial-era track carved into a forested hillside (1922)
# =====================================================================
SW, SH = 1500, 2667


def track_y(x):
    return 1760 - 0.30 * (x + 100)


def build_hillside(seed=31):
    rng = np.random.default_rng(seed)
    y = np.arange(SH, dtype=np.float32)[:, None]
    x = np.arange(SW, dtype=np.float32)[None, :]
    a = np.zeros((SH, SW, 3), np.float32)
    a[:] = lerp(hexc("8c9192"), hexc("d4d2c5"), np.clip(np.arange(SH, dtype=np.float32) / 1050.0, 0, 1)[:, None])[:, None, :]
    clouds = noise2d(SW, SH, 300, 4, seed)
    a = lerp(a, hexc("eeeae0"), (smoothstep(0.5, 0.9, clouds) * 0.35 * (y < 1100))[..., None])
    xs = np.arange(SW)
    ridge_specs = [(760, hexc("a7aca3"), 90), (860, hexc("838c7c"), 110), (980, hexc("5f6e58"), 120)]
    for k, (base, col, amp) in enumerate(ridge_specs):
        prof = base + amp * noise1d(SW, 420, 4, seed + 10 + k)
        m = (y >= prof[None, :])
        tex = noise2d(SW, SH, 40, 3, seed + 40 + k)[..., None]
        a = np.where(m[..., None], col * (0.9 + 0.2 * tex), a)
    img = to_img(a)
    d = ImageDraw.Draw(img)
    pal = [hexc("1d2a16"), hexc("33472a"), hexc("51683d"), hexc("7f9461")]
    # near hillside fill (above and below track)
    hill_top = 1080 + 120 * noise1d(SW, 350, 4, seed + 3) - 0.18 * xs
    poly = [(i, hill_top[i]) for i in range(0, SW, 10)] + [(SW, SH), (0, SH)]
    d.polygon(poly, fill=rgb255(pal[0]))
    # forest crowns on the slope (side view), far to near by y
    crowns = []
    for _ in range(2600):
        cx = rng.uniform(-40, SW + 40)
        ht = hill_top[int(np.clip(cx, 0, SW - 1))]
        cy = rng.uniform(ht + 10, SH + 40)
        ty = track_y(cx)
        if ty - 120 < cy < ty + 95:
            continue
        r = 18 + 50 * np.clip((cy - 900) / 1700, 0, 1) + rng.uniform(-6, 10)
        crowns.append((cy, cx, r))
    crowns.sort()
    for cy, cx, r in crowns:
        # trunk peeking below crown
        d.rectangle((cx - r * 0.08, cy, cx + r * 0.08, cy + r * 1.1), fill=rgb255(pal[0] * 0.7))
        _draw_crown(d, cx, cy, r, rng.uniform(0.8, 1.15), pal, rng, light_dir=(-0.2, -0.6))
    # carved cut wall + track
    rock = hexc("6d6150")
    for xx in range(-20, SW + 20, 3):
        ty = track_y(xx)
        wall_h = 105 + 15 * math.sin(xx / 37.0)
        d.line([(xx, ty - wall_h), (xx, ty)], fill=rgb255(rock * (0.85 + 0.15 * math.sin(xx / 11.0))), width=4)
    for _ in range(260):
        xx = rng.uniform(-20, SW + 20)
        ty = track_y(xx)
        ry = ty - rng.uniform(10, 100)
        r = rng.uniform(5, 16)
        c = rock * rng.uniform(0.65, 1.15)
        d.ellipse((xx - r, ry - r * 0.7, xx + r, ry + r * 0.7), fill=rgb255(c))
    trk = hexc("a8895d")
    for xx in range(-20, SW + 20, 2):
        ty = track_y(xx)
        d.line([(xx, ty), (xx, ty + 62)], fill=rgb255(trk * (0.92 + 0.08 * math.sin(xx / 5.0))), width=3)
    for off in (20, 44):
        d.line([(-20, track_y(-20) + off), (SW + 20, track_y(SW + 20) + off)], fill=rgb255(trk * 0.72), width=4)
    # track edge stones / scrub on downhill lip
    for _ in range(160):
        xx = rng.uniform(-20, SW + 20)
        ty = track_y(xx) + 62
        r = rng.uniform(6, 16)
        d.ellipse((xx - r, ty - r * 0.5, xx + r, ty + r * 0.8), fill=rgb255(pal[1] * rng.uniform(0.8, 1.1)))
    # rock piles workers have cleared
    for px in (930, 1080, 1230):
        ty = track_y(px)
        for _ in range(14):
            r = rng.uniform(6, 13)
            ox, oy = rng.uniform(-30, 30), rng.uniform(-18, 0)
            d.ellipse((px + ox - r, ty + 50 + oy - r * 0.7, px + ox + r, ty + 50 + oy + r * 0.7), fill=rgb255(rock * rng.uniform(0.7, 1.1)))
    img = img.filter(ImageFilter.GaussianBlur(0.7))
    img = to_img(leaf_texture(to_arr(img), seed + 9, 2.0, 0.4))
    # foreground framing foliage (dark, blurred)
    fg = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    df = ImageDraw.Draw(fg)
    for _ in range(90):
        fx = rng.choice([rng.uniform(-100, 260), rng.uniform(SW - 300, SW + 100)])
        fy = rng.uniform(SH - 700, SH + 100)
        r = rng.uniform(50, 120)
        df.ellipse((fx - r, fy - r * 0.6, fx + r, fy + r * 0.6), fill=rgb255(pal[0] * 0.6) + (255,))
    fg = fg.filter(ImageFilter.GaussianBlur(6))
    img = img.convert("RGBA")
    img.alpha_composite(fg)
    return img.convert("RGB")


def draw_cart(d, x, t, col=(40, 30, 22)):
    ty = track_y(x) + 36
    # bullocks pulling (to the right)
    for k, bx in enumerate((x + 120, x + 175)):
        by = track_y(bx) + 36
        bob = math.sin(t * 6 + k) * 2
        d.ellipse((bx - 32, by - 52 + bob, bx + 28, by - 18 + bob), fill=col)          # body
        d.ellipse((bx + 20, by - 60 + bob, bx + 42, by - 38 + bob), fill=col)          # head
        d.polygon([(bx + 26, by - 60 + bob), (bx + 22, by - 72 + bob), (bx + 31, by - 61 + bob)], fill=col)  # horn
        d.ellipse((bx - 18, by - 64 + bob, bx - 2, by - 46 + bob), fill=col)          # hump
        for lx, ph in ((-24, 0), (-12, 1.6), (12, 0.8), (22, 2.4)):
            sw = math.sin(t * 6 + ph) * 5
            d.line([(bx + lx, by - 24 + bob), (bx + lx + sw, by)], fill=col, width=5)
    # yoke pole
    d.line([(x + 30, ty - 30), (x + 150, track_y(x + 150) + 36 - 46)], fill=col, width=5)
    # cart body (wooden box with loaded teak logs)
    d.polygon([(x - 70, ty - 58), (x + 40, ty - 58 - 33), (x + 40, ty - 22 - 33), (x - 70, ty - 22)], fill=col)
    for k in range(3):
        d.line([(x - 76, ty - 64 - k * 9), (x + 50, ty - 64 - 33 - k * 9)], fill=(70, 55, 40), width=8)
    # wheels
    for wx in (x - 50, x + 22):
        wy = track_y(wx) + 36 - 24
        R = 26
        d.ellipse((wx - R, wy - R, wx + R, wy + R), outline=col, width=5)
        for k in range(6):
            ang = k * math.pi / 3 + t * 1.6
            d.line([(wx, wy), (wx + R * math.cos(ang), wy + R * math.sin(ang))], fill=col, width=3)
    # cart driver walking alongside
    hx = x + 70
    hy = track_y(hx) + 36
    _person(d, hx, hy, t, pose="walk", col=col)


def _person(d, x, y, t, pose="walk", col=(35, 26, 18), helmet=False, s=1.0):
    h = 62 * s
    if pose == "dig":
        ang = math.sin(t * 3.2) * 0.9
        bend = 14 * s
        d.line([(x, y), (x + 6 * s, y - h * 0.45)], fill=col, width=int(6 * s))
        d.line([(x + 6 * s, y - h * 0.45), (x + bend, y - h * 0.82)], fill=col, width=int(9 * s))
        hx, hy = x + bend + 5 * s, y - h * 0.92
        d.ellipse((hx - 7 * s, hy - 7 * s, hx + 7 * s, hy + 7 * s), fill=col)
        sx, sy = x + bend, y - h * 0.75
        tx, ty = sx + 34 * s * math.cos(-1.0 + ang), sy + 34 * s * math.sin(-1.0 + ang)
        d.line([(sx, sy), (tx, ty)], fill=col, width=int(4 * s))
        d.line([(tx - 9 * s, ty - 4 * s), (tx + 9 * s, ty + 4 * s)], fill=col, width=int(5 * s))
        d.line([(x, y), (x - 8 * s, y - h * 0.4)], fill=col, width=int(6 * s))
    else:
        sw = math.sin(t * 5) * 7 * s if pose == "walk" else 0
        d.line([(x, y - h * 0.45), (x - sw, y)], fill=col, width=int(6 * s))
        d.line([(x, y - h * 0.45), (x + sw, y)], fill=col, width=int(6 * s))
        d.line([(x, y - h * 0.45), (x, y - h * 0.85)], fill=col, width=int(10 * s))
        hy = y - h * 0.95
        d.ellipse((x - 7 * s, hy - 7 * s, x + 7 * s, hy + 7 * s), fill=col)
        if helmet:
            d.chord((x - 10 * s, hy - 13 * s, x + 10 * s, hy + 3 * s), 180, 360, fill=col)
            d.line([(x - 13 * s, hy - 4 * s), (x + 13 * s, hy - 4 * s)], fill=col, width=int(3 * s))
        if pose == "map":
            d.line([(x, y - h * 0.78), (x + 16 * s, y - h * 0.66)], fill=col, width=int(4 * s))
            d.polygon([(x + 12 * s, y - h * 0.8), (x + 34 * s, y - h * 0.76), (x + 32 * s, y - h * 0.58), (x + 10 * s, y - h * 0.62)], fill=(200, 185, 150))


class Scene3:
    dur = 15.8

    def __init__(self):
        self.canvas = build_hillside()
        self.fog = FogTex(13)

    def frame(self, t):
        p = ease(t / self.dur)
        img = self.canvas.copy()
        d = ImageDraw.Draw(img)
        # workers clearing rocks ahead
        for k, wx in enumerate((900, 990, 1110, 1200, 1300)):
            wy = track_y(wx) + 40
            _person(d, wx, wy, t + k * 0.7, pose="dig" if k % 2 == 0 else "walk" if k == 3 else "dig", s=0.95)
        # surveyor with map + officer
        _person(d, 760, track_y(760) + 44, t, pose="map", helmet=True, s=1.05)
        _person(d, 720, track_y(720) + 44, t, pose="stand", helmet=True, s=1.05)
        cx_cart = lerp(80, 520, t / self.dur)
        draw_cart(d, cx_cart, t)
        w = lerp(1340, 1120, p)
        cx = lerp(640, 760, p)
        cy = lerp(1420, 1500, p)
        a = to_arr(view(img, cx, cy, w))
        f = self.fog.get(200 + t * 30, 800)
        Y, _ = yy()
        band = np.exp(-((Y - 820) / 420.0) ** 2) * 0.55 + 0.12
        a = lerp(a, hexc("d9d7cc"), (f * band)[..., None])
        a = grade_sepia(a, 0.2)
        return a


# =====================================================================
# Scene 4: match cut, 1920s dirt track -> modern asphalt ghat road
# =====================================================================
class Scene4:
    dur = 15.2

    def __init__(self):
        self.old = build_aerial("old")
        self.new = build_aerial("new")
        self.fog = FogTex(17)
        self.w0, self.w1 = 3.0, 8.0

    def frame(self, t):
        p = ease(t / self.dur)
        w = lerp(1250, 980, p)
        cx = lerp(760, 700, p)
        cy = lerp(1560, 1380, p)
        f = self.fog.get(100 + t * 16, 700)
        Y, _ = yy()
        dens = (0.16 + 0.3 * np.clip(1 - Y / H, 0, 1))[..., None]
        q = (t - self.w0) / (self.w1 - self.w0)
        out = None
        if q < 1.0:
            ao = to_arr(view(self.old, cx, cy, w))
            ao = lerp(ao, hexc("dcd8c8"), f[..., None] * dens)
            ao = grade_sepia(ao, 0.25)
            out = ao
        if q > 0.0:
            an = to_arr(view(self.new, cx, cy, w))
            an = lerp(an, hexc("e0e6dd"), f[..., None] * dens * 0.8)
            an = an + sun_rays(t, 1000, -200, 0.16)
            an = grade_lush(an, 1.2, 0.05)
            if out is None:
                out = an
            else:
                line = lerp(H + 120, -120, ease(q))
                m = smoothstep(line - 60, line + 60, Y)[..., None]
                out = out * (1 - m) + an * m
                glow = np.exp(-((Y - line) / 22.0) ** 2)[..., None] * np.array([1.0, 0.92, 0.7], np.float32) * 0.55
                out = out + glow
        return out


# =====================================================================
# Scene 5: POV drive through the golden-hour tree canopy
# =====================================================================
class Scene5:
    dur = 16.4
    VPX, VPY = 540, 900
    CAMH = 1.5
    F = 620.0

    def __init__(self):
        rng = np.random.default_rng(51)
        self.rings = []
        zmax = 140.0
        n = 46
        for i in range(n):
            z0 = zmax * i / n
            side_trees = []
            for s in (-1, 1):
                X = s * rng.uniform(5.2, 9.5)
                blobs = [(s * rng.uniform(1.5, 11), rng.uniform(7, 14), rng.uniform(2.2, 4.2), rng.uniform(0.7, 1.2)) for _ in range(5)]
                bushes = [(s * rng.uniform(4.3, 8.5), rng.uniform(0.4, 1.4), rng.uniform(0.7, 1.6)) for _ in range(3)]
                side_trees.append((X, rng.uniform(0.35, 0.7), blobs, bushes))
            self.rings.append((z0, side_trees))
        self.zmax = zmax
        self.speed = 9.0
        Y, X = yy()
        r = np.sqrt((X - self.VPX) ** 2 + ((Y - self.VPY) * 0.9) ** 2)
        self.glow = np.exp(-r / 340.0)
        sky = np.zeros((H, W, 3), np.float32)
        sky[:] = lerp(hexc("f6d79a"), hexc("6b6a3a"), np.clip(r / 1200, 0, 1)[..., None])
        self.sky = sky
        self.tex = noise2d(W, H, 2.4, 2, 77) * 0.6 + noise2d(W, H, 12, 2, 78) * 0.4

    def proj(self, X, Yw, z):
        z = max(z, 0.3)
        return self.VPX + X * self.F / z, self.VPY + (self.CAMH - Yw) * self.F / z

    def frame(self, t):
        img = to_img(self.sky)
        d = ImageDraw.Draw(img, "RGBA")
        haze = hexc("f3cf8a")
        ground = hexc("3b3a1e")
        # ground plane
        d.rectangle((0, self.VPY, W, H), fill=rgb255(ground))
        # roadside verge gradient strips
        for zi in np.linspace(140, 1.2, 70):
            y0 = self.proj(0, 0, zi)[1]
            y1 = self.proj(0, 0, zi * 0.94)[1]
            c = lerp(ground * 1.15, haze, min(1, (zi / 140) ** 0.6))
            d.rectangle((0, y0, W, y1 + 1), fill=rgb255(c))
        # road
        RW = 3.6
        zs = np.linspace(140, 1.0, 90)
        for i in range(len(zs) - 1):
            z0, z1 = zs[i], zs[i + 1]
            xl0, y0 = self.proj(-RW, 0, z0)
            xr0, _ = self.proj(RW, 0, z0)
            xl1, y1 = self.proj(-RW, 0, z1)
            xr1, _ = self.proj(RW, 0, z1)
            c = lerp(hexc("3b3c3e"), haze * 0.95, min(1, (z0 / 140) ** 0.55))
            d.polygon([(xl0, y0), (xr0, y0), (xr1, y1), (xl1, y1)], fill=rgb255(c))
            # edge lines
            for sx in (-RW * 0.93, RW * 0.93):
                a0, _ = self.proj(sx - 0.08, 0, z0)
                b0, _ = self.proj(sx + 0.08, 0, z0)
                a1, _ = self.proj(sx - 0.08, 0, z1)
                b1, _ = self.proj(sx + 0.08, 0, z1)
                lc = lerp(hexc("e8e6dc"), haze, min(1, (z0 / 140) ** 0.55))
                d.polygon([(a0, y0), (b0, y0), (b1, y1), (a1, y1)], fill=rgb255(lc))
        # centre dashes
        travel = t * self.speed
        period, dash = 9.0, 3.2
        k0 = math.floor(travel / period)
        for k in range(k0, k0 + 18):
            zs_ = k * period - travel + 1.5
            ze_ = zs_ + dash
            if ze_ < 1.0:
                continue
            zs_ = max(zs_, 1.0)
            a0, y0 = self.proj(-0.08, 0, zs_)
            b0, _ = self.proj(0.08, 0, zs_)
            a1, y1 = self.proj(-0.08, 0, ze_)
            b1, _ = self.proj(0.08, 0, ze_)
            lc = lerp(hexc("e9d48e"), haze, min(1, (zs_ / 140) ** 0.55))
            d.polygon([(a0, y0), (b0, y0), (b1, y1), (a1, y1)], fill=rgb255(lc))
        # tree rings, far to near
        items = []
        for z0, trees in self.rings:
            z = (z0 - travel) % self.zmax
            if z < 1.2:
                continue
            items.append((z, trees))
        items.sort(key=lambda it: -it[0])
        for z, trees in items:
            fz = min(1.0, (z / self.zmax) ** 0.5)
            # dappled shadow band across the road
            ya = self.proj(0, 0, z)[1]
            yb = self.proj(0, 0, z * 0.9)[1]
            xl, _ = self.proj(-RW, 0, z)
            xr, _ = self.proj(RW, 0, z)
            d.polygon([(xl, ya), (xr, ya), (xr * 1.02, yb), (xl * 0.98, yb)], fill=(10, 12, 4, int(70 * (1 - fz))))
            for X, tw, blobs, bushes in trees:
                tc = lerp(hexc("2a2116"), haze, fz)
                x0, yg = self.proj(X - tw / 2, 0, z)
                x1, yt = self.proj(X + tw / 2, 12, z)
                d.rectangle((x0, yt, x1, yg), fill=rgb255(tc))
                for bx, bh, br in bushes:
                    cx, cy = self.proj(bx, bh * 0.6, z)
                    rr = br * self.F / z
                    d.ellipse((cx - rr, cy - rr * 0.7, cx + rr, cy + rr * 0.5), fill=rgb255(lerp(hexc("22301a"), haze, fz)))
                for bx, by, br, sh in blobs:
                    cx, cy = self.proj(bx, by, z)
                    rr = br * self.F / z
                    base = lerp(hexc("1c2a12") * sh, haze, fz)
                    d.ellipse((cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8), fill=rgb255(base))
                    # rim light toward the sun
                    rim = lerp(hexc("8a8a3a"), haze, fz)
                    ox = -np.sign(bx) * rr * 0.25
                    d.ellipse((cx + ox - rr * 0.55, cy + rr * 0.2 - rr * 0.45, cx + ox + rr * 0.55, cy + rr * 0.2 + rr * 0.45), fill=rgb255(rim) + (90,))
        a = to_arr(img)
        a = a * (0.82 + 0.36 * self.tex)[..., None]
        # radial zoom blur for forward motion
        acc = a.copy()
        im0 = to_img(a)
        for k, sc in enumerate((1.012, 1.025, 1.04)):
            ww, hh = W / sc, H / sc
            bx = self.VPX - self.VPX / sc
            by = self.VPY - self.VPY / sc
            acc += to_arr(im0.resize((W, H), Image.BILINEAR, box=(bx, by, bx + ww, by + hh)))
        a = acc / 4
        # golden glow, flare and haze
        g = self.glow[..., None]
        a = a + g * np.array([1.0, 0.78, 0.42], np.float32) * 0.55
        Y, X = yy()
        for k, (fx, fr, fa) in enumerate(((0.35, 60, 0.10), (0.7, 26, 0.12), (1.15, 90, 0.06), (1.5, 40, 0.08))):
            px = self.VPX + (W * 0.15 - self.VPX) * fx
            py = self.VPY + (H * 0.85 - self.VPY) * fx
            rr = np.sqrt((X - px) ** 2 + (Y - py) ** 2)
            a = a + (smoothstep(fr, fr * 0.6, rr) * fa)[..., None] * np.array([1.0, 0.85, 0.6], np.float32)
        a = a + sun_rays(t, self.VPX, self.VPY - 40, 0.12, (1.0, 0.85, 0.55))
        a = grade_lush(a, 1.12, 0.06)
        return a
