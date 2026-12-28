"""Tati Tega reel - shot builders. usage: python shots.py <shot> [preview|mid|final] [frame] [--blink]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy  # noqa: E402
import mathutils  # noqa: E402
from mathutils import Vector  # noqa: E402

from lib3d import *  # noqa: F401,F403,E402

OUT = "/home/user/Saianu/tati_tega_reel/renders"
os.makedirs(OUT, exist_ok=True)
PARAM = {"blink": 0.0}


def dusk_world(s=0.8):
    world_grad((0.55, 0.32, 0.22), (0.12, 0.16, 0.32), s)


def day_world(s=1.0):
    world_grad((0.85, 0.8, 0.7), (0.45, 0.62, 0.9), s)


def village_bg(seed=0):
    for k, (x, y, h) in enumerate([(-3.5, 7, 9), (2.8, 9, 10), (6, 14, 11), (-7, 15, 10), (0.5, 18, 12),
                                   (-1.5, 24, 11), (9, 22, 12)]):
        palm_tree((x, y, 0), h, k + seed, 12, 1.5)


# ---------------------------------------------------------------- S1 hook
def s1_fire(q, f=0):
    dusk_world(0.6)
    ground(30, M["soil_top"], 0, 0.03)
    ember_bed((0, 0, 0.0), 0.32, 0.22, 110, 1)
    for i in range(7):
        st = "roast" if i % 3 else "raw"
        tega((0.15, -0.16 + i * 0.045, 0.04), 0.3, 0.017, (0.0, math.pi / 2 - 0.08, 0.12 * (i % 3 - 1)), st, 0.3, i)
    for k, a in enumerate((0.3, 2.4, 4.3)):
        o = blob((math.cos(a) * 0.42, math.sin(a) * 0.3, 0.05), 0.09, 0.08, 0.07, M["stone"], 24)
        displace(o, 0.02, 0.05)
    b = PARAM["blink"]
    mb_character("thatha", (0.08, 0.5, 0), math.radians(-10),
                 pose={"crouch": 1.0, "lean": 0.3, "head_tilt": 0.25,
                       "hand_r": (0.2, -0.45, 0.38), "hand_l": (-0.2, -0.4, 0.4), "grip_r": 0.9, "grip_l": 0.5},
                 blink=b, look=(0.0, -0.3), smile=0.8)
    seg((0.06, 0.08, 0.38), (0.0, -0.08, 0.05), 0.008, 0.007, M["wood"], 8)
    mb_character("kid", (-0.62, 0.42, 0), math.radians(30),
                 pose={"head_tilt": 0.3, "head_turn": 0.15,
                       "hand_r": (0.1, -0.15, 0.6), "elbow_r": (0.2, -0.05, 0.45), "grip_r": 0.3},
                 blink=b, look=(0.2, -0.25), smile=1.0)
    village_bg()
    point((0, 0, 0.15), 14, (1, 0.42, 0.1), 0.25)
    point((0.1, 0.1, 0.4), 8, (1, 0.5, 0.18), 0.3)
    sun(250, 4, 1.2, (1, 0.55, 0.3), 2)
    area((-2, -3, 2.5), (0, 0.3, 0.5), 60, 3, (0.5, 0.6, 1.0))
    camera((0.0, -1.75, 0.55), (-0.08, 0.3, 0.45), 32, (0.0, 0.0, 0.1), 2.5)


def s1_macro(q, f=0):
    dusk_world(0.4)
    ground(10, M["soil_top"], 0, 0.02)
    ember_bed((0, 0, 0.0), 0.32, 0.22, 280, 3, 1.3)
    for i in range(5):
        tega((0.15, -0.1 + i * 0.05, 0.05), 0.3, 0.019,
             (0.0, math.pi / 2 - 0.06, 0.1 * (i % 3 - 1)), "roast" if i != 2 else "raw", 0.3, i + 10)
    point((0, 0.0, 0.1), 3, (1, 0.4, 0.1), 0.2)
    area((0.5, -0.5, 0.6), (0, 0, 0.05), 6, 0.8, (0.7, 0.75, 1.0))
    camera((0.0, -0.5, 0.44), (0.0, 0.0, 0.02), 40, (0.0, 0.0, 0.045), 4.0)


# ---------------------------------------------------------------- S2 munja vs tega
def s2_split(q, f=0):
    """top half: fresh fruit cut open with munjalu; bottom half: ripe fruit + fibrous tenkalu."""
    world_grad((0.9, 0.75, 0.55), (0.55, 0.7, 0.85), 0.8)
    prim("cube", (0, 0.0, -0.03), (0.6, 0.6, 0.03), m=M["wood"])
    # top (far): munjalu
    munja_fruit_cut((-0.06, 0.13, 0.065), 0.075, 0.3)
    prim("plane", (0.1, 0.12, 0.002), (0.09, 0.07, 1), (0, 0, 0.3), m=M["leafplate"], size=2)
    munja((0.07, 0.12, 0.024), 0.03)
    munja((0.14, 0.15, 0.022), 0.027)
    # divider
    seg((-0.3, 0.0, 0.003), (0.3, 0.0, 0.003), 0.004, 0.004, M["wood"], 8)
    # bottom (near): ripe fruit + 3 tenkalu on pulp
    palm_fruit((0.1, -0.12, 0.07), 0.07)
    blob((-0.07, -0.12, 0.004), 0.1, 0.09, 0.008, M["pulp"], 32)
    for k, (x, y, rz) in enumerate([(-0.12, -0.08, 0.3), (-0.04, -0.1, -0.4), (-0.09, -0.17, 1.4)]):
        palm_seed((x, y, 0.036), 0.04, (math.pi / 2, 0, rz), k)
    sun(140, 50, 3.0, (1, 0.93, 0.82), 4)
    area((-0.8, -0.8, 0.8), (0, 0, 0), 25, 1.5, (1, 0.95, 0.9))
    area((0.8, 0.6, 0.6), (0, 0, 0.05), 12, 1.0, (0.85, 0.9, 1.0))
    camera((0.0, -0.32, 0.68), (0.0, 0.0, 0.02), 40, (0.0, 0.0, 0.04), 6.0)


# ---------------------------------------------------------------- soil cutaway helpers
def soil_block(w=1.2, d=0.8, depth=0.6, cutters=(), surf=0.0):
    top = prim("cube", (0, d / 2, surf - 0.04), (w / 2, d / 2, 0.04), m=M["soil_moist"])
    mid = prim("cube", (0, d / 2, surf - 0.08 - (depth - 0.08) / 2), (w / 2, d / 2, (depth - 0.08) / 2),
               m=M["soil_deep"])
    blocks = [top, mid]
    if cutters:
        col = bpy.data.collections.new("cut")
        bpy.context.scene.collection.children.link(col)
        for c in cutters:
            for uc in list(c.users_collection):
                uc.objects.unlink(c)
            col.objects.link(c)
            c.hide_render = True
        for b in blocks:
            bo = b.modifiers.new("bool", "BOOLEAN")
            bo.operation = "DIFFERENCE"
            bo.operand_type = "COLLECTION"
            bo.collection = col
            bo.solver = "EXACT"
    g = prim("plane", (0, d / 2, surf + 0.001), (w / 2, d / 2, 1), m=M["soil_top"], size=1)
    bpy.context.view_layer.objects.active = g
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=60)
    bpy.ops.object.mode_set(mode="OBJECT")
    displace(g, 0.012, 0.06)
    return blocks


def back_ground(z=-0.004):
    o = prim("plane", (0, 15.0, z), (30, 15, 1), m=M["soil_top"], size=1)
    return o


def cutter_like(obj, grow=1.15):
    c = obj.copy()
    c.data = obj.data.copy()
    link(c)
    c.modifiers.clear()
    if hasattr(c, "particle_systems"):
        pass
    c.scale = tuple(v * grow for v in obj.scale)
    return c


# ---------------------------------------------------------------- S3 planting + cross-section
def s3_plant(q, f=0):
    day_world(0.9)
    ground(30, M["soil_top"], 0, 0.04)
    bed = blob((0, 0.2, -0.02), 0.9, 0.35, 0.06, M["soil_moist"], 48)
    displace(bed, 0.01, 0.05)
    for k in range(6):
        palm_seed((-0.45 + k * 0.17, 0.12 + 0.03 * (k % 2), 0.035), 0.042, (math.pi / 2, 0.2, k), k)
    mb_character("thatha", (0.15, 0.45, 0), math.radians(-15),
                 pose={"crouch": 1.0, "lean": 0.45, "head_tilt": 0.3,
                       "hand_r": (0.12, -0.42, 0.1), "elbow_r": (0.25, -0.2, 0.35), "grip_r": 0.6,
                       "hand_l": (-0.25, -0.35, 0.3), "grip_l": 0.3},
                 blink=PARAM["blink"], look=(0, -0.3), smile=0.6)
    blob((0.7, 0.05, 0.12), 0.13, 0.13, 0.12, M["clay"], 40)
    prim("torus", (0.7, 0.05, 0.25), (1, 1, 1), m=M["clay"], major_radius=0.06, minor_radius=0.025)
    for k, (x, y) in enumerate([(-2.5, 3), (2.2, 4.5), (-0.6, 6), (4, 8), (-4.5, 9)]):
        palm_tree((x, y, 0), 8 + k % 3, k + 20, 12, 1.4)
    grass_tufts((0, 0.2, 0), 1.6, 60, 3, 0.1)
    sun(120, 30, 3.2, (1, 0.92, 0.8), 3)
    area((-1.5, -2.5, 1.5), (0, 0.2, 0.2), 80, 2, (0.85, 0.9, 1.0))
    camera((-0.15, -1.5, 0.55), (0.05, 0.25, 0.25), 32, (0.0, 0.12, 0.05), 3.2)


def s3_cut(q, f=0):
    day_world(0.9)
    seeds = []
    for k, x in enumerate((-0.28, 0.0, 0.28)):
        seeds.append(palm_seed((x, 0.0, -0.1 - 0.01 * (k % 2)), 0.045, (math.pi / 2, 0.15 * (k - 1), 0.4 * k), k))
    soil_block(1.2, 0.8, 1.2, [cutter_like(s, 1.06) for s in seeds])
    grass_tufts((0, 0.3, 0.0), 0.6, 50, 4, 0.08)
    for k, (x, y) in enumerate([(-0.9, 2.5), (1.1, 3.5), (0.2, 5)]):
        palm_tree((x, y, 0), 8, k + 40, 12, 1.4)
    back_ground()
    sun(110, 35, 3.0, (1, 0.93, 0.82), 3)
    area((0.0, -1.5, 0.3), (0, 0, -0.15), 30, 1.5, (1, 0.95, 0.9))
    camera((0.0, -1.2, 0.05), (0.0, 0.0, -0.12), 40, (0.0, -0.0, -0.1), 8.0)


# ---------------------------------------------------------------- S4 growth (animated)
def grow_shape(p):
    seed_z = -0.08
    depth = 0.04 + 0.34 * min(1.0, p / 0.7) ** 0.8
    n = 40
    path, rad = [], []
    swell = max(0.0, (p - 0.55) / 0.45)
    for i in range(n):
        u = i / (n - 1)
        z = seed_z - 0.02 - u * depth
        x = 0.025 * math.sin(u * 2.2) * (depth / 0.38)
        path.append((x, 0.0, z))
        r = 0.006
        if swell > 0:
            v = (u - 0.4) / 0.6
            if v > 0:
                prof = (min(1.0, v / 0.12) ** 0.6) * (1 - v) ** 0.7
                r = 0.006 + swell * 0.026 * prof
        rad.append(r)
    rad[-1] = 0.002
    return path, rad


def s4_grow(q, f=0, nframes=36):
    p = f / (nframes - 1)
    day_world(0.8)
    sd = palm_seed((0.0, 0.0, -0.08), 0.05, (math.pi / 2, 0.0, 0.3), 0)
    cut = [cutter_like(sd, 1.05)]
    if p > 0.02:
        path, rad = grow_shape(p)
        sw = max(0.0, (p - 0.55) / 0.45)
        tube(path, rad, M["sheath"], 20, "sheath")
        if sw > 0.05:
            k0 = int(len(path) * 0.42)
            tube(path[k0:], [r * 1.02 for r in rad[k0:]], M["husk"], 20, "tuber")
        cut.append(tube(path, [r * 1.3 + 0.002 for r in rad], M["husk"], 12, "c1"))
    soil_block(0.9, 0.6, 1.2, cut)
    grass_tufts((0, 0.25, 0.0), 0.45, 40, 6, 0.07)
    palm_tree((0.9, 3, 0), 8, 50, 12, 1.4)
    palm_tree((-1.2, 4, 0), 9, 51, 12, 1.4)
    back_ground()
    sun(110, 40, 2.5, (1, 0.93, 0.82), 3)
    area((0.0, -1.2, 0.0), (0, 0, -0.2), 40, 1.2, (1, 0.96, 0.92))
    camera((0.0, -1.05, -0.12), (0.0, 0.0, -0.2), 38, (0.0, 0.0, -0.2), 8.0)


# ---------------------------------------------------------------- S5 harvest, wash, peel, sapling
def s5_dig(q, f=0, nframes=8):
    ph = math.sin(f / nframes * 2 * math.pi)
    day_world(0.9)
    ground(30, M["soil_top"], 0, 0.04)
    pit = blob((0.0, 0.0, -0.02), 0.45, 0.3, 0.08, M["soil_moist"], 48)
    displace(pit, 0.02, 0.05)
    for k in range(5):
        o = blob((-0.35 + k * 0.17, -0.25, 0.02), 0.09, 0.07, 0.05, M["soil_top"], 24)
        displace(o, 0.015, 0.04)
    for k in range(6):
        tega((-0.25 + k * 0.1, 0.02 + 0.03 * (k % 2), 0.11), 0.3, 0.017, (0.35, 0.0, 0.2 * (k % 3 - 1)), "raw", 0.2,
             k + 30)
    lift = 0.12 * (ph + 1) / 2
    mb_character("thatha", (0.15, 0.55, 0), math.radians(-5),
                 pose={"crouch": 0.35, "lean": 0.45 + 0.1 * ph, "head_tilt": 0.35,
                       "hand_r": (0.08, -0.38, 0.55 + lift), "hand_l": (-0.02, -0.4, 0.38 + lift),
                       "grip_r": 1.0, "grip_l": 1.0},
                 blink=0.0, look=(0, -0.35), smile=0.5)
    Rz = mathutils.Matrix.Rotation(math.radians(-5), 3, "Z")
    base = Vector((0.15, 0.55, 0))
    seg(base + Rz @ Vector((0.06, -0.35, 0.75 + lift)), base + Rz @ Vector((-0.04, -0.62, 0.02 + lift * 0.6)),
        0.012, 0.012, M["iron"], 12)
    mb_character("kid", (-0.62, 0.15, 0), math.radians(35),
                 pose={"head_tilt": 0.2, "hand_r": (0.12, -0.2, 0.45), "hand_l": (-0.02, -0.22, 0.45),
                       "grip_r": 0.8, "grip_l": 0.8},
                 blink=0.0, look=(0.3, -0.1), smile=1.0)
    R2 = mathutils.Matrix.Rotation(math.radians(35), 3, "Z")
    kb = Vector((-0.62, 0.15, 0)) + R2 @ Vector((0.05, -0.24, 0.47))
    for i in range(5):
        tega((kb.x + 0.12, kb.y + 0.01 * i, kb.z + 0.012 * i), 0.28, 0.016, (0.2, math.pi / 2 + 0.25, 0.5), "raw",
             0.25, 60 + i)
    for k, (x, y) in enumerate([(-2.5, 3), (2.2, 4.5), (-0.6, 6), (4, 8)]):
        palm_tree((x, y, 0), 8 + k % 3, k + 70, 12, 1.4)
    grass_tufts((0, 0.3, 0), 1.6, 50, 9, 0.1)
    sun(130, 35, 3.2, (1, 0.92, 0.8), 3)
    area((-1.5, -2.5, 1.5), (0, 0.2, 0.3), 80, 2, (0.85, 0.9, 1.0))
    camera((0.0, -1.85, 0.75), (-0.1, 0.2, 0.4), 32, (0.0, 0.2, 0.3), 4.0)


def s5_wash(q, f=0):
    day_world(0.8)
    ground(10, M["stone"], 0, 0.01)
    v = prim("cylinder", (0, 0, 0.08), (0.22, 0.22, 0.08), m=M["brass"], vertices=64)
    smooth(v)
    prim("torus", (0, 0, 0.16), (1, 1, 1), m=M["brass"], major_radius=0.22, minor_radius=0.012, major_segments=64)
    w = prim("cylinder", (0, 0, 0.13), (0.205, 0.205, 0.025), m=M["water"], vertices=64)
    for i in range(6):
        tega((0.13, -0.1 + i * 0.04, 0.158 + 0.008 * (i % 2)), 0.27, 0.016,
             (0.0, math.pi / 2 - 0.05, 0.1 * (i % 3 - 1)), "raw", 0.2, 80 + i)
    sk = MB(M["skin"])
    sk.cap((0.55, -0.35, 0.35), (0.12, -0.05, 0.17), 0.045, r2=0.038)
    mb_hand(sk, (0.12, -0.05, 0.17), Vector((-0.6, 0.3, -0.25)).normalized(), 1, 0.05, 0.75)
    prim("torus", (0.2, -0.09, 0.2), (1, 1, 1), (0.4, 0.9, 0), m=M["brass"], major_radius=0.045, minor_radius=0.008)
    sun(140, 45, 3.0, (1, 0.93, 0.85), 3)
    area((-0.6, -0.7, 0.8), (0, 0, 0.1), 30, 1.2, (0.9, 0.95, 1.0))
    camera((0.0, -0.62, 0.45), (0.0, 0.02, 0.12), 40, (0.0, 0.0, 0.15), 4.0)


def s5_peel(q, f=0):
    world_grad((0.35, 0.22, 0.15), (0.15, 0.15, 0.2), 0.6)
    L = 0.3
    tega((0.0, 0.0, 0.32), L, 0.02, (0.25, 0.0, 0.15), "peeled", 0.15, 5, "core")
    tega((0.0, 0.0, 0.325), L * 0.45, 0.0218, (0.25, 0.0, 0.15), "roast", 0.05, 5, "husktop")
    for k in range(3):
        a = k * 2.1 + 0.5
        pts, rr = [], []
        for i in range(12):
            u = i / 11
            rad_ = 0.02 + 0.05 * u
            pts.append((rad_ * math.cos(a), rad_ * math.sin(a) - 0.02, 0.2 - u * 0.07 + 0.04 * u * u))
            rr.append(0.006 * (1 - 0.5 * u))
        tube(pts, rr, M["husk_roast"], 8, "strip")
    sk = MB(M["skin"])
    sk.cap((-0.35, -0.25, 0.1), (-0.06, -0.03, 0.28), 0.05, r2=0.042)
    mb_hand(sk, (-0.06, -0.03, 0.28), Vector((0.6, 0.2, 0.4)).normalized(), -1, 0.055, 0.9)
    sk.cap((0.4, -0.3, 0.0), (0.09, -0.05, 0.14), 0.05, r2=0.042)
    mb_hand(sk, (0.09, -0.05, 0.14), Vector((-0.6, 0.15, 0.25)).normalized(), 1, 0.055, 0.7)
    point((-0.3, -0.3, 0.15), 12, (1, 0.5, 0.2), 0.2)
    area((0.4, -0.5, 0.6), (0, 0, 0.2), 25, 1.0, (0.95, 0.95, 1.0))
    area((0.0, 0.6, 0.5), (0, 0, 0.2), 15, 1.0, (1, 0.8, 0.6))
    camera((0.0, -0.62, 0.24), (0.0, 0.0, 0.2), 60, (0.0, -0.02, 0.2), 4.0)


def s5_sapling(q, f=0):
    day_world(1.0)
    path, rad = grow_shape(1.0)
    tube(path, rad, M["husk"], 20, "tuber")
    cut = [tube(path, [r * 1.25 + 0.002 for r in rad], M["husk"], 12, "c")]
    r_ = RNG(5)
    bot = Vector(path[-8])
    for k in range(7):
        pts, rr = [Vector(bot)], [0.004]
        d = Vector((r_.uniform(-1, 1), 0, -1.0)).normalized()
        p = Vector(bot)
        for i in range(10):
            d = (d + Vector((r_.uniform(-0.3, 0.3), 0, -0.1))).normalized()
            p = p + d * 0.02
            pts.append(Vector((p.x, 0.0, p.z)))
            rr.append(0.004 * (1 - i / 11))
        tube(pts, rr, M["root"], 8, "root")
        cut.append(tube(pts, [x * 1.4 + 0.002 for x in rr], M["root"], 6, "rc"))
    shoot = [(0.0, 0.0, -0.1), (0.0, 0.0, 0.05), (0.01, 0.0, 0.18)]
    tube(shoot, [0.008, 0.009, 0.006], M["palm_leaf"], 12, "shoot")
    cut.append(tube(shoot[:2], [0.012, 0.012], M["palm_leaf"], 8, "sc"))
    for k, dvec in enumerate([(0.6, -0.4, 0.8), (-0.7, -0.2, 0.7), (0.1, 0.5, 0.9)]):
        fan_leaf((0.01, 0.0, 0.18), dvec, 0.1, M["palm_leaf"], 90 + k, 0.05)
    soil_block(0.9, 0.6, 1.2, cut)
    grass_tufts((0, 0.25, 0.0), 0.45, 40, 7, 0.07)
    palm_tree((0.9, 3, 0), 8, 52, 12, 1.4)
    palm_tree((-1.2, 4, 0), 9, 53, 12, 1.4)
    back_ground()
    sun(100, 30, 3.0, (1, 0.9, 0.75), 3)
    area((0.0, -1.2, 0.0), (0, 0, -0.1), 40, 1.2, (1, 0.96, 0.92))
    camera((0.0, -1.35, 0.02), (0.0, 0.0, -0.1), 38, (0.0, 0.0, -0.1), 8.0)


# ---------------------------------------------------------------- S6 closing plate
def s6_plate(q, f=0):
    world_grad((0.95, 0.82, 0.6), (0.6, 0.72, 0.88), 0.9)
    prim("cube", (0, 0.2, -0.03), (0.8, 0.6, 0.03), m=M["wood"])
    ground(30, M["soil_top"], -0.75, 0.02)
    for k, (x, y) in enumerate([(-2.0, 5), (1.8, 6), (0.2, 9)]):
        palm_tree((x, y, -0.75), 8, k + 120, 12, 1.4)
    prim("plane", (0, 0.05, 0.002), (0.3, 0.19, 1), (0, 0, 0.1), m=M["leafplate"], size=2)
    for k in range(4):
        tega((-0.14 + k * 0.08, 0.05 + 0.02 * (k % 2), 0.012), 0.26, 0.017, (0.0, math.pi / 2, 0.25 * (k - 1.5)),
             "half", 0.15, 100 + k)
    for k in range(2):
        tega((0.24, 0.16 + k * 0.05, 0.018), 0.28, 0.017, (0.0, math.pi / 2, 0.6), "roast", 0.25, 110 + k)
    mb_character("kid", (0.02, 1.4, -0.75), math.radians(-5),
                 pose={"head_tilt": 0.1, "hand_r": (0.08, -0.16, 0.82), "elbow_r": (0.2, -0.1, 0.62), "hand_l": (-0.2, -0.05, 0.4),
                       "grip_r": 0.9},
                 blink=PARAM["blink"], look=(0, -0.3), smile=1.0)
    sun(80, 18, 3.5, (1, 0.85, 0.65), 3)
    area((-0.8, -0.8, 0.8), (0, 0, 0), 20, 1.5, (1, 0.95, 0.9))
    camera((0.0, -0.72, 0.3), (0.0, 0.5, 0.15), 40, (0.0, 0.03, 0.02), 3.2)


def t_char(q, f=0):
    world_grad((0.8, 0.75, 0.7), (0.5, 0.6, 0.8), 0.8)
    ground(10, M["soil_top"], 0, 0.0)
    mb_character("thatha", (-0.35, 0, 0), math.radians(15), smile=0.7)
    mb_character("kid", (0.4, 0, 0), math.radians(-15), smile=0.9)
    mb_character("ammamma", (1.1, 0.3, 0), math.radians(-25), smile=0.6)
    sun(200, 40, 3, (1, 0.93, 0.85), 3)
    area((-1.5, -2.5, 2), (0, 0, 1), 120, 2, (1, 0.95, 0.9))
    camera((0.25, -3.4, 1.1), (0.3, 0, 0.85), 45)


SHOTS = {k: v for k, v in globals().items() if k[:2] in ("t_", "s1", "s2", "s3", "s4", "s5", "s6") and callable(v)}


def run(name, q, frame=None, tag=""):
    reset()
    palette()
    setup(q)
    f = int(frame) if frame is not None else 0
    SHOTS[name](q, f)
    sc = bpy.context.scene
    suffix = ("" if frame is None else "_%03d" % f) + tag
    sc.render.filepath = os.path.join(OUT, f"{name}{suffix}{'' if q == 'final' else '_' + q}.png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", sc.render.filepath)


if __name__ == "__main__":
    a = sys.argv[1:]
    tag = ""
    if "--blink" in a:
        a.remove("--blink")
        PARAM["blink"] = 1.0
        tag = "_blink"
    run(a[0], a[1] if len(a) > 1 else "preview", a[2] if len(a) > 2 else None, tag)
