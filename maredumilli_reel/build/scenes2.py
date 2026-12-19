"""v2 scenes: people building the road, police column, traffic, modern works, POV with traffic."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from common import *  # noqa
import scenes as S1
import people as P
import vehicles as V

KW, KH = 1600, 2844
RK = 0.14  # road slope (rises to the right)
ROAD_Y0 = 1880


def road_y(x):
    return ROAD_Y0 - RK * x


ROAD_ANG = math.degrees(math.atan(RK))

# ---- figure palettes ----
TRIBAL = P.Fig("man")
TRIBAL2 = P.Fig("man", cloth=(196, 170, 130), cloth_d=(150, 128, 96), headc=(180, 60, 40))
WOMAN1 = P.Fig("woman", cloth=(150, 58, 46), cloth_d=(108, 40, 32), head="bun")
WOMAN2 = P.Fig("woman", cloth=(60, 96, 120), cloth_d=(40, 66, 86), head="bun")
WOMAN3 = P.Fig("woman", cloth=(176, 130, 40), cloth_d=(126, 92, 28), head="bun")
BRIT = dict(kind="brit", cloth=(196, 186, 150), cloth_d=(150, 140, 110), top=(204, 194, 160), head="topee",
            headc=(226, 220, 200), skin=(222, 184, 154))
POLICE = dict(kind="police", cloth=(150, 128, 88), cloth_d=(110, 94, 64), top=(152, 130, 90), head="cap", headc=(40, 40, 58))
WORKER = dict(kind="worker", cloth=(60, 70, 96), cloth_d=(40, 50, 70), top=(232, 110, 30), head="helmet", headc=(240, 220, 40))


def fig(base, **kw):
    d = dict(base)
    d.update(kw)
    k = d.pop("kind")
    return P.Fig(k, **d)


def build_side(era, seed=41):
    """Side-view hillside with the ghat road band. era: survey | build | rebel | traffic | works."""
    rng = np.random.default_rng(seed)
    y = np.arange(KH, dtype=np.float32)[:, None]
    a = np.zeros((KH, KW, 3), np.float32)
    a[:] = lerp(hexc("8a9396"), hexc("dcd8c8"), np.clip(np.arange(KH, dtype=np.float32) / 1150.0, 0, 1)[:, None])[:, None, :]
    clouds = noise2d(KW, KH, 320, 4, seed)
    a = lerp(a, hexc("f2eee4"), (smoothstep(0.5, 0.9, clouds) * 0.4 * (y < 1200))[..., None])
    for k, (base, col, amp) in enumerate([(800, hexc("aab0a6"), 90), (900, hexc("85907e"), 110), (1010, hexc("5f6f58"), 120)]):
        prof = base + amp * noise1d(KW, 450, 4, seed + 10 + k)
        m = (y >= prof[None, :])
        tex = noise2d(KW, KH, 40, 3, seed + 40 + k)[..., None]
        a = np.where(m[..., None], col * (0.9 + 0.2 * tex), a)
    img = to_img(a)
    d = ImageDraw.Draw(img)
    pal = [hexc("1b2a15"), hexc("31482a"), hexc("4f6a3c"), hexc("80975f")]
    xs = np.arange(KW)
    hill_top = 1180 + 110 * noise1d(KW, 380, 4, seed + 3) - 0.10 * xs
    d.polygon([(i, hill_top[i]) for i in range(0, KW, 10)] + [(KW, KH), (0, KH)], fill=rgb255(pal[0]))
    road_w = {"survey": 0, "build": 70, "rebel": 72, "traffic": 120, "works": 128}[era]
    crowns = []
    for _ in range(3000):
        cx = rng.uniform(-40, KW + 40)
        ht = hill_top[int(np.clip(cx, 0, KW - 1))]
        cy = rng.uniform(ht + 10, KH + 40)
        ry = road_y(cx)
        gap_top = 150 if era != "survey" else 60
        if ry - gap_top < cy < ry + road_w + 120:
            continue
        r = 18 + 52 * np.clip((cy - 1000) / 1700, 0, 1) + rng.uniform(-6, 10)
        crowns.append((cy, cx, r))
    crowns.sort()
    for cy, cx, r in crowns:
        d.rectangle((cx - r * 0.08, cy, cx + r * 0.08, cy + r * 1.1), fill=rgb255(pal[0] * 0.7))
        S1._draw_crown(d, cx, cy, r, rng.uniform(0.8, 1.15), pal, rng, light_dir=(-0.2, -0.6))
    rock = hexc("6f6352")
    if era == "survey":
        # rough slope band, a cleared strip and marker stakes
        for xx in range(-20, KW + 20, 3):
            ry = road_y(xx)
            d.line([(xx, ry - 60), (xx, ry + 110)], fill=rgb255(hexc("4a4a30") * (0.85 + 0.15 * math.sin(xx / 13.0))), width=4)
        for _ in range(400):
            xx = rng.uniform(-20, KW + 20)
            ry = road_y(xx) + rng.uniform(-50, 100)
            r = rng.uniform(8, 26)
            d.ellipse((xx - r, ry - r * 0.7, xx + r, ry + r * 0.7), fill=rgb255(pal[int(rng.integers(0, 3))] * rng.uniform(0.8, 1.1)))
        for xx in range(60, KW, 130):
            ry = road_y(xx) + 30
            d.line([(xx, ry), (xx, ry - 46)], fill=(190, 170, 130), width=5)
            d.polygon([(xx, ry - 46), (xx + 18, ry - 40), (xx, ry - 34)], fill=(236, 232, 220))
        # tent on a flat spot
        tx, ty = 230, road_y(230) + 70
        d.polygon([(tx - 110, ty), (tx, ty - 120), (tx + 110, ty)], fill=(214, 204, 176))
        d.polygon([(tx - 20, ty), (tx, ty - 120), (tx + 20, ty)], fill=(120, 110, 90))
    else:
        for xx in range(-20, KW + 20, 3):
            ry = road_y(xx)
            wall_h = 120 + 18 * math.sin(xx / 41.0)
            d.line([(xx, ry - wall_h), (xx, ry)], fill=rgb255(rock * (0.85 + 0.15 * math.sin(xx / 11.0))), width=4)
        for _ in range(320):
            xx = rng.uniform(-20, KW + 20)
            ry = road_y(xx) - rng.uniform(10, 120)
            r = rng.uniform(5, 18)
            d.ellipse((xx - r, ry - r * 0.7, xx + r, ry + r * 0.7), fill=rgb255(rock * rng.uniform(0.6, 1.15)))
        if era in ("traffic", "works"):
            surf = hexc("8d8070") if era == "traffic" else hexc("7d766c")
        else:
            surf = hexc("aa8b5f")
        x_end = 860 if era == "build" else KW + 20
        for xx in range(-20, int(x_end), 2):
            ry = road_y(xx)
            d.line([(xx, ry), (xx, ry + road_w)], fill=rgb255(surf * (0.93 + 0.07 * math.sin(xx / 5.0))), width=3)
        if era in ("build", "rebel"):
            for off in (road_w * 0.3, road_w * 0.68):
                d.line([(-20, road_y(-20) + off), (x_end, road_y(x_end) + off)], fill=rgb255(surf * 0.72), width=4)
        if era == "build":
            # unfinished stretch: rough rubble, bushes and a standing tree on the line
            for _ in range(260):
                xx = rng.uniform(860, KW + 20)
                ry = road_y(xx) + rng.uniform(-10, road_w + 20)
                r = rng.uniform(8, 24)
                d.ellipse((xx - r, ry - r * 0.7, xx + r, ry + r * 0.7), fill=rgb255(rock * rng.uniform(0.6, 1.1)))
            for _ in range(40):
                xx = rng.uniform(1150, KW + 20)
                ry = road_y(xx) + rng.uniform(0, road_w)
                S1._draw_crown(d, xx, ry - 20, rng.uniform(20, 34), rng.uniform(0.8, 1.1), pal, rng)
        # retaining wall below the road (dressed stone blocks)
        x_wall = 640 if era == "build" else KW + 20
        for xx in range(-20, int(x_wall), 26):
            for row in range(4):
                ry = road_y(xx) + road_w + row * 22
                off = 13 if row % 2 else 0
                c = hexc("8a7d68") * rng.uniform(0.75, 1.1)
                d.rectangle((xx + off, ry, xx + off + 24, ry + 20), fill=rgb255(c), outline=rgb255(c * 0.6))
        if era in ("traffic", "works"):
            # parapet stones painted black & white along the outer edge
            for k, xx in enumerate(range(0, KW, 46)):
                ry = road_y(xx) + road_w - 6
                d.rectangle((xx, ry - 26, xx + 14, ry), fill=(236, 234, 228) if k % 2 == 0 else (34, 32, 30))
            # milestone
            mx = 1180
            my = road_y(mx) - 6
            d.rounded_rectangle((mx, my - 70, mx + 44, my), radius=18, fill=(236, 232, 220))
            d.rectangle((mx, my - 70, mx + 44, my - 46), fill=(236, 200, 40) if era == "works" else (220, 60, 40))
        if era == "works":
            # centre line on the finished (left) part is painted per frame; mark the road edge
            pass
    img = img.filter(ImageFilter.GaussianBlur(0.7))
    img = to_img(S1.leaf_texture(to_arr(img), seed + 9, 2.0, 0.38))
    fg = Image.new("RGBA", (KW, KH), (0, 0, 0, 0))
    df = ImageDraw.Draw(fg)
    for _ in range(110):
        fx = rng.choice([rng.uniform(-100, 280), rng.uniform(KW - 300, KW + 100)])
        fy = rng.uniform(KH - 700, KH + 100)
        r = rng.uniform(50, 130)
        df.ellipse((fx - r, fy - r * 0.6, fx + r, fy + r * 0.6), fill=rgb255(pal[0] * 0.6) + (255,))
    fg = fg.filter(ImageFilter.GaussianBlur(6))
    img = img.convert("RGBA")
    img.alpha_composite(fg)
    return img.convert("RGB")


def paste_vehicle(img, kind, x, s, t, facing=1, lane=0, **kw):
    """Paste a side-view vehicle; x = left end on the road, lane = px below the road's inner edge."""
    sp = V.sprite(kind, s, t, **kw)
    if facing < 0:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    w0, h0 = sp.size
    sp = sp.rotate(ROAD_ANG, resample=Image.BICUBIC, expand=True)
    a = math.radians(ROAD_ANG)
    off = h0 / 2 - 20
    gx = x + w0 / 2
    gy = road_y(gx) + lane
    cx = gx - off * math.sin(a)
    cy = gy - off * math.cos(a)
    img.paste(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)), sp)


class SideScene:
    era = "build"
    grade = "sepia"
    dur = 12.0
    cam = ((800, 1750, 1500), (800, 1750, 1300))  # (cx, cy, w) start -> end

    def __init__(self):
        self.canvas = build_side(self.era, seed=41)
        self.fog = S1.FogTex(23)

    def draw(self, img, d, t, dust):
        pass

    def frame(self, t):
        img = self.canvas.copy()
        d = ImageDraw.Draw(img, "RGBA")
        dust = []
        self.draw(img, d, t, dust)
        if dust:
            P.dust_puffs(d, dust, t)
        p = ease(t / self.dur)
        (c0, c1) = self.cam
        cx, cy, w = [lerp(a, b, p) for a, b in zip(c0, c1)]
        a = to_arr(view(img, cx, cy, w))
        f = self.fog.get(150 + t * 25, 700)
        Y, _ = S1.yy()
        band = np.exp(-((Y - 700) / 480.0) ** 2) * 0.45 + 0.08
        a = lerp(a, hexc("dad8cc"), (f * band)[..., None])
        return self.finish(a, t)

    def finish(self, a, t):
        if self.grade == "sepia":
            return grade_sepia(a, 0.24)
        if self.grade == "dusk":
            a = grade_sepia(a, 0.18)
            Y, _ = S1.yy()
            tint = lerp(np.array([1.18, 0.78, 0.55], np.float32), np.array([0.85, 0.75, 0.78], np.float32), np.clip(Y / H, 0, 1)[..., None])
            return a * tint * 0.92
        if self.grade == "seventies":  # faded 1970s colour film
            L = lum(a)[..., None]
            a = lerp(L, a, 0.75)
            a = a * np.array([1.06, 1.0, 0.86], np.float32) + np.array([0.05, 0.04, 0.02], np.float32)
            return a * 0.92 + 0.04
        return grade_lush(a, 1.12, 0.04)


# ---------------------------------------------------------------------
class SurveyScene(SideScene):
    era = "survey"
    dur = 11.4
    cam = ((520, 1830, 820), (820, 1790, 640))

    def draw(self, img, d, t, dust):
        # tethered horse and supply horse-cart near the tent
        paste_vehicle(img, "horse_cart", 330, 0.42, 0.0, 1, lane=40, canopy=(150, 130, 100), people=0)
        V._horse(d, 60, road_y(60) + 120, 0.4, t * 0.15)
        # theodolite on tripod with officer looking through it
        tx = 640
        ty = road_y(tx) + 60
        for dx in (-30, 0, 30):
            d.line([(tx, ty - 95), (tx + dx, ty)], fill=(80, 60, 40), width=5)
        d.rectangle((tx - 16, ty - 120, tx + 22, ty - 95), fill=(170, 150, 90))
        d.line([(tx + 22, ty - 112), (tx + 48, ty - 116)], fill=(60, 50, 40), width=6)
        P.draw_fig(d, tx - 50, ty, 175, 1, fig(BRIT), "survey", 0)
        P.draw_fig(d, tx - 160, ty + 8, 180, 1, fig(BRIT), "map", 0)
        P.draw_fig(d, tx - 230, ty + 12, 170, 1, TRIBAL, "point", t * 1.5)
        # staff-man far along the line
        sx = 1180
        P.draw_fig(d, sx, road_y(sx) + 50, 150, -1, TRIBAL2, "stand", 0)
        P.draw_fig(d, sx - 8, road_y(sx) + 50, 150, -1, P.Fig("man", tool="staff"), "stand", 0)
        # chainmen walking with the surveyor's chain
        u = (t * 38) % 500
        c1 = 760 + u
        P.draw_fig(d, c1, road_y(c1) + 70, 160, 1, TRIBAL, "walk", t * 5)
        c2 = c1 - 220
        P.draw_fig(d, c2, road_y(c2) + 70, 160, 1, TRIBAL2, "walk", t * 5 + 1)
        d.line([(c2 + 16, road_y(c2) + 70 - 85), (c1 - 10, road_y(c1) + 70 - 85)], fill=(120, 116, 108), width=2)
        # porters bringing equipment (boxes on heads) and bush-cutters
        for k in range(3):
            px = 300 - k * 90 + (t * 30) % 60
            P.draw_fig(d, px + 300, road_y(px + 300) + 130, 150, 1, [WOMAN1, TRIBAL, WOMAN2][k], "carry", t * 4.5 + k)
        for k, bx in enumerate((1330, 1430)):
            P.draw_fig(d, bx, road_y(bx) + 40, 160, -1, P.Fig("man", tool="axe"), "chop", t * 3 + k * 1.3, dust)


class BuildScene(SideScene):
    era = "build"
    dur = 12.8
    cam = ((540, 1850, 820), (1080, 1770, 620))

    def draw(self, img, d, t, dust):
        rng = np.random.default_rng(3)
        # bullock cart with stones rolling slowly on the finished track
        bx = 60 + t * 22
        paste_vehicle(img, "bullock_cart", bx, 0.42, t, 1, lane=30, load="stones")
        # basket carriers looping from the quarry (right) to the retaining wall (left)
        carriers = [WOMAN1, WOMAN2, TRIBAL, WOMAN3, TRIBAL2, WOMAN1, WOMAN2]
        for k, fg_ in enumerate(carriers):
            u = ((t * 34 + k * 95) % 700)
            x = 980 - u
            P.draw_fig(d, x, road_y(x) + 55, 150, -1, fg_, "carry", t * 4.6 + k)
        # stone breakers sitting near piles by the wall
        for k, sx in enumerate((120, 230, 340, 470)):
            P.draw_fig(d, sx, road_y(sx) + 150, 140, 1 if k % 2 else -1, P.Fig("man", tool="hammer"), "hammer_sit", t * 5 + k * 1.7, dust)
            for j in range(6):
                rx = sx + 30 + j * 9 - 25
                d.ellipse((rx - 9, road_y(sx) + 140 - j % 2 * 6, rx + 9, road_y(sx) + 152), fill=(150, 140, 125))
        # pick swingers on the rough stretch
        for k, px in enumerate((900, 960, 1040, 1120, 1210, 1290)):
            P.draw_fig(d, px, road_y(px) + 52, 160, 1, P.Fig("man", tool="pick", headc=[(220, 210, 190), (180, 60, 40)][k % 2]), "pick", t * 3.4 + k * 1.1, dust)
        # crowbar team levering a boulder
        bxo = 1380
        byo = road_y(bxo) + 30
        d.ellipse((bxo - 60, byo - 80, bxo + 60, byo + 20), fill=(110, 102, 90))
        d.ellipse((bxo - 40, byo - 70, bxo + 10, byo - 30), fill=(140, 132, 118))
        for k, lx in enumerate((1300, 1250)):
            P.draw_fig(d, lx, road_y(lx) + 50, 158, 1, P.Fig("man", tool="crowbar"), "lever", t * 2 + k)
        # rope team hauling a log out of the line
        lx0 = 1000 + 8 * math.sin(t * 0.8)
        ly0 = road_y(lx0) + 20
        d.line([(lx0 - 120, ly0 + 40), (lx0 + 60, ly0 + 10)], fill=(96, 70, 46), width=26)
        for k in range(5):
            rx = lx0 - 170 - k * 52
            P.draw_fig(d, rx, road_y(rx) + 60, 150, -1, [TRIBAL, TRIBAL2][k % 2], "pull", t * 2.4 + k * 0.5)
        d.line([(lx0 - 120, ly0 + 40), (lx0 - 170 - 4 * 52 - 30, road_y(lx0 - 400) + 60 - 85)], fill=(150, 130, 100), width=3)
        # axe men felling a tree on the line
        tx = 1500
        d.rectangle((tx - 14, road_y(tx) - 260, tx + 14, road_y(tx) + 60), fill=(70, 54, 38))
        S1._draw_crown(d, tx, road_y(tx) - 300, 90, 1.0, [hexc("1b2a15"), hexc("31482a"), hexc("4f6a3c"), hexc("80975f")], rng)
        for k, ax in enumerate((tx - 60, tx + 60)):
            P.draw_fig(d, ax, road_y(ax) + 60, 160, 1 if k == 0 else -1, P.Fig("man", tool="axe"), "chop", t * 3.2 + k * 1.5, dust)
        # diggers with mamoti (spade)
        for k, gx in enumerate((700, 770)):
            P.draw_fig(d, gx, road_y(gx) + 60, 150, 1, P.Fig("man", tool="spade"), "dig", t * 2.6 + k)
        # maistry with umbrella and a British officer on horseback
        mx = 560
        P.draw_fig(d, mx, road_y(mx) + 40, 165, 1, P.Fig("man", top=(230, 226, 216), tool="umbrella"), "stand", 0)
        hx = 760 + 15 * math.sin(t * 0.3)
        V._horse(d, hx, road_y(hx + 100) + 45, 0.62, t * 0.25)
        P.draw_fig(d, hx + 92, road_y(hx + 100) + 45 - 70, 150, 1, fig(BRIT), "sit_cart", 0)


class CloseScene:
    """Ground-level close-up: women carrying stone baskets, men breaking stones, dust."""
    dur = 11.0

    def __init__(self):
        base = build_side("build", seed=41)
        bg = base.crop((560, 1500, 1260, 2744)).resize((W + 200, int((W + 200) * 16 / 9)), Image.BICUBIC)
        self.bg = bg.filter(ImageFilter.GaussianBlur(9))
        rng = np.random.default_rng(8)
        heap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dh = ImageDraw.Draw(heap)
        for _ in range(260):
            x = rng.uniform(-50, W + 50)
            y = rng.uniform(1650, H + 60)
            r = rng.uniform(14, 40) * (0.6 + (y - 1600) / 600)
            c = hexc("8f8470") * rng.uniform(0.6, 1.15)
            dh.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=rgb255(c) + (255,))
            dh.ellipse((x - r * 0.5, y - r * 0.6, x + r * 0.2, y - r * 0.1), fill=rgb255(c * 1.25) + (255,))
        self.heap = heap
        self.fog = S1.FogTex(31)

    def frame(self, t):
        p = ease(t / self.dur)
        ox = 100 * p
        img = self.bg.crop((int(ox), 60, int(ox) + W, 60 + H)).convert("RGB")
        d = ImageDraw.Draw(img, "RGBA")
        # mid-ground path with a line of basket carriers walking left
        path_y = 1260
        d.rectangle((0, path_y - 10, W, path_y + 60), fill=(150, 126, 90, 140))
        line = [WOMAN1, WOMAN2, TRIBAL, WOMAN3, WOMAN1, TRIBAL2, WOMAN2]
        for k, fg_ in enumerate(line):
            x = W + 200 - ((t * 70 + k * 210) % (W + 420))
            P.draw_fig(d, x, path_y + 30, 360, -1, fg_, "carry", t * 4.2 + k)
        # men with crowbar behind (left)
        P.draw_fig(d, 150, path_y + 10, 300, 1, P.Fig("man", tool="crowbar"), "lever", t * 2)
        d.ellipse((300, path_y - 150, 480, path_y + 20), fill=(112, 104, 92))
        img = img.convert("RGBA")
        img.alpha_composite(self.heap)
        d = ImageDraw.Draw(img, "RGBA")
        dust = []
        # large foreground stone breakers
        P.draw_fig(d, 250, 1790, 640, 1, P.Fig("man", tool="hammer"), "hammer_sit", t * 4.4, dust)
        P.draw_fig(d, 860, 1830, 600, -1, P.Fig("man", tool="hammer", headc=(180, 60, 40)), "hammer_sit", t * 4.4 + 2.1, dust)
        P.dust_puffs(d, dust, t)
        if dust:
            for (x, y) in dust:
                d.ellipse((x - 60, y - 40, x + 60, y + 30), fill=(220, 205, 175, 60))
        a = to_arr(img)
        f = self.fog.get(t * 40, 900)
        a = lerp(a, hexc("dcd3c0"), (f * 0.16)[..., None])
        return grade_sepia(a, 0.26)


class RebelScene(SideScene):
    era = "rebel"
    grade = "dusk"
    dur = 17.6
    cam = ((1000, 1450, 1400), (640, 1850, 780))

    def __init__(self):
        super().__init__()
        # warriors on the ridge are drawn into the static canvas as silhouettes
        d = ImageDraw.Draw(self.canvas)
        sil = P.Fig("man", cloth=(26, 20, 16), cloth_d=(20, 16, 12), skin=(26, 20, 16), headc=(26, 20, 16))
        xs = np.arange(KW)
        prof = 1010 + 120 * noise1d(KW, 450, 4, 41 + 12)
        for k, x in enumerate((1040, 1110, 1170, 1250, 1320, 1400)):
            P.draw_fig(d, x, prof[x] + 6, 120, -1, sil, "bow" if k % 2 == 0 else "stand", 0)
            if k % 2:
                P.draw_fig(d, x, prof[x] + 6, 120, -1, P.Fig("man", cloth=(26, 20, 16), cloth_d=(20, 16, 12), skin=(26, 20, 16), tool="lathi"), "stand", 0)

    def draw(self, img, d, t, dust):
        # column of armed police marching up the track, officer on horseback leading
        for k in range(16):
            x = -100 + t * 60 - k * 70
            if -150 < x < KW + 100:
                P.draw_fig(d, x, road_y(x) + 50, 175, 1, fig(POLICE), "march", t * 5.2 + k * 0.35)
        hx = -100 + t * 60 + 60
        V._horse(d, hx, road_y(hx + 100) + 55, 0.6, t * 0.9)
        P.draw_fig(d, hx + 90, road_y(hx + 100) + 55 - 68, 150, 1, fig(BRIT), "sit_cart", 0)
        # supply bullock cart at the rear
        paste_vehicle(img, "bullock_cart", -1400 + t * 60, 0.42, t, 1, lane=30, load="logs")


class TrafficScene(SideScene):
    """1960s-80s: bamboo lorries, timber lorries, RTC buses, horse carts, people."""
    era = "traffic"
    grade = "seventies"
    dur = 14.2
    cam = ((800, 1850, 920), (860, 1840, 760))

    def draw(self, img, d, t, dust):
        L = KW + 1400
        flows = [  # kind, speed px/s, start offset, facing, lane, kwargs, scale
            ("lorry", 120, 0, 1, 40, dict(load="bamboo"), 0.48),
            ("bus", 135, 900, 1, 40, dict(), 0.5),
            ("lorry", 110, 1800, 1, 40, dict(load="logs", body=(40, 120, 70), cab=(200, 40, 40)), 0.48),
            ("horse_cart", 70, 500, -1, 95, dict(canopy=(140, 40, 30)), 0.42),
            ("lorry", 125, 1500, -1, 95, dict(load="bamboo", body=(220, 160, 40), cab=(30, 110, 160)), 0.46),
            ("bullock_cart", 45, 2300, -1, 95, dict(load="stones"), 0.42),
            ("bus", 140, 2700, -1, 95, dict(body=(176, 44, 40)), 0.48),
        ]
        items = []
        for kind, v, off, f, lane, kw, s in flows:
            u = (off + v * t) % L
            x = (u - 700) if f > 0 else (KW + 700 - u)
            items.append((lane, kind, x, s, f, kw))
        items.sort(key=lambda it: it[0])  # far lane first
        for lane, kind, x, s, f, kw in items:
            if -900 < x < KW + 100:
                paste_vehicle(img, kind, x, s, t, f, lane=lane, **kw)
        # people walking along the road edge
        walkers = [(WOMAN1, "carry", 1), (P.Fig("man", prop="bamboo"), "shoulder", 1), (WOMAN2, "carry", -1),
                   (TRIBAL2, "walk", -1), (P.Fig("man", prop="log"), "shoulder", 1), (WOMAN3, "carry", 1)]
        for k, (fg_, pn, f) in enumerate(walkers):
            u = (t * 40 + k * 300) % (KW + 400)
            x = u - 200 if f > 0 else KW + 200 - u
            P.draw_fig(d, x, road_y(x) + 112, 140, f, fg_, pn, t * 4.5 + k)


class WorksScene(SideScene):
    """Modern road works: roller, tar truck, excavator, crew in hi-vis, flagman, waiting bus."""
    era = "works"
    grade = "lush"
    dur = 10.6
    cam = ((520, 1870, 820), (960, 1830, 660))

    def draw(self, img, d, t, dust):
        front = 420 + t * 70
        # fresh black asphalt up to the roller
        for xx in range(-20, int(front), 3):
            ry = road_y(xx)
            d.line([(xx, ry + 4), (xx, ry + 124)], fill=(34, 34, 36), width=4)
        for xx in range(-20, int(front) - 120, 60):
            d.line([(xx, road_y(xx) + 64), (xx + 30, road_y(xx + 30) + 64)], fill=(240, 240, 230), width=5)
        # steam from hot tar
        for k in range(10):
            sx = front - 40 - k * 35
            sy = road_y(sx) - 10 - (t * 40 + k * 23) % 90
            d.ellipse((sx - 26, sy - 18, sx + 26, sy + 18), fill=(240, 240, 240, 50))
        paste_vehicle(img, "roller", front - 260, 0.5, t, 1, lane=30)
        paste_vehicle(img, "tar_truck", front + 160, 0.48, t, 1, lane=30)
        V._excavator(d, 1250, road_y(1400) + 70, 0.55, t)
        crew = [("rake", 0), ("rake", 1.3), ("dig", 0.6), ("rake", 2.0), ("walk", 0.4)]
        for k, (pn, ph) in enumerate(crew):
            cx = front - 360 + k * 55
            P.draw_fig(d, cx, road_y(cx) + 110, 150, 1 if k % 2 else -1, fig(WORKER, tool="rake" if pn == "rake" else ("spade" if pn == "dig" else None)), pn, t * 2.6 + ph)
        P.draw_fig(d, 300, road_y(300) + 120, 155, -1, fig(WORKER), "flag", t * 2.0)
        paste_vehicle(img, "bus", -330, 0.5, 0.0, 1, lane=30, body=(40, 140, 80), trim=(240, 236, 220))


# ---------------------------------------------------------------------
class ForestPeople(S1.Scene2):
    """Scene 2 forest with Koya / Konda Reddi villagers walking the trail."""
    dur = 14.2

    def frame(self, t):
        p = ease(t / self.dur) * 0.6 + 0.4 * (t / self.dur)
        a = None
        walkers = [(WOMAN1, "carry", 0.0), (P.Fig("man", prop="bamboo"), "shoulder", 0.22), (WOMAN2, "carry", 0.45),
                   (P.Fig("man", tool="lathi"), "walk", 0.62)]
        for i, (lay, k) in enumerate(zip(self.layers, self.rates)):
            s = 1.0 + k * p
            bw, bh = S1.LW / s, S1.LH / s
            ax, ay = S1.VP[0], S1.VP[1] + 50
            fx, fy = ax / S1.LW, ay / S1.LH
            box = (ax - fx * bw, ay - fy * bh, ax + (1 - fx) * bw, ay + (1 - fy) * bh)
            im = lay.resize((W, H), Image.BILINEAR, box=box)
            arr = np.asarray(im, np.float32) / 255.0
            a = arr[..., :3].copy() if a is None else composite_rgba(a, arr)
            if i == 0:
                # villagers walking away along the trail, drawn in ground-layer space
                fimg = to_img(a)
                d = ImageDraw.Draw(fimg)
                for fg_, pn, off in walkers:
                    u = np.clip(0.95 - (t / self.dur) * 0.55 - off * 0.35, 0.05, 1.0)
                    ly = S1.VP[1] + u * (S1.LH - S1.VP[1]) * 0.85
                    cxl, hw = S1._trail(np.array([ly], np.float32))
                    lx = cxl[0] + (off - 0.3) * hw[0] * 0.6
                    sx = (lx - box[0]) / (box[2] - box[0]) * W
                    sy = (ly - box[1]) / (box[3] - box[1]) * H
                    hpx = 40 + 520 * u ** 1.6
                    P.draw_fig(d, sx, sy, hpx, -1 if off > 0.3 else 1, fg_, pn, t * 4.0 + off * 7)
                a = to_arr(fimg)
            if i == 2:
                f = self.fog.get(t * 22, 900)
                a = lerp(a, hexc("d4d5c6"), (f * 0.35)[..., None])
        a = a + S1.sun_rays(t, 160, -200, 0.16, (1.0, 0.95, 0.82))
        return grade_sepia(a, 0.25)


class MatchCut(S1.Scene4):
    dur = 8.0

    def __init__(self):
        super().__init__()
        self.w0, self.w1 = 1.2, 5.2


class PovTraffic(S1.Scene5):
    """Golden-hour POV with oncoming buses and bamboo / timber lorries."""
    dur = 15.6

    def __init__(self):
        super().__init__()
        self.oncoming = [("bus", 45.0, 1.9), ("lorry_bamboo", 110.0, 1.9), ("lorry_logs", 175.0, 1.9), ("bus", 250.0, 1.9)]
        self.vspeed = 11.0

    def frame(self, t):
        a = super().frame(t)
        img = to_img(a)
        haze = hexc("f3cf8a")
        for kind, z0, X in self.oncoming:
            z = z0 - (self.speed + self.vspeed) * t
            if 2.0 < z < 140:
                sc = self.F / z / 100.0
                sp = V.front(kind, sc)
                fz = min(1.0, (z / 140) ** 0.55)
                arr = np.asarray(sp, np.float32) / 255.0
                arr[..., :3] = arr[..., :3] * (1 - fz) + haze * fz
                arr[..., :3] *= 0.85
                sp = Image.fromarray((arr * 255).astype(np.uint8), "RGBA")
                gx, gy = self.proj(X, 0, z)
                img.paste(sp, (int(gx - sp.width / 2), int(gy - sp.height)), sp)
        return to_arr(img)
