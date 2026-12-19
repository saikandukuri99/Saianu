"""Side-view and front-view vehicle sprites: carts, lorries, buses, road machines."""
import math
from PIL import Image, ImageDraw, ImageFilter
import people as P


def _ell(fn, box, *a, **kw):
    x0, y0, x1, y1 = box
    return fn((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), *a, **kw)



def _wheel(d, cx, cy, R, t, spokes=0, tyre=(26, 24, 22), hub=(150, 146, 140), wood=None):
    if wood:
        _ell(d.ellipse, (cx - R, cy - R, cx + R, cy + R), outline=wood, width=max(2, int(R * 0.16)))
        for k in range(spokes or 10):
            a = k * 2 * math.pi / (spokes or 10) + t
            d.line([(cx, cy), (cx + R * math.cos(a), cy + R * math.sin(a))], fill=wood, width=max(1, int(R * 0.08)))
        _ell(d.ellipse, (cx - R * 0.18, cy - R * 0.18, cx + R * 0.18, cy + R * 0.18), fill=wood)
        return
    _ell(d.ellipse, (cx - R, cy - R, cx + R, cy + R), fill=tyre)
    _ell(d.ellipse, (cx - R * 0.55, cy - R * 0.55, cx + R * 0.55, cy + R * 0.55), fill=hub)
    for k in range(5):
        a = k * 2 * math.pi / 5 + t
        _ell(d.ellipse, (cx + R * 0.33 * math.cos(a) - R * 0.07, cy + R * 0.33 * math.sin(a) - R * 0.07,
                   cx + R * 0.33 * math.cos(a) + R * 0.07, cy + R * 0.33 * math.sin(a) + R * 0.07), fill=(70, 68, 64))


def sprite(kind, s, t, **kw):
    """Return an RGBA sprite facing right; ground contact line at the image bottom - pad."""
    Wd, Hd = int(900 * s) + 40, int(520 * s) + 40
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    g = Hd - 20  # ground y
    x0 = 20
    globals()["_" + kind](d, x0, g, s, t, **kw)
    return im


def _horse(d, x, g, s, t, col=(78, 54, 36)):
    """Horse facing right, hooves at ground g, rear at x."""
    bob = math.sin(t * 9) * 3 * s
    body = (x, g - 150 * s + bob, x + 170 * s, g - 85 * s + bob)
    d.ellipse(body, fill=col)
    # neck + head
    d.polygon([(x + 135 * s, g - 140 * s + bob), (x + 175 * s, g - 210 * s + bob), (x + 200 * s, g - 200 * s + bob),
               (x + 170 * s, g - 110 * s + bob)], fill=col)
    _ell(d.ellipse, (x + 168 * s, g - 222 * s + bob, x + 238 * s, g - 186 * s + bob), fill=col)
    d.polygon([(x + 178 * s, g - 214 * s + bob), (x + 184 * s, g - 236 * s + bob), (x + 192 * s, g - 214 * s + bob)], fill=col)
    d.line([(x + 140 * s, g - 205 * s + bob), (x + 165 * s, g - 150 * s + bob)], fill=(30, 22, 16), width=max(2, int(8 * s)))  # mane
    d.line([(x + 4 * s, g - 135 * s + bob), (x - 22 * s, g - 70 * s)], fill=(30, 22, 16), width=max(2, int(9 * s)))  # tail
    for lx, ph in ((15, 0), (40, 2.0), (130, 1.0), (155, 3.0)):
        sw = math.sin(t * 9 + ph) * 18 * s
        kx, ky = x + lx * s + sw * 0.5, g - 50 * s
        d.line([(x + lx * s, g - 100 * s + bob), (kx, ky)], fill=col, width=max(2, int(13 * s)))
        d.line([(kx, ky), (x + lx * s + sw, g)], fill=col, width=max(2, int(9 * s)))


def _bullock(d, x, g, s, t, col=(196, 188, 170)):
    bob = math.sin(t * 6) * 2 * s
    _ell(d.ellipse, (x, g - 140 * s + bob, x + 165 * s, g - 70 * s + bob), fill=col)
    _ell(d.ellipse, (x + 95 * s, g - 165 * s + bob, x + 135 * s, g - 120 * s + bob), fill=col)  # hump
    _ell(d.ellipse, (x + 150 * s, g - 150 * s + bob, x + 200 * s, g - 110 * s + bob), fill=col)
    d.line([(x + 175 * s, g - 148 * s + bob), (x + 168 * s, g - 180 * s + bob)], fill=(60, 50, 40), width=max(2, int(6 * s)))
    for lx, ph in ((20, 0), (40, 1.6), (125, 0.8), (145, 2.4)):
        sw = math.sin(t * 6 + ph) * 12 * s
        d.line([(x + lx * s, g - 90 * s + bob), (x + lx * s + sw, g)], fill=col, width=max(2, int(12 * s)))


def _horse_cart(d, x, g, s, t, canopy=(120, 40, 30), people=2):
    """Jatka / గుర్రపు బండి: horse in front pulling a two-wheel covered cart."""
    cx = x + 30 * s
    wood = (92, 64, 40)
    R = 70 * s
    _wheel(d, cx + 120 * s, g - R, R, t * 2.2, spokes=12, wood=(70, 48, 30))
    _ell(d.rectangle, (cx, g - 175 * s, cx + 230 * s, g - 135 * s), fill=wood)
    d.chord((cx - 5 * s, g - 290 * s, cx + 235 * s, g - 110 * s), 180, 360, fill=canopy)
    d.line([(cx + 10 * s, g - 200 * s), (cx + 220 * s, g - 200 * s)], fill=(200, 170, 90), width=max(1, int(4 * s)))
    fig = P.Fig("man", head="turban")
    for k in range(people):
        P.draw_fig(d, cx + (70 + k * 70) * s, g - 150 * s, 120 * s, 1, fig, "sit_cart", 0)
    # shafts and horse
    d.line([(cx + 200 * s, g - 160 * s), (cx + 330 * s, g - 135 * s)], fill=wood, width=max(2, int(7 * s)))
    _horse(d, cx + 280 * s, g, s, t)


def _bullock_cart(d, x, g, s, t, load="stones"):
    cx = x + 20 * s
    wood = (110, 80, 50)
    R = 80 * s
    _wheel(d, cx + 110 * s, g - R, R, t * 1.6, spokes=8, wood=(80, 56, 34))
    d.polygon([(cx, g - 190 * s), (cx + 240 * s, g - 190 * s), (cx + 240 * s, g - 140 * s), (cx, g - 140 * s)], fill=wood)
    if load == "stones":
        for k in range(9):
            _ell(d.ellipse, (cx + k * 26 * s, g - 225 * s, cx + k * 26 * s + 34 * s, g - 185 * s), fill=(150, 140, 125))
    elif load == "logs":
        for k in range(3):
            d.line([(cx - 30 * s, g - 205 * s - k * 22 * s), (cx + 270 * s, g - 205 * s - k * 22 * s)], fill=(104, 76, 50), width=max(3, int(22 * s)))
            _ell(d.ellipse, (cx - 41 * s, g - 216 * s - k * 22 * s, cx - 19 * s, g - 194 * s - k * 22 * s), fill=(176, 140, 96))
    d.line([(cx + 230 * s, g - 160 * s), (cx + 360 * s, g - 150 * s)], fill=wood, width=max(2, int(8 * s)))
    _bullock(d, cx + 300 * s, g, s, t)
    _bullock(d, cx + 330 * s, g, s, t + 0.7, col=(176, 168, 150))
    P.draw_fig(d, cx + 250 * s, g - 175 * s, 115 * s, 1, P.Fig("man"), "sit_cart", 0)


def _lorry(d, x, g, s, t, load="bamboo", body=(200, 90, 30), cab=(30, 80, 150)):
    """1970s-80s Indian lorry with a long-nose cab, facing right."""
    R = 46 * s
    # chassis + cargo body
    _ell(d.rectangle, (x + 20 * s, g - 105 * s, x + 520 * s, g - 85 * s), fill=(40, 38, 36))
    _ell(d.rectangle, (x + 30 * s, g - 230 * s, x + 420 * s, g - 105 * s), fill=body)
    for k in range(6):
        d.line([(x + 30 * s + k * 78 * s, g - 230 * s), (x + 30 * s + k * 78 * s, g - 105 * s)], fill=tuple(int(c * 0.75) for c in body), width=max(1, int(4 * s)))
    _ell(d.rectangle, (x + 30 * s, g - 150 * s, x + 420 * s, g - 135 * s), fill=(230, 200, 60))  # painted band
    # cab
    d.polygon([(x + 425 * s, g - 105 * s), (x + 425 * s, g - 280 * s), (x + 505 * s, g - 280 * s), (x + 535 * s, g - 200 * s),
               (x + 620 * s, g - 190 * s), (x + 630 * s, g - 105 * s)], fill=cab)
    d.polygon([(x + 440 * s, g - 265 * s), (x + 498 * s, g - 265 * s), (x + 522 * s, g - 205 * s), (x + 440 * s, g - 205 * s)], fill=(170, 200, 210))
    _ell(d.rectangle, (x + 610 * s, g - 175 * s, x + 634 * s, g - 150 * s), fill=(250, 240, 200))  # headlight
    _ell(d.rectangle, (x + 560 * s, g - 125 * s, x + 640 * s, g - 105 * s), fill=(60, 58, 56))  # bumper
    if load == "bamboo":
        for k in range(9):
            yy = g - 236 * s - k * 9 * s
            d.line([(x - 120 * s, yy + 14 * s), (x + 470 * s, yy - 6 * s)], fill=(196, 182, 110) if k % 2 else (168, 156, 86), width=max(2, int(9 * s)))
        d.line([(x + 200 * s, g - 320 * s), (x + 200 * s, g - 230 * s)], fill=(60, 40, 30), width=max(1, int(4 * s)))  # rope
        d.line([(x + 60 * s, g - 310 * s), (x + 60 * s, g - 230 * s)], fill=(60, 40, 30), width=max(1, int(4 * s)))
    elif load == "logs":
        for row in range(3):
            for k in range(4 - row):
                cxl = x + 50 * s + row * 30 * s
                cy = g - 255 * s - row * 48 * s - k * 0
                _ell(d.rounded_rectangle, (cxl - 40 * s, cy - 24 * s, x + 430 * s - row * 20 * s, cy + 24 * s), radius=int(22 * s), fill=(100, 72, 46))
                _ell(d.ellipse, (cxl - 46 * s, cy - 24 * s, cxl - 2 * s, cy + 24 * s), fill=(190, 150, 100))
                _ell(d.ellipse, (cxl - 34 * s, cy - 12 * s, cxl - 14 * s, cy + 12 * s), outline=(150, 110, 70), width=max(1, int(3 * s)))
                break
    _wheel(d, x + 120 * s, g - R, R, t * 3)
    _wheel(d, x + 220 * s, g - R, R, t * 3)
    _wheel(d, x + 545 * s, g - R, R, t * 3)
    # driver silhouette
    _ell(d.ellipse, (x + 455 * s, g - 255 * s, x + 485 * s, g - 222 * s), fill=(50, 36, 28))


def _bus(d, x, g, s, t, body=(178, 40, 36), trim=(232, 214, 170), roof_load=True, passengers=True):
    """Old APSRTC-style mofussil bus, facing right."""
    R = 46 * s
    _ell(d.rounded_rectangle, (x + 10 * s, g - 290 * s, x + 640 * s, g - 70 * s), radius=int(28 * s), fill=body)
    _ell(d.rectangle, (x + 10 * s, g - 290 * s + 40 * s, x + 640 * s, g - 175 * s), fill=trim)
    for k in range(8):
        wx = x + 40 * s + k * 70 * s
        _ell(d.rectangle, (wx, g - 245 * s, wx + 54 * s, g - 185 * s), fill=(52, 60, 66))
        if passengers and (k * 7) % 3 != 0:
            _ell(d.ellipse, (wx + 16 * s, g - 232 * s, wx + 38 * s, g - 208 * s), fill=(40, 30, 24))
            _ell(d.rectangle, (wx + 12 * s, g - 210 * s, wx + 42 * s, g - 186 * s), fill=(200, 190, 170) if k % 2 else (150, 60, 50))
    _ell(d.rectangle, (x + 600 * s, g - 245 * s, x + 636 * s, g - 150 * s), fill=(150, 180, 190))  # front window
    _ell(d.rectangle, (x + 545 * s, g - 175 * s, x + 590 * s, g - 75 * s), fill=tuple(int(c * 0.6) for c in body))  # door
    _ell(d.rectangle, (x + 10 * s, g - 120 * s, x + 640 * s, g - 104 * s), fill=trim)
    _ell(d.rectangle, (x + 620 * s, g - 110 * s, x + 640 * s, g - 92 * s), fill=(250, 240, 200))
    if roof_load:
        _ell(d.rectangle, (x + 80 * s, g - 310 * s, x + 520 * s, g - 290 * s), fill=(60, 50, 40))
        for k, col in enumerate(((130, 100, 60), (90, 110, 70), (160, 140, 110), (110, 80, 60))):
            _ell(d.rounded_rectangle, (x + 100 * s + k * 100 * s, g - 350 * s, x + 180 * s + k * 100 * s, g - 306 * s), radius=int(10 * s), fill=col)
    _wheel(d, x + 130 * s, g - R, R, t * 3)
    _wheel(d, x + 510 * s, g - R, R, t * 3)


def _roller(d, x, g, s, t, col=(232, 190, 40)):
    _ell(d.ellipse, (x + 330 * s, g - 180 * s, x + 510 * s, g), fill=(70, 70, 70))
    _ell(d.ellipse, (x + 360 * s, g - 150 * s, x + 480 * s, g - 30 * s), fill=(110, 110, 110))
    _ell(d.rectangle, (x + 40 * s, g - 200 * s, x + 380 * s, g - 90 * s), fill=col)
    _ell(d.rectangle, (x + 120 * s, g - 330 * s, x + 260 * s, g - 200 * s), outline=(40, 40, 40), width=max(2, int(8 * s)))
    _ell(d.rectangle, (x + 110 * s, g - 345 * s, x + 280 * s, g - 325 * s), fill=col)
    _wheel(d, x + 120 * s, g - 75 * s, 75 * s, t * 2)
    P.draw_fig(d, x + 190 * s, g - 205 * s, 110 * s, 1, P.Fig("man", top=(232, 110, 30), head="helmet", headc=(240, 220, 40)), "sit_cart", 0)


def _tar_truck(d, x, g, s, t):
    _lorry(d, x, g, s, t, load=None, body=(60, 60, 60), cab=(240, 240, 235))
    _ell(d.rounded_rectangle, (x + 40 * s, g - 290 * s, x + 410 * s, g - 150 * s), radius=int(60 * s), fill=(40, 40, 42))
    d.line([(x + 30 * s, g - 70 * s), (x - 40 * s, g - 30 * s)], fill=(30, 30, 30), width=max(2, int(10 * s)))


def _excavator(d, x, g, s, t, col=(240, 180, 30)):
    _ell(d.rounded_rectangle, (x + 40 * s, g - 80 * s, x + 380 * s, g), radius=int(40 * s), fill=(40, 40, 40))
    _ell(d.rectangle, (x + 80 * s, g - 230 * s, x + 330 * s, g - 80 * s), fill=col)
    _ell(d.rectangle, (x + 230 * s, g - 330 * s, x + 330 * s, g - 230 * s), fill=col)
    _ell(d.rectangle, (x + 245 * s, g - 315 * s, x + 315 * s, g - 245 * s), fill=(150, 180, 190))
    a1 = -0.9 + 0.25 * math.sin(t * 0.9)
    a2 = 1.2 + 0.35 * math.sin(t * 0.9 + 1)
    p0 = (x + 320 * s, g - 200 * s)
    p1 = (p0[0] + math.cos(a1) * 260 * s, p0[1] + math.sin(a1) * 260 * s)
    p2 = (p1[0] + math.cos(a2) * 230 * s, p1[1] + math.sin(a2) * 230 * s)
    d.line([p0, p1], fill=col, width=max(3, int(34 * s)))
    d.line([p1, p2], fill=col, width=max(3, int(26 * s)))
    d.polygon([p2, (p2[0] + 60 * s, p2[1] + 20 * s), (p2[0] + 20 * s, p2[1] + 70 * s)], fill=(60, 60, 60))


# ---------------- front views (for the POV drive) ----------------
def front(kind, scale):
    """Front-view sprite, width ~ 2.5 m * scale px."""
    w = max(4, int(250 * scale))
    h = int(w * 1.3)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == "bus":
        _ell(d.rounded_rectangle, (0, h * 0.05, w, h * 0.95), radius=int(w * 0.08), fill=(40, 140, 80))
        _ell(d.rectangle, (0, h * 0.55, w, h * 0.7), fill=(240, 236, 220))
        _ell(d.rectangle, (w * 0.06, h * 0.12, w * 0.94, h * 0.5), fill=(120, 150, 160))
        _ell(d.rectangle, (w * 0.2, h * 0.06, w * 0.8, h * 0.12), fill=(250, 200, 40))
        for hx in (0.12, 0.88):
            _ell(d.ellipse, (w * hx - w * 0.06, h * 0.74, w * hx + w * 0.06, h * 0.82), fill=(255, 250, 220))
    elif kind in ("lorry_bamboo", "lorry_logs"):
        _ell(d.rectangle, (w * 0.05, h * 0.35, w * 0.95, h * 0.92), fill=(30, 80, 150))
        _ell(d.rectangle, (w * 0.12, h * 0.4, w * 0.88, h * 0.62), fill=(150, 180, 190))
        _ell(d.rectangle, (0, h * 0.8, w, h * 0.9), fill=(60, 60, 60))
        for hx in (0.15, 0.85):
            _ell(d.ellipse, (w * hx - w * 0.07, h * 0.68, w * hx + w * 0.07, h * 0.78), fill=(255, 250, 220))
        if kind == "lorry_bamboo":
            for k in range(14):
                _ell(d.ellipse, (w * 0.05 + k * w * 0.063, h * 0.02, w * 0.12 + k * w * 0.063, h * 0.33), fill=(196, 182, 110))
        else:
            for k in range(4):
                _ell(d.ellipse, (w * 0.04 + k * w * 0.23, h * 0.1, w * 0.26 + k * w * 0.23, h * 0.34), fill=(190, 150, 100))
    return im
