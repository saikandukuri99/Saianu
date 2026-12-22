"""Animated people for the Sri Gaade Rama Lingeshwara Swamy reel.

Each scene from scenes.py is built once with every person replaced by a jointed puppet
(root -> hip -> torso -> arms, legs on the hip). Then:
  1. a clean background still (people hidden) is rendered -> renders/<shot>.exr (+ depth, lamp points)
  2. people-only frames are rendered with the environment as holdout (transparent film)
     -> renders/anim/<shot>_<k>/f0000.exr ... at ANIM_FPS for every time the shot appears in the edit.

usage:  python anim.py <scene_fn|all> [final|preview] [bg|people|both]
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(__file__))
import scenes as S  # noqa: E402
import timeline as TL  # noqa: E402

ANIM_FPS = 12
ANIM_DIR = f"{S.OUT}/anim"
PUPPETS = []
GROUNDS = []
_PCACHE = {}

# ------------------------------------------------------------------ ground height (for walkers)
_orig_heightfield = S.heightfield


def _hf(*a, **k):
    o = _orig_heightfield(*a, **k)
    GROUNDS.append(o)
    return o


S.heightfield = _hf


def ground_z(x, y):
    best = None
    for o in GROUNDS:
        if o.name.startswith(("hill", "h0", "h1", "r0", "r1", "r2", "valley", "farfield")) and o.name not in ("hill",):
            continue
        ok, loc, nrm, idx = o.ray_cast(Vector((x, y, 500.0)), Vector((0, 0, -1)))
        if ok and (best is None or loc.z > best):
            best = loc.z
    return best


# ------------------------------------------------------------------ part templates
def _template(key, build):
    if key in _PCACHE:
        return _PCACHE[key]
    objs = build()
    t = S._join(objs, "pt_" + "_".join(map(str, key)))
    t.location = (0, 0, -2000)
    t.hide_render = True
    _PCACHE[key] = t
    return t


def _shadow_mat():
    m = bpy.data.materials.get("pshadow")
    if m:
        return m
    m = bpy.data.materials.new("pshadow")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = nt.nodes["Material Output"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = "SPHERICAL"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 1.6
    nt.links.new(grad.outputs["Fac"], pw.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.6
    nt.links.new(pw.outputs[0], mul.inputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0, 0, 0, 1)
    em.inputs["Strength"].default_value = 0.0
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mul.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


HIPZ = 0.92
ARM_SHAPES = {
    # elbow, hand relative to the shoulder (figure faces -Y)
    "hang": ((0.05, 0.0, -0.27), (0.06, -0.03, -0.55)),
    "dig": ((0.03, -0.2, -0.2), (-0.1, -0.33, -0.45)),
    "pray": ((0.02, -0.12, -0.22), (-0.17, -0.2, -0.09)),
    "eat": ((0.03, -0.1, -0.24), (-0.07, -0.25, -0.18)),
    "basket": ((0.03, 0.0, 0.25), (0.0, 0.0, 0.5)),
    "arati": ((0.04, -0.15, -0.2), (-0.03, -0.32, -0.05)),
}


def build_puppet(loc, h, rot, ci, ci2, female, pose, tool):
    cloth, top = S.CLOTHS[ci], S.CLOTHS[ci2]
    sc = h / 1.65
    root = bpy.data.objects.new("pp", None)
    S.link(root)
    root.location = loc
    root.rotation_euler = (0, 0, rot)
    root.scale = (sc, sc, sc)
    parts = {"root": root}
    hipz = 0.18 if pose == "sit" else HIPZ

    def child(name, tmpl, parent, ploc):
        o = bpy.data.objects.new(name, tmpl.data)
        S.link(o)
        o.parent = parent
        o.location = ploc
        parts[name] = o
        return o

    def empty(name, parent, ploc):
        e = bpy.data.objects.new(name, None)
        S.link(e)
        e.parent = parent
        e.location = ploc
        parts[name] = e
        return e

    hip = empty("hip", root, (0, 0, hipz))
    # lower body
    if pose == "sit":
        low = _template(("sitlow", ci), lambda: [S._blob((0, -0.12, -0.08), 0.36, 0.26, 0.11, cloth)])
    elif female:
        low = _template(("saree", ci), lambda: [S._seg((0, 0, -HIPZ + 0.02), (0, 0, 0.05), 0.27, 0.16, cloth, 20)])
    else:
        low = _template(("lungi", ci), lambda: [S._seg((0, 0, -HIPZ + 0.35), (0, 0, 0.04), 0.2, 0.16, cloth, 16)])
    child("low", low, hip, (0, 0, 0))
    if not female and pose != "sit":
        leg = _template(("leg",), lambda: [S._seg((0, 0, -0.9), (0, 0, -0.5), 0.045, 0.06, S.SKIN),
                                            S._blob((0, -0.06, -0.89), 0.05, 0.11, 0.035, S.DARK)])
        for sx in (-1, 1):
            child(f"leg{sx}", leg, hip, (sx * 0.09, 0, 0))
    if female and pose != "sit":
        feet = _template(("feet",), lambda: [S._blob((sx * 0.09, -0.08, -HIPZ + 0.03), 0.05, 0.1, 0.03, S.DARK) for sx in (-1, 1)])
        child("feet", feet, hip, (0, 0, 0))
    # torso + head
    tor_m = top if (female or ci2 != 0) else S.SKIN

    def b_torso():
        p = [S._seg((0, 0, 0), (0, 0, 0.5), 0.15, 0.19, tor_m, 16), S._blob((0, 0, 0.5), 0.2, 0.12, 0.08, tor_m),
             S._seg((0, 0, 0.5), (0, 0, 0.58), 0.05, 0.045, S.SKIN, 8), S._blob((0, -0.02, 0.7), 0.085, 0.095, 0.115, S.SKIN),
             S._blob((0, 0.01, 0.735), 0.088, 0.085, 0.095, S.HAIRM)]
        if female:
            pl = S._blob((0.03, -0.06, 0.32), 0.17, 0.05, 0.24, cloth)
            pl.rotation_euler = (0, 0.5, 0)
            p += [pl, S._blob((0, 0.08, 0.67), 0.06, 0.05, 0.055, S.HAIRM)]
        if tool == "basket":
            p += [S._blob((0, -0.02, 0.88), 0.27, 0.27, 0.09, S.BASKET), S._blob((0, -0.02, 0.94), 0.22, 0.22, 0.06, S.SOILM)]
        return p

    torso = child("torso", _template(("torso", ci, ci2, female, tool == "basket"), b_torso), hip, (0, 0, 0))
    # arms
    shape = {"dig": "dig", "pray": "pray", "sit": "eat"}.get(pose, "hang")
    if tool == "basket":
        shape = "basket"
    arm_m = top if (female or ci2 != 0) else S.SKIN
    for sx in (-1, 1):
        shp = shape
        if pose == "sit" and sx < 0:
            shp = "hang"
        if pose == "pray" and sx > 0 and (ci % 2 == 0):
            shp = "arati"
        el, hd = ARM_SHAPES[shp]
        el = (sx * el[0], el[1], el[2])
        hd = (sx * hd[0], hd[1], hd[2])

        def b_arm(el=el, hd=hd, shp=shp):
            p = [S._seg((0, 0, 0), el, 0.045, 0.04, arm_m, 8), S._seg(el, hd, 0.038, 0.032, S.SKIN, 8)]
            if female and shp not in ("dig",):
                p.append(S._blob((hd[0], hd[1], hd[2] + 0.04), 0.035, 0.035, 0.012, S.BRASS, 8))
            if shp == "arati":
                p.append(S._blob((hd[0], hd[1] - 0.04, hd[2] + 0.02), 0.07, 0.07, 0.02, S.BRASS, 12))
                p.append(S._blob((hd[0], hd[1] - 0.04, hd[2] + 0.07), 0.012, 0.012, 0.035, S.FLAME, 8))
            return p

        e = empty(f"sh{sx}", torso, (sx * 0.19, 0, 0.47))
        child(f"arm{sx}", _template(("arm", shp, sx, ci, ci2, female), b_arm), e, (0, 0, 0))
    if tool == "shovel":
        def b_sh():
            hd = (0, -0.32, 0.0)
            tip = (0, -0.67, -0.75)
            bl = S.prim("cube", tip, (0.12, 0.015, 0.14), m=S.IRON)
            bl.rotation_euler = (math.atan2(0.35, 0.75), 0, 0)
            return [S._seg((0, -0.17, 0.3), tip, 0.016, 0.016, S.TOOLWOOD, 6), bl]
        child("tool", _template(("shovel",), b_sh), torso, (0, 0, 0))
    # soft contact shadow
    sh = bpy.data.objects.get("shadow_tmpl")
    if sh is None:
        sh = S.prim("plane", (0, 0, -2000), m=_shadow_mat(), size=1)
        sh.name = "shadow_tmpl"
        sh.hide_render = True
    so = bpy.data.objects.new("pshadow", sh.data)
    S.link(so)
    so.parent = root
    so.location = (0.12, 0.1, 0.02 if pose != "sit" else 0.01)
    so.scale = (0.9, 0.7, 1) if pose != "sit" else (1.0, 0.9, 1)
    parts["shadow"] = so
    return parts


def puppet_human(loc, h=1.65, rot=0.0, cloth=None, skin=None, pose="stand", tool=None, seed=0, female=None, speed=None):
    r_ = S.RNG(seed)
    if female is None:
        female = bool(r_.integers(0, 2)) and tool != "shovel"
    ci = S.CLOTHS.index(cloth) if cloth in S.CLOTHS else int(r_.integers(0, len(S.CLOTHS)))
    ci2 = (ci + 3) % len(S.CLOTHS) if female else ((ci + 5) % len(S.CLOTHS) if ci % 3 else 0)
    if pose == "stand" and speed is None and r_.uniform() < 0.35:
        pose = "walk"
    parts = build_puppet(loc, h, rot, ci, ci2, female, pose, tool)
    gz0 = ground_z(loc[0], loc[1])
    PUPPETS.append(dict(parts=parts, loc=Vector(loc), rot=rot, pose=pose, ph=float(r_.uniform(0, 6.28)),
                        spd=float(r_.uniform(0.9, 1.25)) * (0.75 if pose == "climb" else 1.0), female=female,
                        gz0=gz0, tool=tool, h=h, v=speed))
    return [parts["root"]]


S.human = puppet_human


# ------------------------------------------------------------------ posing
def pose_all(t):
    for P in PUPPETS:
        p = P["parts"]
        ph, pose = P["ph"], P["pose"]
        root, hip, torso = p["root"], p["hip"], p["torso"]
        base = P["loc"]
        lean = 0.0
        swing = 0.0
        bob = 0.0
        armx = {-1: 0.0, 1: 0.0}
        armz = {-1: 0.0, 1: 0.0}
        if pose in ("walk", "climb"):
            w = 2 * math.pi * (0.95 if pose == "walk" else 0.75) * P["spd"]
            c = w * t + ph
            d = Vector((-math.sin(P["rot"]) * -1, -math.cos(P["rot"]), 0))
            d = Matrix.Rotation(P["rot"], 3, "Z") @ Vector((0, -1, 0))
            v = (1.15 if pose == "walk" else 0.75) * P["spd"] * P["h"] / 1.65
            if P.get("v") is not None:
                v = P["v"]
                c = 2 * math.pi * (0.55 + 0.45 * v) * t + ph
            pos = base + d * v * t
            if pose == "climb":
                pos.x = base.x - 1.5 * math.sin(base.y / 10) + 1.5 * math.sin(pos.y / 10)
            gz = ground_z(pos.x, pos.y)
            if gz is not None and P["gz0"] is not None:
                pos.z = base.z + (gz - P["gz0"])
            root.location = pos
            swing = 0.42 * math.sin(c)
            bob = 0.025 * abs(math.cos(c))
            lean = 0.06 if pose == "walk" else 0.28
            armx = {-1: -0.38 * math.sin(c), 1: 0.38 * math.sin(c)}
            if P["tool"] == "basket":
                armx = {-1: 0.0, 1: 0.0}
            hip.rotation_euler = (0, 0, 0.08 * math.sin(c))
            if "low" in p and P["female"]:
                p["low"].rotation_euler = (0.04 * math.sin(c), 0.03 * math.cos(c), 0)
        elif pose == "dig":
            c = 2 * math.pi * 0.55 * t + ph
            k = 0.5 + 0.5 * math.sin(c)
            lean = 0.25 + 0.55 * k
            armx = {-1: 0.3 * k - 0.15, 1: 0.3 * k - 0.15}
            bob = -0.06 * k
            root.location = base
        elif pose == "pray":
            c = 2 * math.pi * 0.25 * t + ph
            lean = 0.06 + 0.08 * max(0, math.sin(c))
            root.location = base
            if "arm1" in p and ARM_SHAPES.get("arati"):
                # arati: circular motion of the lamp hand
                a = 2 * math.pi * 0.6 * t + ph
                armx[1] = 0.25 * math.sin(a)
                armz[1] = 0.25 * math.cos(a)
        elif pose == "sit":
            c = 2 * math.pi * 0.45 * t + ph
            k = max(0.0, math.sin(c))
            armx[1] = -0.9 * k + 0.15
            lean = 0.12 - 0.08 * k
            root.location = base
        else:  # stand: weight shift, look around
            c = 2 * math.pi * 0.2 * t + ph
            hip.rotation_euler = (0, 0.03 * math.sin(c), 0.1 * math.sin(c * 0.5))
            armx = {-1: 0.06 * math.sin(c), 1: -0.06 * math.sin(c)}
            root.location = base
        hz = 0.18 if pose == "sit" else HIPZ
        hip.location = (0, 0, hz + bob)
        torso.rotation_euler = (lean, 0, 0)
        for sx in (-1, 1):
            if f"leg{sx}" in p:
                p[f"leg{sx}"].rotation_euler = (swing * sx, 0, 0)
            if f"sh{sx}" in p:
                p[f"sh{sx}"].rotation_euler = (armx[sx], armz[sx] * 0.0, armz[sx] * sx * 0.0)
                if armz[sx]:
                    p[f"sh{sx}"].rotation_euler = (armx[sx], 0, armz[sx])
        if "shadow" in p:
            p["shadow"].rotation_euler = (0, 0, 0)


# ------------------------------------------------------------------ rendering
def occurrences(name):
    out = []
    for (t0, t1, nm, mv) in TL.shot_table():
        if nm == name:
            out.append((t0 - 0.25, t1 + 1.2))
    return out


def people_objects():
    s = set()
    for P in PUPPETS:
        for o in P["parts"].values():
            s.add(o)
    return s


def set_people_visible(vis):
    for o in people_objects():
        o.hide_render = not vis


def _cam_setup(sc, a):
    if a is None:
        return
    co = sc.camera
    co.location = a[1]
    S.look_at(co, a[2])
    co.data.lens = a[3]
    co.data.dof.use_dof = a[4] is not None
    if a[4] is not None:
        co.data.dof.focus_distance = a[4]
        co.data.dof.aperture_fstop = a[5]


def people_depth(path):
    sc = bpy.context.scene
    dm = bpy.data.materials.get("depthm")
    if dm is None:
        dm = S.emissive("depthm", (1, 1, 1), 1)
        nt = dm.node_tree
        cam = nt.nodes.new("ShaderNodeCameraData")
        nt.links.new(cam.outputs["View Z Depth"], nt.nodes["Emission"].inputs["Strength"])
    vl = sc.view_layers[0]
    save = (sc.world, sc.cycles.samples, sc.cycles.use_denoising, sc.render.filter_size)
    vl.material_override = dm
    sc.world = None
    lights = [o for o in sc.objects if o.type == "LIGHT" and not o.hide_render]
    for o in lights:
        o.hide_render = True
    sc.cycles.samples = 1
    sc.cycles.use_denoising = False
    sc.render.filter_size = 0.01
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    vl.material_override = None
    sc.world, sc.cycles.samples, sc.cycles.use_denoising, sc.render.filter_size = save
    for o in lights:
        o.hide_render = False


MODE = "both"
Q = "final"


def _extra_s2_shrine():
    H = puppet_human
    H((-3.6, -1.6, 0.04), 1.55, 1.75, S.CLOTHS[4], S.SKIN, "walk", tool="basket", seed=71, female=True, speed=0.42)
    H((3.8, 3.6, 0.04), 1.68, -1.57, S.CLOTHS[2], S.SKIN, "walk", seed=72, female=False, speed=0.5)
    H((-2.2, -3.2, 0.04), 1.6, 0.9, S.CLOTHS[6], S.SKIN, "walk", seed=73, female=True, speed=0.35)


def _extra_s4_temple():
    H = puppet_human
    H((-5.0, 0.4, 0.3), 1.62, 1.57, S.CLOTHS[5], S.SKIN, "walk", seed=81, female=True, speed=0.5)
    H((4.5, 3.6, 0.3), 1.7, -1.57, S.CLOTHS[0], S.SKIN, "walk", seed=82, female=False, speed=0.55)
    H((-2.6, -3.4, 0.3), 1.58, 0.35, S.CLOTHS[7], S.SKIN, "walk", tool="basket", seed=83, female=True, speed=0.4)


EXTRA = {"s2_shrine": _extra_s2_shrine, "s4_temple": _extra_s4_temple}


def anim_render(name, q, pts=(), alts=()):
    sc = bpy.context.scene
    if name in EXTRA:
        EXTRA[name]()
    os.makedirs(S.OUT, exist_ok=True)
    main = sc.camera
    m0 = (main.location.copy(), main.rotation_euler.copy(), main.data.lens, main.data.dof.use_dof,
          main.data.dof.focus_distance, main.data.dof.aperture_fstop)
    cams = [("", None)] + [(a[0], a) for a in alts]
    has_people = len(PUPPETS) > 0
    pose_all(0.0)
    # 1) clean backgrounds (no people)
    if MODE in ("bg", "both"):
        set_people_visible(False)
        for suf, a in cams:
            if a is None:
                main.location, main.rotation_euler, main.data.lens = m0[0], m0[1], m0[2]
                main.data.dof.use_dof, main.data.dof.focus_distance, main.data.dof.aperture_fstop = m0[3], m0[4], m0[5]
            _cam_setup(sc, a)
            nm = name + suf
            if os.environ.get("SKIP_EXISTING") and os.path.exists(f"{S.OUT}/{nm}.exr") and not has_people:
                continue
            S.save_points(nm, pts)
            sc.render.filepath = f"{S.OUT}/{nm}.exr"
            bpy.ops.render.render(write_still=True)
            S._depth_pass(nm)
            print("bg", nm, flush=True)
    if not has_people or MODE == "bg":
        return
    # 2) people-only animation frames (environment hidden; occlusion done in comp with depth)
    set_people_visible(True)
    ppl = people_objects()
    for o in sc.objects:
        if o not in ppl and o.type not in ("LIGHT", "CAMERA"):
            o.hide_render = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = (540, 960) if q == "final" else (270, 480)
    sc.cycles.samples = 12 if q == "final" else 4
    sc.cycles.max_bounces = 3
    sc.render.use_persistent_data = True
    for suf, a in cams:
        nm = name + suf
        occ = occurrences(nm)
        if not occ:
            continue
        if a is None:
            main.location, main.rotation_euler, main.data.lens = m0[0], m0[1], m0[2]
            main.data.dof.use_dof, main.data.dof.focus_distance, main.data.dof.aperture_fstop = m0[3], m0[4], m0[5]
        _cam_setup(sc, a)
        main.data.dof.use_dof = False
        for k, (t0, t1) in enumerate(occ):
            d = f"{ANIM_DIR}/{nm}_{k}"
            os.makedirs(d, exist_ok=True)
            n = int(math.ceil((t1 - t0) * ANIM_FPS)) + 1
            for f in range(n):
                fp = f"{d}/f{f:04d}.exr"
                if os.path.exists(fp):
                    continue
                pose_all(f / ANIM_FPS - 0.45 * (t1 - t0))
                sc.render.filepath = fp
                bpy.ops.render.render(write_still=True)
                people_depth(fp[:-4] + "_z.exr")
            print("people", nm, k, n, flush=True)


S.render = anim_render

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    which = args[0] if args else "all"
    Q = args[1] if len(args) > 1 else "final"
    MODE = args[2] if len(args) > 2 else "both"
    for f in S.SHOTS:
        if which in ("all", f.__name__):
            PUPPETS.clear()
            GROUNDS.clear()
            _PCACHE.clear()
            f(Q)
