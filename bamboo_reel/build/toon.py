"""Storybook-cartoon drawing kit (pycairo) for the bamboo crafts reel.
Clean dark outlines, flat bright colours with one soft shade, big expressive faces, jointed limbs for animation."""
import math

import cairo

PI = math.pi


def c(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def dark(col, t=0.25):
    return mix(col, (0.12, 0.06, 0.04), t)


def light(col, t=0.25):
    return mix(col, (1, 1, 1), t)


# ------------------------------------------------------------------ palette (visual lock)
INK = c("3B2418")
EMERALD, EMERALD_D, EMERALD_L = c("1FA36B"), c("137A50"), c("63CF8F")
LEAF, LEAF_D, LEAF_L = c("4DB847"), c("2E8A35"), c("8ADB62")
BAMBOO, BAMBOO_D, BAMBOO_L = c("E9B949"), c("B98426"), c("F8DE8C")
GREENBAM, GREENBAM_D, GREENBAM_L = c("6CC04A"), c("3E8E2E"), c("B6E67A")
TERRA, TERRA_D, TERRA_L = c("D2603A"), c("A3442A"), c("EE8E66")
MAGENTA, CRAFTGREEN = c("E2338E"), c("1E9E4A")
SKY_T, SKY_B = c("5EC8F2"), c("C9F0FF")
SUN = c("FFD54A")
SKIN, SKIN_D, SKIN_L = c("A8673F"), c("85492A"), c("C98A5E")
HAIR = c("221613")
WHITE = (1, 1, 1)
SAREES = [c("E2338E"), c("F28C28"), c("2CA58D"), c("7B4FC9"), c("E84A3C"), c("1E88E5"), c("F2C230")]
BLOUSES = [c("1E9E4A"), c("7B4FC9"), c("F2C230"), c("E2338E"), c("1E88E5"), c("E84A3C")]
SHIRTS = [c("F7F3E8"), c("3FA9F5"), c("F2C230"), c("E84A3C"), c("8BC34A"), c("FF8A3D")]
LUNGIS = [c("2E5FA8"), c("F7F3E8"), c("1E9E4A"), c("8E44AD"), c("D2603A")]


def src(ctx, col, a=1.0):
    ctx.set_source_rgba(col[0], col[1], col[2], a)


def ell(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, 2 * PI)
    ctx.restore()


def rr(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -PI / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, PI / 2)
    ctx.arc(x + r, y + h - r, r, PI / 2, PI)
    ctx.arc(x + r, y + r, r, PI, 3 * PI / 2)
    ctx.close_path()


def poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def smooth_poly(ctx, pts, closed=True):
    """catmull-rom through pts as cubic beziers"""
    n = len(pts)
    P = pts + pts[:3] if closed else [pts[0]] + pts + [pts[-1]]
    ctx.move_to(*(P[1] if not closed else P[0]))
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0, p1, p2, p3 = (P[i - 1] if closed else P[i]), (P[i] if closed else P[i + 1]), \
            (P[i + 1] if closed else P[i + 2]), (P[i + 2] if closed else P[i + 3])
        if closed:
            p0, p1, p2, p3 = P[(i - 1) % n], P[i % n], P[(i + 1) % n], P[(i + 2) % n]
        ctx.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                     p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])
    if closed:
        ctx.close_path()


def fo(ctx, col, lw, a=1.0, ink=INK):
    """fill + clean outline"""
    src(ctx, col, a)
    ctx.fill_preserve()
    src(ctx, ink, a)
    ctx.set_line_width(lw)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()


def stroke_line(ctx, pts, w, col, lw, a=1.0, ink=INK, cap=cairo.LINE_CAP_ROUND):
    """thick outlined stroke (limbs, poles)"""
    for width, cc in ((w + 2 * lw, ink), (w, col)):
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        src(ctx, cc, a)
        ctx.set_line_width(width)
        ctx.set_line_cap(cap)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()


def soft_shadow(ctx, x, y, rx, ry, a=0.22):
    g = cairo.RadialGradient(x, y, 0, x, y, rx)
    g.add_color_stop_rgba(0, 0.1, 0.05, 0.02, a)
    g.add_color_stop_rgba(1, 0.1, 0.05, 0.02, 0)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, ry / rx)
    ctx.translate(-x, -y)
    ctx.set_source(g)
    ctx.arc(x, y, rx, 0, 2 * PI)
    ctx.fill()
    ctx.restore()


# ------------------------------------------------------------------ face
def head(ctx, x, y, s, d=1, fem=False, blink=0.0, talk=0.0, smile=1.0, towel=None, look=0.0, kid=False, lw=3.0):
    """big round cartoon head centred at (x,y); d = facing (-1..1, 0 = front)"""
    R = 46 * s
    off = d * 9 * s
    if fem:  # hair volume behind + bun
        ell(ctx, x - d * 6 * s, y + 4 * s, R * 1.06, R * 1.08)
        fo(ctx, HAIR, lw)
        bx = x - d * 40 * s if abs(d) > 0.2 else x
        by = y + (6 * s if abs(d) > 0.2 else -R * 0.95)
        ctx.arc(bx, by, 17 * s, 0, 2 * PI)
        fo(ctx, HAIR, lw)
        # jasmine
        for k in range(5):
            a = -PI * 0.15 + k * 0.32
            ctx.arc(bx + math.cos(a) * 19 * s, by - math.sin(a) * 16 * s, 4.2 * s, 0, 2 * PI)
            fo(ctx, c("FFFBEA"), lw * 0.5)
    # ears
    for sx in (-1, 1):
        if d * sx < -0.6:
            continue
        ell(ctx, x + sx * R * 0.93 + off * 0.3, y + 6 * s, 9 * s, 12 * s)
        fo(ctx, SKIN, lw)
        if fem:
            ctx.arc(x + sx * R * 0.93 + off * 0.3, y + 22 * s, 4.5 * s, 0, 2 * PI)
            fo(ctx, c("FFC93C"), lw * 0.5)
    # face
    ell(ctx, x, y, R, R * (1.02 if not kid else 0.98))
    fo(ctx, SKIN, lw)
    ell(ctx, x - 10 * s + off * 0.4, y - 14 * s, R * 0.55, R * 0.42)
    src(ctx, SKIN_L, 0.35)
    ctx.fill()
    # hair cap
    ctx.move_to(x - R * 1.0, y + 2 * s)
    ctx.curve_to(x - R * 1.08, y - R * 1.35, x + R * 1.08, y - R * 1.35, x + R * 1.0, y + 2 * s)
    if fem:
        ctx.curve_to(x + R * 0.8, y - R * 0.45, x + 6 * s, y - R * 0.62, x + off * 0.2, y - R * 0.55)
        ctx.curve_to(x - 6 * s, y - R * 0.62, x - R * 0.8, y - R * 0.45, x - R, y + 2 * s)
    else:
        ctx.curve_to(x + R * 0.9, y - R * 0.5, x + R * 0.3 + off, y - R * 0.68, x - R * 0.2 + off, y - R * 0.55)
        ctx.curve_to(x - R * 0.55, y - R * 0.5, x - R * 0.9, y - R * 0.35, x - R, y + 2 * s)
    fo(ctx, HAIR, lw)
    if towel is not None:  # head towel / turban
        ctx.move_to(x - R * 1.06, y - R * 0.3)
        ctx.curve_to(x - R * 1.1, y - R * 1.3, x + R * 1.1, y - R * 1.3, x + R * 1.06, y - R * 0.3)
        ctx.curve_to(x + R * 0.5, y - R * 0.55, x - R * 0.5, y - R * 0.55, x - R * 1.06, y - R * 0.3)
        fo(ctx, towel, lw)
        ctx.move_to(x - R * 0.9, y - R * 0.62)
        ctx.curve_to(x - R * 0.3, y - R * 0.82, x + R * 0.3, y - R * 0.82, x + R * 0.9, y - R * 0.62)
        src(ctx, dark(towel, 0.3))
        ctx.set_line_width(lw * 0.8)
        ctx.stroke()
    # eyes
    ex = 17 * s
    ey = y + 2 * s
    for sx in (-1, 1):
        cx = x + sx * ex + off
        if d * sx < -0.5:
            cx = x + sx * ex * 0.6 + off
        h = 12 * s * (1 - 0.92 * blink)
        ell(ctx, cx, ey, 9.5 * s, max(h, 1.2 * s))
        fo(ctx, WHITE, lw * 0.8)
        if blink < 0.6:
            px = cx + (d * 2.5 + look * 3) * s
            ell(ctx, px, ey + 1 * s, 6 * s, min(7.5 * s, h * 0.8))
            src(ctx, c("2A1A12"))
            ctx.fill()
            ctx.arc(px + 2.2 * s, ey - 2.4 * s, 2.2 * s, 0, 2 * PI)
            src(ctx, WHITE)
            ctx.fill()
        # brow
        ctx.move_to(cx - 9 * s, ey - 17 * s)
        ctx.curve_to(cx - 3 * s, ey - 22 * s, cx + 4 * s, ey - 22 * s, cx + 9 * s, ey - 18 * s)
        src(ctx, HAIR)
        ctx.set_line_width(3.4 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    # blush
    for sx in (-1, 1):
        ell(ctx, x + sx * 27 * s + off, y + 18 * s, 8 * s, 4.5 * s)
        src(ctx, c("E8606A"), 0.35)
        ctx.fill()
    # nose
    ctx.move_to(x + off + d * 3 * s, y + 6 * s)
    ctx.curve_to(x + off + d * 8 * s, y + 13 * s, x + off + d * 4 * s, y + 16 * s, x + off - d * 1 * s, y + 15 * s)
    src(ctx, SKIN_D)
    ctx.set_line_width(2.4 * s)
    ctx.stroke()
    # mouth
    mx, my = x + off * 1.1, y + 26 * s
    if talk > 0.08:
        ell(ctx, mx, my, 8.5 * s, (3 + 7 * talk) * s)
        fo(ctx, c("8E2A2A"), lw * 0.7)
        ell(ctx, mx, my + (2 + 4 * talk) * s, 5 * s, 2.4 * talk * s + 0.5)
        src(ctx, c("E8707A"))
        ctx.fill()
    else:
        ctx.move_to(mx - 11 * s, my - 2 * s)
        ctx.curve_to(mx - 4 * s, my + 7 * s * smile, mx + 4 * s, my + 7 * s * smile, mx + 11 * s, my - 2 * s)
        src(ctx, c("6A2420"))
        ctx.set_line_width(3.2 * s)
        ctx.stroke()
    if fem:  # bindi
        ctx.arc(x + off * 0.9, y - 16 * s, 3.6 * s, 0, 2 * PI)
        src(ctx, c("D7192A"))
        ctx.fill()


# ------------------------------------------------------------------ body rig
def _pt(x, y, a, L):
    return x + math.sin(a) * L, y + math.cos(a) * L


def arm(ctx, sx, sy, a1, a2, s, sleeve, lw, d=1, hand=True, bangle=None):
    """shoulder at (sx,sy); a1 = upper arm angle from straight down (+ = forward), a2 = elbow bend"""
    ex, ey = _pt(sx, sy, a1 * d, 46 * s)
    hx, hy = _pt(ex, ey, (a1 + a2) * d, 44 * s)
    stroke_line(ctx, [(sx, sy), (ex, ey)], 21 * s, sleeve if sleeve else SKIN, lw)
    stroke_line(ctx, [(ex, ey), (hx, hy)], 17 * s, SKIN, lw)
    if sleeve:
        stroke_line(ctx, [(sx, sy), _pt(sx, sy, a1 * d, 24 * s)], 23 * s, sleeve, lw)
    if bangle:
        bx, by = _pt(ex, ey, (a1 + a2) * d, 34 * s)
        ctx.arc(bx, by, 9 * s, 0, 2 * PI)
        src(ctx, bangle)
        ctx.set_line_width(3.5 * s)
        ctx.stroke()
    if hand:
        ctx.arc(hx, hy, 11 * s, 0, 2 * PI)
        fo(ctx, SKIN, lw)
    return hx, hy


def leg(ctx, hx, hy, a1, a2, s, lw, d=1, cloth=None, cloth_len=0.0):
    kx, ky = _pt(hx, hy, a1 * d, 58 * s)
    fx, fy = _pt(kx, ky, (a1 - a2) * d, 56 * s)
    stroke_line(ctx, [(hx, hy), (kx, ky)], 25 * s, SKIN, lw)
    stroke_line(ctx, [(kx, ky), (fx, fy)], 21 * s, SKIN, lw)
    # foot
    ell(ctx, fx + d * 9 * s, fy + 3 * s, 16 * s, 7 * s)
    fo(ctx, SKIN_D, lw)
    return fx, fy


class Person:
    """side / three-quarter cartoon villager. feet at (x, y). height ~ 340*s"""

    def __init__(self, fem=False, top=None, bottom=None, towel=None, kid=False, bare=False, seed=0):
        self.fem, self.top, self.bottom, self.towel, self.kid, self.bare = fem, top, bottom, towel, kid, bare
        self.seed = seed

    def draw(self, ctx, x, y, s, d=1, u=0.0, pose="stand", P=None, face=0.6, talk=0.0, lw=3.2, carry=None):
        """pose: stand | walk | carry (pole on shoulder) | chop | sit | split | weave | wave | tie | show
        P: optional dict overriding angles. face: head turn toward camera (0 = profile-ish 1 = facing camera)"""
        if self.kid:
            s *= 0.7
        P = dict(P or {})
        blink = 1.0 if (u * 0.9 + self.seed * 0.37) % 3.1 < 0.12 else 0.0
        ph = u * 2 * PI * 1.05 + self.seed
        bob = 0.0
        lean = 0.0
        legF = legB = (0.0, 0.0)
        armF, armB = (0.12, 0.35), (-0.1, 0.3)
        hipy = 116 * s
        seated = False
        if pose in ("walk", "carry"):
            sw = math.sin(ph)
            legF = (0.42 * sw, max(0, -math.cos(ph)) * 0.6)
            legB = (-0.42 * sw, max(0, math.cos(ph)) * 0.6)
            bob = abs(math.cos(ph)) * 5 * s
            armF = (-0.45 * sw, 0.35 + 0.2 * max(0, -sw))
            armB = (0.45 * sw, 0.35 + 0.2 * max(0, sw))
            lean = 0.05
            if pose == "carry":
                armF = (2.5, -1.9)
                armB = (2.3, -2.0)
                lean = 0.1
        elif pose == "chop":
            k = 0.5 - 0.5 * math.cos(u * 2 * PI * 0.9 + self.seed)
            k = k ** 2.2
            armF = (2.7 - 1.9 * k, -0.4 + 0.2 * k)
            armB = (2.6 - 1.9 * k, -0.6 + 0.2 * k)
            lean = -0.05 + 0.22 * k
            legF, legB = (0.3, 0.1), (-0.25, 0.0)
            P.setdefault("tool_ang", (2.7 - 1.9 * k) + 0.6)
        elif pose in ("sit", "split", "weave"):
            seated = True
        elif pose == "wave":
            armF = (2.6 + 0.35 * math.sin(u * 2 * PI * 1.6), -0.5 + 0.3 * math.sin(u * 2 * PI * 1.6))
            armB = (-0.1, 0.3)
        elif pose == "show":
            armF = (1.35, 0.25)
            armB = (-0.1, 0.3)
        elif pose == "tie":
            k = math.sin(u * 2 * PI * 0.8 + self.seed)
            armF = (1.7 + 0.25 * k, -0.9 + 0.2 * k)
            armB = (1.5 - 0.2 * k, -1.0)
            lean = 0.08
        armF = P.get("armF", armF)
        armB = P.get("armB", armB)
        lean = P.get("lean", lean)
        top = self.top or SHIRTS[self.seed % len(SHIRTS)]
        bottom = self.bottom or (SAREES if self.fem else LUNGIS)[self.seed % 5]
        soft_shadow(ctx, x, y + 2 * s, 70 * s, 14 * s)
        ctx.save()
        ctx.translate(x, y - bob)
        if seated:
            out = self._seated(ctx, s, d, u, pose, P, face, talk, lw, top, bottom, blink)
            ctx.restore()
            return out
        # body frame: feet at 0; hip at -hipy
        hx, hy = 0, -hipy
        ctx.translate(0, 0)
        tor = 104 * s
        # lean pivot at hip
        ctx.save()
        ctx.translate(hx, hy)
        ctx.rotate(lean * d)
        shy = -tor + 12 * s
        hands = {}
        # back arm
        hands["B"] = arm(ctx, -d * 10 * s, shy, armB[0], armB[1], s, None if self.bare else dark(top, 0.12), lw, d,
                         bangle=c("2E8BD9") if self.fem else None)
        ctx.restore()
        # legs
        if self.fem:
            for k, (a1, a2) in enumerate((legB, legF)):
                fx, fy = _pt(hx, hy, a1 * d, 108 * s)
                ell(ctx, fx + d * 9 * s, fy + 4 * s - max(0, a2) * 10 * s, 15 * s, 7 * s)
                fo(ctx, SKIN_D, lw)
        else:
            leg(ctx, hx - d * 4 * s, hy, legB[0], legB[1], s, lw, d)
            leg(ctx, hx + d * 4 * s, hy, legF[0], legF[1], s, lw, d)
        ctx.save()
        ctx.translate(hx, hy)
        ctx.rotate(lean * d)
        # lower garment
        if self.fem:
            sway = (legF[0] - legB[0]) * 12 * s
            smooth_poly(ctx, [(-32 * s, -8 * s), (32 * s, -8 * s), (44 * s + sway, 104 * s), (0, 110 * s), (-44 * s + sway, 104 * s)])
            fo(ctx, bottom, lw)
            for k in range(3):  # pleats
                xx = (-14 + 14 * k) * s
                ctx.move_to(xx, 20 * s)
                ctx.line_to(xx * 1.35 + sway * 0.8, 100 * s)
                src(ctx, dark(bottom, 0.25))
                ctx.set_line_width(2.2 * s)
                ctx.stroke()
            rr(ctx, -44 * s + sway, 94 * s, 88 * s, 12 * s, 5 * s)
            fo(ctx, c("F2C230"), lw * 0.7)
        else:
            smooth_poly(ctx, [(-30 * s, -6 * s), (30 * s, -6 * s), (34 * s + legF[0] * 14 * s, 58 * s),
                              (-34 * s + legB[0] * 14 * s, 58 * s)])
            fo(ctx, bottom, lw)
            ctx.move_to(-30 * s, 46 * s)
            ctx.line_to(32 * s, 46 * s)
            src(ctx, dark(bottom, 0.25))
            ctx.set_line_width(2.5 * s)
            ctx.stroke()
        # torso
        if self.bare:
            smooth_poly(ctx, [(-28 * s, 0), (28 * s, 0), (34 * s, -tor + 18 * s), (0, -tor), (-34 * s, -tor + 18 * s)])
            fo(ctx, SKIN, lw)
            # towel across shoulder
            poly(ctx, [(-d * 30 * s, -tor + 10 * s), (-d * 18 * s, -tor + 2 * s), (d * 30 * s, -14 * s), (d * 20 * s, -4 * s)])
            fo(ctx, self.towel or c("F7F3E8"), lw * 0.8)
        else:
            smooth_poly(ctx, [(-30 * s, 2 * s), (30 * s, 2 * s), (36 * s, -tor + 20 * s), (0, -tor - 2 * s), (-36 * s, -tor + 20 * s)])
            fo(ctx, top, lw)
            if self.fem:
                # midriff + pallu across the chest
                rr(ctx, -27 * s, -14 * s, 54 * s, 14 * s, 5 * s)
                fo(ctx, SKIN, lw * 0.7)
                poly(ctx, [(-d * 34 * s, -tor + 16 * s), (-d * 14 * s, -tor + 4 * s), (d * 34 * s, -6 * s), (d * 26 * s, 8 * s)])
                fo(ctx, bottom, lw)
                ctx.move_to(-d * 24 * s, -tor + 12 * s)
                ctx.line_to(d * 30 * s, 0)
                src(ctx, c("F2C230"))
                ctx.set_line_width(4 * s)
                ctx.stroke()
            else:
                ctx.move_to(0, -tor + 6 * s)
                ctx.line_to(0, -4 * s)
                src(ctx, dark(top, 0.22))
                ctx.set_line_width(2.4 * s)
                ctx.stroke()
                for k in range(3):
                    ctx.arc(d * 4 * s, -tor + (26 + 22 * k) * s, 2.6 * s, 0, 2 * PI)
                    src(ctx, dark(top, 0.3))
                    ctx.fill()
        # neck + head
        stroke_line(ctx, [(d * 2 * s, -tor + 4 * s), (d * 4 * s, -tor - 14 * s)], 20 * s, SKIN, lw)
        hdx, hdy = d * 6 * s, -tor - 54 * s
        if carry == "pole_shoulder":
            pass
        head(ctx, hdx, hdy, s, d * (1 - face), self.fem, blink, talk, 1.0, self.towel if not self.bare else None,
             kid=self.kid, lw=lw)
        # front arm
        hands["F"] = arm(ctx, d * 12 * s, shy, armF[0], armF[1], s, None if self.bare else top, lw, d,
                         bangle=c("E2338E") if self.fem else None)
        hands["head"] = (hdx, hdy)
        m = ctx.get_matrix()
        ctx.restore()
        ctx.restore()
        # world coords of hands
        out = {}
        for k, (px, py) in hands.items():
            wx, wy = m.transform_point(px, py)
            out[k] = ctx.device_to_user(wx, wy) if False else (wx, wy)
        return out

    def _seated(self, ctx, s, d, u, pose, P, face, talk, lw, top, bottom, blink):
        """cross-legged on the ground, facing three-quarter; returns hand positions (device coords)"""
        k = math.sin(u * 2 * PI * (1.3 if pose == "split" else 0.9) + self.seed)
        # crossed legs / saree lap
        smooth_poly(ctx, [(-70 * s, -6 * s), (70 * s, -6 * s), (60 * s, -40 * s), (0, -52 * s), (-60 * s, -40 * s)])
        fo(ctx, bottom, lw)
        if not self.fem:
            for sx in (-1, 1):
                ell(ctx, sx * 46 * s, -10 * s, 20 * s, 9 * s)
                fo(ctx, SKIN_D, lw)
        tor = 98 * s
        smooth_poly(ctx, [(-32 * s, -40 * s), (32 * s, -40 * s), (36 * s, -40 * s - tor + 20 * s), (0, -40 * s - tor), (-36 * s, -40 * s - tor + 20 * s)])
        fo(ctx, SKIN if self.bare else top, lw)
        if self.fem:
            poly(ctx, [(-34 * s, -40 * s - tor + 16 * s), (-14 * s, -40 * s - tor + 4 * s), (34 * s, -46 * s), (24 * s, -36 * s)])
            fo(ctx, bottom, lw)
        stroke_line(ctx, [(0, -40 * s - tor + 4 * s), (2 * s, -40 * s - tor - 14 * s)], 20 * s, SKIN, lw)
        hdx, hdy = d * 4 * s, -40 * s - tor - 54 * s
        head(ctx, hdx, hdy, s, d * (1 - face), self.fem, blink, talk, 1.0, self.towel if not self.bare else None, lw=lw)
        shy = -40 * s - tor + 14 * s
        if pose == "split":
            aF = (1.2 + 0.25 * k, -0.9 - 0.2 * k)
            aB = (1.0, -1.25)
        elif pose == "weave":
            aF = (1.0 + 0.2 * k, -0.8 + 0.3 * k)
            aB = (1.0 - 0.2 * k, -0.8 - 0.3 * k)
        else:
            aF, aB = (0.6, -0.8), (0.5, -0.9)
        aF = P.get("armF", aF)
        aB = P.get("armB", aB)
        hB = arm(ctx, -d * 24 * s, shy, aB[0], aB[1], s, None if self.bare else dark(top, 0.1), lw, d,
                 bangle=c("2E8BD9") if self.fem else None)
        hF = arm(ctx, d * 24 * s, shy, aF[0], aF[1], s, None if self.bare else top, lw, d,
                 bangle=c("E2338E") if self.fem else None)
        m = ctx.get_matrix()
        return {"F": m.transform_point(*hF), "B": m.transform_point(*hB), "head": m.transform_point(hdx, hdy)}


# ------------------------------------------------------------------ props
def pole(ctx, x0, y0, x1, y1, w, col=GREENBAM, lw=3.0, nodes=True, a=1.0):
    """bamboo culm from (x0,y0) to (x1,y1) with nodes"""
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    stroke_line(ctx, [(x0, y0), (x1, y1)], w, col, lw, a, cap=cairo.LINE_CAP_BUTT)
    nx, ny = -uy, ux
    # highlight
    ctx.move_to(x0 + nx * w * 0.22, y0 + ny * w * 0.22)
    ctx.line_to(x1 + nx * w * 0.22, y1 + ny * w * 0.22)
    src(ctx, light(col, 0.45), 0.8 * a)
    ctx.set_line_width(w * 0.16)
    ctx.stroke()
    if nodes:
        seg = max(w * 3.2, 26)
        n = int(L / seg)
        for i in range(1, n + 1):
            t = i * seg
            px, py = x0 + ux * t, y0 + uy * t
            ctx.move_to(px - nx * w * 0.55, py - ny * w * 0.55)
            ctx.line_to(px + nx * w * 0.55, py + ny * w * 0.55)
            src(ctx, dark(col, 0.35), a)
            ctx.set_line_width(max(2.0, w * 0.13))
            ctx.stroke()
    # cut ends
    for (ex, ey) in ((x0, y0), (x1, y1)):
        ctx.save()
        ctx.translate(ex, ey)
        ctx.rotate(math.atan2(uy, ux))
        ell(ctx, 0, 0, w * 0.18, w * 0.5)
        fo(ctx, light(BAMBOO, 0.3), lw * 0.6, a)
        ctx.restore()


def leaf_spray(ctx, x, y, ang, L, col=LEAF, lw=2.4, n=5, a=1.0):
    for k in range(n):
        aa = ang + (k - (n - 1) / 2) * 0.32
        ex, ey = x + math.cos(aa) * L, y + math.sin(aa) * L
        mx, my = (x + ex) / 2, (y + ey) / 2
        nx, ny = -math.sin(aa) * L * 0.16, math.cos(aa) * L * 0.16
        ctx.move_to(x, y)
        ctx.curve_to(mx + nx, my + ny, ex, ey, ex, ey)
        ctx.curve_to(ex, ey, mx - nx, my - ny, x, y)
        fo(ctx, col if k % 2 else light(col, 0.15), lw, a)


def bamboo_clump(ctx, x, y, h, u, seed=0, n=7, w=16, lw=3.0, col=GREENBAM, leaf=LEAF, sway=1.0):
    """tall arching bamboo stalks rooted at (x,y)"""
    import numpy as np
    r = np.random.default_rng(seed)
    stalks = []
    for i in range(n):
        dx = (i - (n - 1) / 2) * w * 0.9 + r.uniform(-4, 4)
        lean = (i - (n - 1) / 2) * 0.05 + r.uniform(-0.04, 0.04)
        hh = h * r.uniform(0.75, 1.0)
        sw = math.sin(u * 1.3 + i * 0.7 + seed) * 0.03 * sway
        stalks.append((dx, lean + sw, hh, r.uniform(0.85, 1.1)))
    for dx, ln, hh, ww in stalks:
        pts = []
        for k in range(9):
            t = k / 8
            bend = ln * t * t * hh * 0.9
            pts.append((x + dx + bend + math.sin(ln) * t * hh * 0.3, y - t * hh))
        for k in range(8):
            a0, a1 = pts[k], pts[k + 1]
            pole(ctx, a0[0], a0[1], a1[0], a1[1], w * ww * (1 - 0.35 * k / 8), col, lw, nodes=False)
            ctx.move_to(a1[0] - w * 0.55, a1[1])
            ctx.line_to(a1[0] + w * 0.55, a1[1])
            src(ctx, dark(col, 0.35))
            ctx.set_line_width(3)
            ctx.stroke()
        # leaf sprays along upper part
        for k in range(4, 9):
            px, py = pts[k]
            side = 1 if (k + int(dx)) % 2 else -1
            leaf_spray(ctx, px, py, -PI / 2 + side * 1.0 + ln * 2 + math.sin(u * 1.7 + k + dx) * 0.06 * sway,
                       hh * 0.12, leaf, lw * 0.8, 4)
    return stalks


def flower(ctx, x, y, r, col, lw=2.0):
    for k in range(5):
        a = k * 2 * PI / 5
        ctx.arc(x + math.cos(a) * r, y + math.sin(a) * r, r * 0.8, 0, 2 * PI)
        fo(ctx, col, lw)
    ctx.arc(x, y, r * 0.6, 0, 2 * PI)
    fo(ctx, SUN, lw)


def cloud(ctx, x, y, s, lw=3.0, a=1.0):
    pts = [(-70, 0, 34), (-30, -28, 42), (18, -38, 46), (62, -14, 38), (88, 6, 28), (0, 6, 40), (-92, 10, 24)]
    for pass_ in (0, 1):
        for (px, py, r) in pts:
            ctx.arc(x + px * s, y + py * s, r * s + (lw if pass_ == 0 else 0), 0, 2 * PI)
            src(ctx, c("9CCFEA") if pass_ == 0 else WHITE, a)
            ctx.fill()
    ell(ctx, x - 10 * s, y - 20 * s, 50 * s, 14 * s)
    src(ctx, WHITE, a)
    ctx.fill()


def outlined_hill(ctx, pts, col, lw=3.0, shade=True, ybot=2200):
    ctx.move_to(pts[0][0], ybot)
    for p in pts:
        ctx.line_to(*p)
    ctx.line_to(pts[-1][0], ybot)
    ctx.close_path()
    fo(ctx, col, lw)


def chata(ctx, x, y, s, ang=0.0, lw=3.0, seed=0):
    """woven bamboo winnowing basket (chata) seen from above, pink + green twill like the reference"""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(s, s)
    # shape: rounded back, open straight front
    ctx.move_to(-80, 60)
    ctx.curve_to(-95, -20, -70, -78, 0, -80)
    ctx.curve_to(70, -78, 95, -20, 80, 60)
    ctx.curve_to(40, 50, -40, 50, -80, 60)
    ctx.close_path()
    path = ctx.copy_path()
    src(ctx, BAMBOO_L)
    ctx.fill()
    ctx.append_path(path)
    ctx.clip()
    # twill weave
    for i in range(-14, 15):
        for j in range(-14, 15):
            if (i + j) % 4 in (0, 1):
                rr(ctx, i * 12 - 5, j * 12 - 5, 11, 22 if (i % 2) else 10, 2)
                src(ctx, BAMBOO if (i + j) % 8 < 4 else c("D9A53C"))
                ctx.fill()
    # coloured herringbone accents
    import numpy as np
    r = np.random.default_rng(seed)
    for k in range(3):
        cx, cy = r.uniform(-45, 45), r.uniform(-45, 30)
        colr = MAGENTA if k % 2 == 0 else CRAFTGREEN
        for j in range(4):
            rr(ctx, cx + j * 10, cy - j * 8, 9, 22, 2)
            src(ctx, colr)
            ctx.fill()
            rr(ctx, cx + j * 10 + 10, cy - j * 8 + 22, 9, 22, 2)
            ctx.fill()
    ctx.reset_clip()
    ctx.append_path(path)
    src(ctx, INK)
    ctx.set_line_width(lw / s)
    ctx.stroke()
    # rim
    ctx.move_to(-80, 60)
    ctx.curve_to(-95, -20, -70, -78, 0, -80)
    ctx.curve_to(70, -78, 95, -20, 80, 60)
    src(ctx, BAMBOO_D)
    ctx.set_line_width(9)
    ctx.stroke()
    ctx.restore()


def round_basket(ctx, x, y, s, lw=3.0, handle=True):
    """round basket with handle, green/yellow/pink weave (reference 3) — 3/4 view, base at y"""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    # body
    ctx.move_to(-90, -70)
    ctx.curve_to(-88, 10, -60, 22, 0, 24)
    ctx.curve_to(60, 22, 88, 10, 90, -70)
    ctx.close_path()
    body = ctx.copy_path()
    src(ctx, BAMBOO)
    ctx.fill()
    ctx.append_path(body)
    ctx.clip()
    for j in range(6):
        for i in range(-10, 11):
            col = [CRAFTGREEN, BAMBOO_L, MAGENTA, BAMBOO_L][(i + j) % 4]
            rr(ctx, i * 18 - 7 + (j % 2) * 9, -66 + j * 15, 14, 9, 2)
            src(ctx, col)
            ctx.fill()
    ctx.reset_clip()
    ctx.append_path(body)
    src(ctx, INK)
    ctx.set_line_width(lw / s)
    ctx.stroke()
    # inside (pink base) + rim
    ell(ctx, 0, -70, 90, 26)
    src(ctx, MAGENTA)
    ctx.fill_preserve()
    src(ctx, INK)
    ctx.set_line_width(lw / s)
    ctx.stroke()
    for k in range(16):
        a = k * 2 * PI / 16
        ctx.move_to(0, -70)
        ctx.line_to(math.cos(a) * 70, -70 + math.sin(a) * 18)
        src(ctx, light(MAGENTA, 0.35))
        ctx.set_line_width(3)
        ctx.stroke()
    ell(ctx, 0, -70, 90, 26)
    src(ctx, BAMBOO_D)
    ctx.set_line_width(10)
    ctx.stroke()
    if handle:
        for sx in (-1, 1):
            ctx.move_to(sx * 22 - 70, -70)
            ctx.curve_to(-60 + sx * 20, -200, 60 + sx * 20, -200, 70 + sx * 22, -70)
            src(ctx, INK)
            ctx.set_line_width(14)
            ctx.stroke()
            ctx.move_to(sx * 22 - 70, -70)
            ctx.curve_to(-60 + sx * 20, -200, 60 + sx * 20, -200, 70 + sx * 22, -70)
            src(ctx, BAMBOO_L)
            ctx.set_line_width(9)
            ctx.stroke()
    ctx.restore()


def lattice(ctx, x, y, w, h, prog=1.0, lw=3.0, cell=46, col=BAMBOO, frame=True, posts=True):
    """diamond bamboo lattice panel (reference 4); prog reveals strips left->right"""
    ctx.save()
    rr(ctx, x, y, w, h, 4)
    ctx.clip()
    n = int((w + h) / cell) + 2
    for k in range(-int(h / cell) - 1, n):
        x0 = x + k * cell
        if x0 + h / 2 > x - h / 2 + prog * (w + h):
            continue
        stroke_line(ctx, [(x0, y + h), (x0 + h, y)], 11, col, lw * 0.8, cap=cairo.LINE_CAP_BUTT)
    for k in range(-int(h / cell) - 1, n):
        x0 = x + k * cell
        if x0 + h / 2 > x - h / 2 + prog * (w + h):
            continue
        stroke_line(ctx, [(x0, y), (x0 + h, y + h)], 11, light(col, 0.12), lw * 0.8, cap=cairo.LINE_CAP_BUTT)
    ctx.restore()
    if frame:
        for (a, b) in (((x, y), (x + w, y)), ((x, y + h), (x + w, y + h))):
            pole(ctx, a[0] - 8, a[1], b[0] + 8, b[1], 16, BAMBOO, lw, nodes=True)
    if posts:
        for px in (x, x + w):
            pole(ctx, px, y - 30, px, y + h + 40, 20, BAMBOO_D, lw)


def ladder(ctx, x, y, h, w=110, lw=3.0, rungs=7, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    for k in range(rungs):
        yy = -h * (k + 0.6) / (rungs + 0.2)
        pole(ctx, -w / 2, yy, w / 2, yy, 13, BAMBOO, lw, nodes=False)
    for sx in (-1, 1):
        pole(ctx, sx * w / 2, 10, sx * w / 2 * 0.86, -h, 20, BAMBOO_D, lw)
    ctx.restore()
