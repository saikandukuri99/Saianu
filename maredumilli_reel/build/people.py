"""Articulated, animated human figures drawn with PIL (side view)."""
import math
from PIL import ImageDraw


def _ell(fn, box, *a, **kw):
    x0, y0, x1, y1 = box
    return fn((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), *a, **kw)


SKIN = (92, 62, 42)
SKIN_D = (64, 42, 28)
WHITE_CLOTH = (226, 216, 196)
WHITE_D = (168, 158, 140)


def _pt(o, ang, L, f):
    """Point from origin o at angle ang (radians, 0 = straight down, + = forward)."""
    return (o[0] + f * math.sin(ang) * L, o[1] + math.cos(ang) * L)


class Fig:
    def __init__(self, kind="man", cloth=WHITE_CLOTH, cloth_d=WHITE_D, skin=SKIN, top=None, head="turban",
                 headc=(220, 210, 190), tool=None, prop=None):
        self.kind, self.cloth, self.cloth_d, self.skin = kind, cloth, cloth_d, skin
        self.skin_d = tuple(int(c * 0.7) for c in skin)
        self.top, self.head, self.headc, self.tool, self.prop = top, head, headc, tool, prop


def pose(name, ph):
    """Return joint angles (degrees). Keys: lean, lt, lk, rt, rk (thigh/knee), la, le, ra, re (arm/elbow)."""
    s = math.sin(ph)
    c = math.cos(ph)
    if name == "walk":
        return dict(lean=4, lt=24 * s, lk=max(0, -28 * s) + 6, rt=-24 * s, rk=max(0, 28 * s) + 6,
                    la=-20 * s, le=-14, ra=20 * s, re=-14, bob=abs(c) * 0.012)
    if name == "carry":  # basket on head, both hands up
        return dict(lean=2, lt=20 * s, lk=max(0, -24 * s) + 5, rt=-20 * s, rk=max(0, 24 * s) + 5,
                    la=168, le=-35, ra=-170, re=35, bob=abs(c) * 0.01, basket=True)
    if name == "shoulder":  # load (bamboo/log) on shoulder
        return dict(lean=8, lt=20 * s, lk=max(0, -24 * s) + 5, rt=-20 * s, rk=max(0, 24 * s) + 5,
                    la=-150, le=-60, ra=18 * s, re=-14, bob=abs(c) * 0.01)
    if name == "pick":  # swinging crowbar / pickaxe, fast down-swing
        u = (ph / (2 * math.pi)) % 1.0
        sw = 1 - (u / 0.7) if u < 0.7 else (u - 0.7) / 0.3
        arm = -175 + 235 * (1 - sw)  # raised -> struck
        return dict(lean=18 + 22 * (1 - sw), lt=18, lk=14, rt=-14, rk=8, la=arm, le=-10, ra=arm + 6, re=-12,
                    bob=0, strike=u > 0.66 and u < 0.74)
    if name == "hammer_sit":
        u = (ph / (2 * math.pi)) % 1.0
        sw = 1 - (u / 0.6) if u < 0.6 else (u - 0.6) / 0.4
        return dict(lean=30, lt=88, lk=-150, rt=80, rk=-140, la=-120 + 150 * (1 - sw), le=-40 * sw, ra=50, re=-60,
                    bob=0, sit=True, strike=u > 0.57 and u < 0.65)
    if name == "lever":
        return dict(lean=48 + 6 * s, lt=-8, lk=10, rt=-34, rk=6, la=70 + 8 * s, le=-10, ra=64 + 8 * s, re=-14, bob=0)
    if name == "pull":
        return dict(lean=-26 + 5 * s, lt=24, lk=8, rt=-8, rk=22, la=78, le=0, ra=84, re=0, bob=0)
    if name == "dig":  # spade / mamoti
        return dict(lean=34 + 14 * s, lt=14, lk=18, rt=-12, rk=10, la=40 + 30 * s, le=-30, ra=30 + 30 * s, re=-40, bob=0)
    if name == "chop":  # axe at tree, horizontal swing
        return dict(lean=10, lt=14, lk=10, rt=-12, rk=8, la=-90 + 120 * (0.5 + 0.5 * s), le=-10, ra=-80 + 120 * (0.5 + 0.5 * s),
                    re=-10, bob=0, strike=s > 0.95)
    if name == "survey":  # bent to look through theodolite
        return dict(lean=38, lt=6, lk=6, rt=-10, rk=6, la=60, le=-50, ra=55, re=-55, bob=0)
    if name == "map":
        return dict(lean=4, lt=6, lk=4, rt=-6, rk=4, la=40, le=-70, ra=36, re=-75, bob=0, mapheld=True)
    if name == "point":
        return dict(lean=2, lt=6, lk=4, rt=-8, rk=4, la=95 + 5 * s, le=0, ra=10, re=-10, bob=0)
    if name == "march":
        return dict(lean=3, lt=22 * s, lk=max(0, -26 * s) + 6, rt=-22 * s, rk=max(0, 26 * s) + 6,
                    la=40, le=-120, ra=22 * s, re=-10, bob=abs(c) * 0.012, rifle=True)
    if name == "bow":
        return dict(lean=0, lt=8, lk=4, rt=-8, rk=4, la=80, le=0, ra=70, re=-60, bob=0, bowheld=True)
    if name == "rake":
        return dict(lean=26, lt=14, lk=10, rt=-14, rk=10, la=48 + 18 * s, le=-20, ra=36 + 18 * s, re=-28, bob=0)
    if name == "flag":
        return dict(lean=0, lt=6, lk=4, rt=-6, rk=4, la=110 + 25 * s, le=-10, ra=8, re=-8, bob=0, flagheld=True)
    if name == "sit_cart":
        return dict(lean=6, lt=80, lk=-80, rt=76, rk=-76, la=55, le=-20, ra=50, re=-24, bob=0, sit=True)
    return dict(lean=0, lt=4, lk=3, rt=-4, rk=3, la=8, le=-6, ra=-6, re=-6, bob=0)


def draw_fig(d, x, y, h, f, fig, pname, ph, dust=None):
    """Draw figure with feet at (x, y), height h px, facing f (+1 right / -1 left)."""
    p = pose(pname, ph)
    r = math.radians
    w_limb = max(2, int(h * 0.065))
    w_leg = max(2, int(h * 0.075))
    bob = p.get("bob", 0) * h
    sit = p.get("sit", False)
    hip = (x, y - h * (0.30 if sit else 0.52) - bob)
    lean = r(p["lean"])
    neck = (hip[0] + f * math.sin(lean) * h * 0.30, hip[1] - math.cos(lean) * h * 0.30)
    shoulder = (hip[0] + f * math.sin(lean) * h * 0.27, hip[1] - math.cos(lean) * h * 0.27)
    head = (neck[0] + f * math.sin(lean) * h * 0.075, neck[1] - math.cos(lean) * h * 0.075)
    hr = h * 0.062

    def leg(t, k, col, colc):
        kn = _pt(hip, r(t), h * 0.25, f)
        ft = _pt(kn, r(t + k * -1) if False else r(t - k), h * 0.25, f)
        d.line([hip, kn], fill=colc, width=w_leg + 2, joint="curve")
        d.line([kn, ft], fill=col, width=w_leg, joint="curve")
        _ell(d.ellipse, (kn[0] - w_leg / 2, kn[1] - w_leg / 2, kn[0] + w_leg / 2, kn[1] + w_leg / 2), fill=col)
        d.line([ft, (ft[0] + f * h * 0.05, ft[1])], fill=col, width=max(2, w_leg - 1))
        return kn, ft

    def arm(a, e, col):
        el = _pt(shoulder, r(a), h * 0.17, f)
        hd = _pt(el, r(a + e), h * 0.16, f)
        d.line([shoulder, el], fill=col, width=w_limb, joint="curve")
        d.line([el, hd], fill=col, width=max(2, w_limb - 1), joint="curve")
        _ell(d.ellipse, (hd[0] - w_limb * 0.6, hd[1] - w_limb * 0.6, hd[0] + w_limb * 0.6, hd[1] + w_limb * 0.6), fill=col)
        return el, hd

    legc = fig.skin if fig.kind in ("man", "woman") else fig.cloth
    legc_d = fig.skin_d if fig.kind in ("man", "woman") else fig.cloth_d
    # far limbs first (darker)
    arm(p["ra"], p["re"], fig.skin_d if fig.top is None else tuple(int(v * 0.7) for v in fig.top))
    leg(p["rt"], p["rk"], legc_d, fig.cloth_d if fig.kind == "man" else legc_d)
    # torso
    tw = h * 0.085
    nx, ny = math.cos(lean) * tw, math.sin(lean) * tw * f
    torso = [(hip[0] - nx * 0.9 * f, hip[1] - ny * 0.9), (hip[0] + nx * 0.9 * f, hip[1] + ny * 0.9),
             (shoulder[0] + nx * f, shoulder[1] + ny), (shoulder[0] - nx * f, shoulder[1] - ny)]
    tcol = fig.top if fig.top is not None else fig.skin
    if fig.kind == "woman":
        tcol = fig.cloth
    d.polygon(torso, fill=tcol)
    # near leg + lower garment
    kn, ft = leg(p["lt"], p["lk"], legc, fig.cloth if fig.kind == "man" else legc)
    if fig.kind == "man":
        # dhoti: cloth from hip to knee
        d.polygon([(hip[0] - tw * 1.1, hip[1] - h * 0.02), (hip[0] + tw * 1.1, hip[1] - h * 0.02),
                   (kn[0] + tw * 0.7, kn[1] + h * 0.03), (kn[0] - tw * 0.9, kn[1] + h * 0.03)], fill=fig.cloth)
    elif fig.kind == "woman" and not sit:
        # saree skirt to ankle + drape over shoulder
        d.polygon([(hip[0] - tw * 1.2, hip[1] - h * 0.04), (hip[0] + tw * 1.2, hip[1] - h * 0.04),
                   (x + tw * 1.7, y - h * 0.04), (x - tw * 1.7, y - h * 0.04)], fill=fig.cloth)
        d.line([(hip[0] - f * tw, hip[1]), (shoulder[0] + f * tw * 0.6, shoulder[1])], fill=fig.cloth_d, width=max(2, int(tw * 0.9)))
    # near arm
    acol = fig.skin if fig.top is None else fig.top
    el, hd = arm(p["la"], p["le"], acol)
    # head
    _ell(d.ellipse, (head[0] - hr, head[1] - hr, head[0] + hr, head[1] + hr), fill=fig.skin)
    if fig.head == "turban":
        _ell(d.ellipse, (head[0] - hr * 1.1, head[1] - hr * 1.25, head[0] + hr * 1.1, head[1] - hr * 0.05), fill=fig.headc)
    elif fig.head == "bun":
        _ell(d.ellipse, (head[0] - f * hr * 1.5, head[1] - hr * 0.6, head[0] - f * hr * 0.6, head[1] + hr * 0.3), fill=(30, 22, 18))
        d.chord((head[0] - hr, head[1] - hr, head[0] + hr, head[1] + hr), 180, 360, fill=(30, 22, 18))
    elif fig.head == "topee":  # pith helmet
        d.chord((head[0] - hr * 1.25, head[1] - hr * 1.9, head[0] + hr * 1.25, head[1] + hr * 0.5), 180, 360, fill=fig.headc)
        d.line([(head[0] - hr * 1.6, head[1] - hr * 0.6), (head[0] + hr * 1.6, head[1] - hr * 0.6)], fill=fig.headc, width=max(2, int(hr * 0.35)))
    elif fig.head == "cap":
        _ell(d.rectangle, (head[0] - hr * 1.0, head[1] - hr * 1.5, head[0] + hr * 1.0, head[1] - hr * 0.3), fill=fig.headc)
    elif fig.head == "helmet":
        d.chord((head[0] - hr * 1.2, head[1] - hr * 1.5, head[0] + hr * 1.2, head[1] + hr * 0.4), 180, 360, fill=fig.headc)
    # tools / props held by the near hand
    tool = fig.tool
    strike = p.get("strike", False)
    tc = (60, 46, 34)
    metal = (120, 116, 110)
    a_hand = r(p["la"] + p["le"])
    if tool == "pick":
        tip = _pt(hd, a_hand, h * 0.36, f)
        d.line([hd, tip], fill=tc, width=max(2, int(h * 0.025)))
        hx, hy = math.cos(a_hand) * h * 0.11 * f, -math.sin(a_hand) * h * 0.11
        d.line([(tip[0] - hx, tip[1] - hy), (tip[0] + hx, tip[1] + hy)], fill=metal, width=max(2, int(h * 0.03)))
        if strike and dust is not None:
            dust.append((tip[0], tip[1]))
    elif tool == "crowbar":
        tip = _pt(hd, a_hand, h * 0.5, f)
        d.line([_pt(hd, a_hand, -h * 0.08, f), tip], fill=metal, width=max(2, int(h * 0.028)))
    elif tool == "hammer":
        tip = _pt(hd, a_hand, h * 0.2, f)
        d.line([hd, tip], fill=tc, width=max(2, int(h * 0.025)))
        _ell(d.ellipse, (tip[0] - h * 0.035, tip[1] - h * 0.035, tip[0] + h * 0.035, tip[1] + h * 0.035), fill=metal)
        if strike and dust is not None:
            dust.append((tip[0], tip[1] + h * 0.03))
    elif tool == "spade":
        tip = _pt(hd, a_hand, h * 0.38, f)
        d.line([hd, tip], fill=tc, width=max(2, int(h * 0.025)))
        _ell(d.ellipse, (tip[0] - h * 0.05, tip[1] - h * 0.03, tip[0] + h * 0.05, tip[1] + h * 0.05), fill=metal)
    elif tool == "axe":
        tip = _pt(hd, a_hand, h * 0.3, f)
        d.line([hd, tip], fill=tc, width=max(2, int(h * 0.025)))
        d.polygon([tip, _pt(tip, a_hand + 1.6, h * 0.06, f), _pt(tip, a_hand - 0.4, h * 0.07, f)], fill=metal)
    elif tool == "rake":
        tip = _pt(hd, a_hand, h * 0.45, f)
        d.line([hd, tip], fill=tc, width=max(2, int(h * 0.022)))
        d.line([(tip[0] - h * 0.06, tip[1]), (tip[0] + h * 0.06, tip[1])], fill=metal, width=max(2, int(h * 0.03)))
    elif tool == "rope":
        end = (hd[0] + f * h * 1.6, hd[1] + h * 0.12)
        d.line([hd, end], fill=(150, 130, 100), width=max(2, int(h * 0.02)))
    elif tool == "staff":  # survey staff, striped
        top = (hd[0], hd[1] - h * 0.75)
        bot = (hd[0], y)
        n = 8
        for i in range(n):
            ya = bot[1] + (top[1] - bot[1]) * i / n
            yb = bot[1] + (top[1] - bot[1]) * (i + 1) / n
            d.line([(hd[0], ya), (hd[0], yb)], fill=(235, 230, 220) if i % 2 == 0 else (150, 40, 30), width=max(2, int(h * 0.03)))
    elif tool == "umbrella":
        top = (hd[0], hd[1] - h * 0.45)
        d.line([hd, top], fill=(40, 30, 24), width=max(2, int(h * 0.02)))
        d.chord((top[0] - h * 0.32, top[1] - h * 0.2, top[0] + h * 0.32, top[1] + h * 0.2), 180, 360, fill=(30, 26, 24))
    elif tool == "lathi":
        top = (hd[0], hd[1] - h * 0.5)
        d.line([(hd[0], y - 2), top], fill=tc, width=max(2, int(h * 0.022)))
    if p.get("basket"):
        bx, by = head[0], head[1] - hr * 1.3
        bw = h * 0.17
        d.chord((bx - bw, by - bw * 0.7, bx + bw, by + bw * 0.5), 0, 180, fill=(132, 102, 64))
        for k in range(5):
            sx = bx - bw * 0.7 + k * bw * 0.35
            _ell(d.ellipse, (sx - bw * 0.2, by - bw * 0.35, sx + bw * 0.2, by + bw * 0.05), fill=(150, 142, 128))
    if p.get("rifle"):
        butt = (shoulder[0] + f * h * 0.10, shoulder[1] + h * 0.16)
        muzzle = (shoulder[0] - f * h * 0.20, shoulder[1] - h * 0.40)
        d.line([butt, muzzle], fill=(40, 32, 26), width=max(2, int(h * 0.03)))
    if p.get("mapheld"):
        d.polygon([(hd[0] - f * h * 0.02, hd[1] - h * 0.08), (hd[0] + f * h * 0.16, hd[1] - h * 0.06),
                   (hd[0] + f * h * 0.15, hd[1] + h * 0.06), (hd[0] - f * h * 0.03, hd[1] + h * 0.04)], fill=(214, 200, 165))
    if p.get("bowheld"):
        bx = hd[0]
        d.arc((bx - h * 0.12, hd[1] - h * 0.38, bx + h * 0.12, hd[1] + h * 0.38), 270 if f > 0 else 90, 90 if f > 0 else 270,
              fill=(40, 30, 22), width=max(2, int(h * 0.025)))
        d.line([(bx, hd[1] - h * 0.37), (bx, hd[1] + h * 0.37)], fill=(160, 150, 130), width=1)
    if p.get("flagheld"):
        top = _pt(hd, r(p["la"] + p["le"]), h * 0.25, f)
        d.line([hd, top], fill=(40, 30, 24), width=max(2, int(h * 0.02)))
        d.polygon([top, (top[0] + f * h * 0.14, top[1] + h * 0.03), (top[0], top[1] + h * 0.1)], fill=(220, 40, 30))
    if fig.prop == "bamboo":  # long bamboo bundle on shoulder
        a = (shoulder[0] - f * h * 0.55, shoulder[1] + h * 0.06)
        b = (shoulder[0] + f * h * 0.7, shoulder[1] - h * 0.12)
        for k in range(3):
            d.line([(a[0], a[1] + k * 3), (b[0], b[1] + k * 3)], fill=(176, 160, 96), width=max(2, int(h * 0.018)))
    elif fig.prop == "log":
        a = (shoulder[0] - f * h * 0.35, shoulder[1] - h * 0.02)
        b = (shoulder[0] + f * h * 0.45, shoulder[1] - h * 0.06)
        d.line([a, b], fill=(96, 70, 46), width=max(3, int(h * 0.07)))
    if fig.top == (232, 110, 30):  # hi-vis vest stripe
        mid = ((torso[0][0] + torso[2][0]) / 2, (torso[0][1] + torso[2][1]) / 2)
        d.line([(mid[0] - tw, mid[1]), (mid[0] + tw, mid[1])], fill=(230, 230, 200), width=max(1, int(h * 0.015)))
    return head


def dust_puffs(d, pts, t, seed=0):
    """Soft dust clouds at strike points (drawn onto an RGBA-capable Draw)."""
    for i, (x, y) in enumerate(pts):
        for k in range(5):
            ang = (i * 37 + k * 71) % 360
            r = 6 + k * 4
            ox, oy = math.cos(math.radians(ang)) * r * 1.4, -abs(math.sin(math.radians(ang))) * r
            _ell(d.ellipse, (x + ox - r, y + oy - r, x + ox + r, y + oy + r), fill=(205, 190, 160, 70))
        for k in range(6):
            ang = math.radians(200 + k * 25)
            L = 10 + 4 * k
            d.line([(x, y), (x + math.cos(ang) * L, y + math.sin(ang) * L)], fill=(230, 220, 200, 140), width=2)
