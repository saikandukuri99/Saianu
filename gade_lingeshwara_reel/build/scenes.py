"""Blender (bpy 5.x, Cycles) scene builder for the Sri Gaade Rama Lingeshwara Swamy reel.
Each shot is built procedurally, rendered to a linear EXR (beauty) plus a camera-depth EXR, and the
2D screen positions of lamps / lights are saved so the compositor can animate flicker, glows and parallax.

usage:  python scenes.py <shot|all> [preview|final]
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

OUT = "/home/user/Saianu/gade_lingeshwara_reel/renders"
RNG = np.random.default_rng


# ------------------------------------------------------------------ basics
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup(q):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    if q == "final":
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
        sc.cycles.samples = 64
    else:
        sc.render.resolution_x, sc.render.resolution_y = 360, 640
        sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.use_adaptive_sampling = True
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "OPEN_EXR"
    sc.render.image_settings.exr_codec = "ZIP"
    sc.render.image_settings.color_depth = "16"
    return sc


def look_at(obj, target):
    from mathutils import Matrix
    f = (Vector(target) - Vector(obj.location)).normalized()
    up = Vector((0, 0, 1))
    if abs(f.dot(up)) > 0.999:
        up = Vector((0, 1, 0))
    r = f.cross(up).normalized()
    u = r.cross(f)
    M = Matrix(((r.x, u.x, -f.x), (r.y, u.y, -f.y), (r.z, u.z, -f.z)))
    obj.rotation_euler = M.to_euler()


def camera(loc, target, lens=35, dof=None, fstop=2.8):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.clip_end = 5000
    co = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(co)
    co.location = loc
    look_at(co, target)
    sc.camera = co
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = dof
        cd.dof.aperture_fstop = fstop
    return co


def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def sun(direction_deg, elev_deg, strength=4.0, color=(1, 0.92, 0.8), angle=2.0):
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy = strength
    ld.color = color
    ld.angle = math.radians(angle)
    o = link(bpy.data.objects.new("sun", ld))
    o.rotation_euler = (math.radians(90 - elev_deg), 0, math.radians(direction_deg))
    return o


def point(loc, energy, color=(1, 0.6, 0.25), radius=0.05):
    ld = bpy.data.lights.new("pt", "POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    o = link(bpy.data.objects.new("pt", ld))
    o.location = loc
    return o


def area(loc, target, energy, size=4, color=(1, 1, 1)):
    ld = bpy.data.lights.new("ar", "AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    o = link(bpy.data.objects.new("ar", ld))
    o.location = loc
    look_at(o, target)
    return o


def world_sky(elev, rot, strength=1.0, haze=1.0, tint=None):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(elev)
    sky.sun_rotation = math.radians(rot)
    sky.aerosol_density = haze
    sky.sun_disc = True
    if tint:
        mixn = nt.nodes.new("ShaderNodeMix")
        mixn.data_type = "RGBA"
        mixn.blend_type = "MULTIPLY"
        mixn.inputs["Factor"].default_value = 1.0
        mixn.inputs["B"].default_value = (*tint, 1)
        nt.links.new(sky.outputs["Color"], mixn.inputs["A"])
        nt.links.new(mixn.outputs["Result"], bg.inputs["Color"])
    else:
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


def world_color(col, strength=1.0, top=None):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    if top:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.45
        ramp.color_ramp.elements[0].color = (*col, 1)
        ramp.color_ramp.elements[1].position = 0.75
        ramp.color_ramp.elements[1].color = (*top, 1)
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = -1
        mr.inputs["From Max"].default_value = 1
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (*col, 1)
    bg.inputs["Strength"].default_value = strength
    return w


# ------------------------------------------------------------------ materials
FOG = {"col": (0.75, 0.72, 0.7), "dist": 0.0}


def mat(name, c1, c2=None, rough=0.7, scale=8.0, bump=0.3, metal=0.0, emit=None, emit_str=0.0, fog=True,
        detail=6.0, trans=0.0, alpha=1.0, coat=0.0, stripes=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Coat Weight"].default_value = coat
    if trans:
        bs.inputs["Transmission Weight"].default_value = trans
    if alpha < 1:
        bs.inputs["Alpha"].default_value = alpha
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    if c2 is not None:
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*c1, 1)
        ramp.color_ramp.elements[1].color = (*c2, 1)
        ramp.color_ramp.elements[0].position = 0.3
        ramp.color_ramp.elements[1].position = 0.7
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        col_out = ramp.outputs["Color"]
    else:
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = (*c1, 1)
        col_out = rgb.outputs[0]
    if stripes:  # vibhuti tripundra + kumkum dot on the front (-Y) of a lingam, object space
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs[0])
        z0, gap, wdt = stripes
        band_sum = None
        for k in range(3):
            a = nt.nodes.new("ShaderNodeMath")
            a.operation = "SUBTRACT"
            a.inputs[1].default_value = z0 + k * gap
            nt.links.new(sep.outputs["Z"], a.inputs[0])
            ab = nt.nodes.new("ShaderNodeMath")
            ab.operation = "ABSOLUTE"
            nt.links.new(a.outputs[0], ab.inputs[0])
            lt = nt.nodes.new("ShaderNodeMath")
            lt.operation = "LESS_THAN"
            lt.inputs[1].default_value = wdt
            nt.links.new(ab.outputs[0], lt.inputs[0])
            if band_sum is None:
                band_sum = lt.outputs[0]
            else:
                ad = nt.nodes.new("ShaderNodeMath")
                ad.operation = "ADD"
                nt.links.new(band_sum, ad.inputs[0])
                nt.links.new(lt.outputs[0], ad.inputs[1])
                band_sum = ad.outputs[0]
        front = nt.nodes.new("ShaderNodeMath")
        front.operation = "LESS_THAN"
        front.inputs[1].default_value = -0.13
        nt.links.new(sep.outputs["Y"], front.inputs[0])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(band_sum, mul.inputs[0])
        nt.links.new(front.outputs[0], mul.inputs[1])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["B"].default_value = (0.85, 0.83, 0.78, 1)
        nt.links.new(mul.outputs[0], mx.inputs["Factor"])
        nt.links.new(col_out, mx.inputs["A"])
        col_out = mx.outputs["Result"]
        # kumkum dot
        vd = nt.nodes.new("ShaderNodeVectorMath")
        vd.operation = "DISTANCE"
        vd.inputs[1].default_value = (0, -1, z0 + gap * 1.0)
        nt.links.new(tc.outputs["Object"], vd.inputs[0])
        # distance measured with y scaled: approximate using an x/z dot on the front
        cmb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(sep.outputs["X"], cmb.inputs[0])
        nt.links.new(sep.outputs["Z"], cmb.inputs[2])
        vd2 = nt.nodes.new("ShaderNodeVectorMath")
        vd2.operation = "DISTANCE"
        vd2.inputs[1].default_value = (0, 0, z0 + gap * 1.0)
        nt.links.new(cmb.outputs[0], vd2.inputs[0])
        lt2 = nt.nodes.new("ShaderNodeMath")
        lt2.operation = "LESS_THAN"
        lt2.inputs[1].default_value = wdt * 1.1
        nt.links.new(vd2.outputs["Value"], lt2.inputs[0])
        mul2 = nt.nodes.new("ShaderNodeMath")
        mul2.operation = "MULTIPLY"
        nt.links.new(lt2.outputs[0], mul2.inputs[0])
        nt.links.new(front.outputs[0], mul2.inputs[1])
        mx2 = nt.nodes.new("ShaderNodeMix")
        mx2.data_type = "RGBA"
        mx2.inputs["B"].default_value = (0.6, 0.02, 0.03, 1)
        nt.links.new(mul2.outputs[0], mx2.inputs["Factor"])
        nt.links.new(col_out, mx2.inputs["A"])
        col_out = mx2.outputs["Result"]
    nt.links.new(col_out, bs.inputs["Base Color"])
    if bump:
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = bump
        nt.links.new(noise.outputs["Fac"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], bs.inputs["Normal"])
    if emit:
        bs.inputs["Emission Color"].default_value = (*emit, 1)
        bs.inputs["Emission Strength"].default_value = emit_str
    shader = bs.outputs["BSDF"]
    if fog and FOG["dist"] > 0:
        cam = nt.nodes.new("ShaderNodeCameraData")
        dv = nt.nodes.new("ShaderNodeMath")
        dv.operation = "DIVIDE"
        dv.inputs[1].default_value = -FOG["dist"]
        nt.links.new(cam.outputs["View Distance"], dv.inputs[0])
        ex = nt.nodes.new("ShaderNodeMath")
        ex.operation = "EXPONENT"
        nt.links.new(dv.outputs[0], ex.inputs[0])
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(ex.outputs[0], inv.inputs[1])
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*FOG["col"], 1)
        em.inputs["Strength"].default_value = FOG.get("str", 1.0)
        ms = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(inv.outputs[0], ms.inputs[0])
        nt.links.new(shader, ms.inputs[1])
        nt.links.new(em.outputs[0], ms.inputs[2])
        shader = ms.outputs[0]
    nt.links.new(shader, out.inputs["Surface"])
    return m


def emissive(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def setmat(obj, m):
    obj.data.materials.clear()
    obj.data.materials.append(m)
    return obj


def smooth(obj):
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


# ------------------------------------------------------------------ geometry helpers
def heightfield(name, sx, sy, nx, ny, fn, loc=(0, 0, 0), m=None):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=nx, y_subdivisions=ny, size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = (sx, sy, 1)
    bpy.ops.object.transform_apply(location=True, scale=True)
    o.location = (0, 0, 0)
    me = o.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    co[:, 2] = fn(co[:, 0], co[:, 1]) + loc[2]
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    smooth(o)
    if m:
        setmat(o, m)
    return o


def fbm(x, y, seed=0, oct=5, base=0.02):
    r = RNG(seed)
    v = np.zeros_like(x)
    amp, f = 1.0, base
    for i in range(oct):
        ph = r.uniform(0, 100, 4)
        a = r.uniform(0, math.pi)
        xr, yr = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
        v += amp * (np.sin(xr * f * 6.283 + ph[0]) * np.cos(yr * f * 6.283 + ph[1]) +
                    0.5 * np.sin((xr + yr) * f * 4.1 + ph[2]))
        amp *= 0.5
        f *= 2.03
    return v


def prim(kind, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), m=None, **kw):
    getattr(bpy.ops.mesh, f"primitive_{kind}_add")(location=loc, rotation=rot, **kw)
    o = bpy.context.active_object
    o.scale = scale
    if m:
        setmat(o, m)
    return o


def rock(loc, size, m, seed=0, squash=0.7):
    o = prim("ico_sphere", loc, (size, size * RNG(seed).uniform(0.7, 1.2), size * squash), m=m, subdivisions=3)
    o.rotation_euler = (0, 0, RNG(seed).uniform(0, 6.28))
    tex = bpy.data.textures.new(f"rk{seed}", "CLOUDS")
    tex.noise_scale = 0.6
    d = o.modifiers.new("d", "DISPLACE")
    d.texture = tex
    d.strength = 0.35
    d.texture_coords = "GLOBAL"
    smooth(o)
    return o


_LEAFT = {}


def leaf_template(m):
    if m.name in _LEAFT:
        return _LEAFT[m.name]
    r_ = RNG(77)
    parts = []
    for i in range(7):
        o = prim("plane", (r_.uniform(-0.12, 0.12), r_.uniform(-0.12, 0.12), r_.uniform(-0.08, 0.08)), m=m, size=1)
        o.scale = (0.11, 0.055, 1)
        o.rotation_euler = (r_.uniform(-1.2, 1.2), r_.uniform(-1.2, 1.2), r_.uniform(0, 6.28))
        parts.append(o)
    t = _join(parts, "leaves_" + m.name)
    t.location = (0, 0, -1000)
    _LEAFT[m.name] = t
    return t


def tree(loc, h=8, r=4, leaf=None, bark=None, seed=0, roots=0, crown_n=14, trunk=1.0, leaves=0.0, stems=1):
    r_ = RNG(seed)
    x, y, z = loc
    tr = prim("cone", (x, y, z + h * 0.35), (1, 1, 1), m=bark, vertices=24, radius1=h * 0.07 * trunk, radius2=h * 0.035 * trunk, depth=h * 0.7)
    for k in range(stems - 1):  # banyan: fused secondary stems around the main trunk
        a = k / max(1, stems - 1) * 6.283 + r_.uniform(-0.3, 0.3)
        rr = h * 0.07 * trunk * r_.uniform(0.6, 0.95)
        st = prim("cone", (x + math.cos(a) * rr, y + math.sin(a) * rr, z + h * 0.33), m=bark, vertices=14,
                  radius1=h * r_.uniform(0.025, 0.05), radius2=h * 0.015, depth=h * 0.66)
        st.rotation_euler = (math.sin(a) * -0.12, math.cos(a) * 0.12, 0)
        smooth(st)
    smooth(tr)
    for k in range(5):
        a = r_.uniform(0, 6.28)
        L = h * r_.uniform(0.3, 0.45)
        b = prim("cone", (x + math.cos(a) * L * 0.4, y + math.sin(a) * L * 0.4, z + h * r_.uniform(0.5, 0.7)), m=bark,
                 vertices=10, radius1=h * 0.03, radius2=h * 0.012, depth=L)
        b.rotation_euler = (math.cos(a + 1.57) * 0.9, math.sin(a + 1.57) * 0.9, 0)
        b.rotation_euler = (0, 0, 0)
        b.rotation_euler.rotate_axis("Y", 0.9)
        b.rotation_euler.rotate_axis("Z", a)
    for k in range(crown_n):
        a = r_.uniform(0, 6.28)
        rr = r * r_.uniform(0.1, 0.85)
        c = prim("ico_sphere", (x + math.cos(a) * rr, y + math.sin(a) * rr, z + h * r_.uniform(0.72, 1.0)),
                 (r * r_.uniform(0.35, 0.55),) * 2 + (r * r_.uniform(0.25, 0.38),), m=leaf, subdivisions=3)
        tex = bpy.data.textures.new(f"lf{seed}{k}", "CLOUDS")
        tex.noise_scale = 0.35
        d = c.modifiers.new("d", "DISPLACE")
        d.texture = tex
        d.strength = r * 0.18
        d.texture_coords = "GLOBAL"
        smooth(c)
        if leaves > 0:
            scatter(c, leaf_template(leaf), leaves, 0.7, 1.4, seed=seed * 31 + k)
    for k in range(roots):  # banyan aerial roots
        a = r_.uniform(0, 6.28)
        rr = r * r_.uniform(0.3, 0.8)
        top = z + h * 0.75
        prim("cylinder", (x + math.cos(a) * rr, y + math.sin(a) * rr, (z + top) / 2), m=bark, vertices=6,
             radius=r_.uniform(0.012, 0.03) * h / 8, depth=top - z)
    return tr


_HCACHE = {}


def _join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.name = name
    return o


def _seg(a, b, r1, r2, m, verts=10):
    a, b = Vector(a), Vector(b)
    d = b - a
    o = prim("cone", (a + b) / 2, m=m, vertices=verts, radius1=r1, radius2=r2, depth=d.length)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    smooth(o)
    return o


def _blob(c, sx, sy, sz, m, seg=16):
    o = prim("uv_sphere", c, (sx, sy, sz), m=m, segments=seg, ring_count=max(8, seg // 2))
    smooth(o)
    return o


def _build_person(key):
    """build one 1.65 m figure at origin facing -Y, joined into a single mesh (materials kept per part)."""
    pose, female, ci, ci2, tool = key
    cloth = CLOTHS[ci]
    top = CLOTHS[ci2]
    parts = []
    lean = {"stand": 0.0, "dig": 0.6, "walk": 0.06, "climb": 0.3, "pray": 0.0, "sit": 0.0}[pose]
    hipz = 0.92
    if pose == "sit":
        hipz = 0.18
        # crossed legs wrapped in cloth
        parts.append(_blob((0, -0.12, 0.1), 0.36, 0.26, 0.11, cloth))
    elif female:
        # saree: flared skirt from waist to ankle
        parts.append(_seg((0, 0, 0.02), (0, 0, hipz + 0.05), 0.27, 0.16, cloth, 20))
    else:
        # lungi / dhoti to the shin + legs
        parts.append(_seg((0, 0, 0.35), (0, 0, hipz + 0.04), 0.2, 0.16, cloth, 16))
        for sx in (-1, 1):
            st = 0.12 if pose in ("walk", "climb") else 0.0
            parts.append(_seg((sx * 0.09, -st * sx, 0.02), (sx * 0.09, 0, 0.42), 0.045, 0.06, SKIN))
            parts.append(_blob((sx * 0.09, -st * sx - 0.06, 0.03), 0.05, 0.11, 0.035, DARK))
    # torso leaning forward around the hip
    from mathutils import Matrix
    R = Matrix.Rotation(lean, 3, "X")
    hip = Vector((0, 0, hipz))

    def T(v):
        return hip + R @ Vector(v)

    tor_m = top if not (female is False and ci2 == 0 and pose == "dig") else SKIN
    parts.append(_seg(T((0, 0, 0)), T((0, 0, 0.5)), 0.15, 0.19, tor_m, 16))
    parts.append(_blob(T((0, 0, 0.5)), 0.2, 0.12, 0.08, tor_m))
    if female:  # pallu across the chest
        pl = _blob(T((0.03, -0.06, 0.32)), 0.17, 0.05, 0.24, cloth)
        pl.rotation_euler = (lean, 0.5, 0)
        parts.append(pl)
    neck = T((0, 0, 0.58))
    parts.append(_seg(T((0, 0, 0.5)), neck, 0.05, 0.045, SKIN, 8))
    head_c = neck + R @ Vector((0, -0.02, 0.12))
    parts.append(_blob(head_c, 0.085, 0.095, 0.115, SKIN))
    # hair (cap + bun for women)
    parts.append(_blob(head_c + R @ Vector((0, 0.03, 0.035)), 0.088, 0.085, 0.095, HAIRM))
    if female:
        parts.append(_blob(head_c + R @ Vector((0, 0.1, -0.03)), 0.06, 0.05, 0.055, HAIRM))
    # arms with elbows
    for sx in (-1, 1):
        sh = T((sx * 0.19, 0, 0.47))
        if pose == "dig":
            el = sh + R @ Vector((sx * 0.03, -0.2, -0.2))
            hd = T((sx * 0.06, -0.32, 0.0))
        elif pose == "pray":
            el = T((sx * 0.2, -0.12, 0.25))
            hd = T((sx * 0.015, -0.2, 0.38))
        elif pose == "sit":
            el = T((sx * 0.22, -0.05, 0.22))
            hd = T((sx * 0.12, -0.25, 0.08)) if sx > 0 else T((sx * 0.2, -0.12, 0.05))
        elif pose == "climb":
            el = T((sx * 0.24, 0.05 * sx, 0.22))
            hd = T((sx * 0.25, -0.1 * sx, 0.0))
        else:
            sw = 0.08 * sx if pose == "walk" else 0.0
            el = T((sx * 0.24, sw, 0.2))
            hd = T((sx * 0.25, sw * 1.8, -0.05))
        arm_m = top if female else (SKIN if ci2 == 0 else top)
        parts.append(_seg(sh, el, 0.045, 0.04, arm_m, 8))
        parts.append(_seg(el, hd, 0.038, 0.032, SKIN, 8))
        if female and pose != "dig":
            parts.append(_blob(hd + Vector((0, 0, 0.02)), 0.035, 0.035, 0.012, BRASS, 8))
    if tool == "shovel":
        hd = T((0, -0.32, 0.0))
        tip = hd + Vector((0, -0.35, -0.75))
        parts.append(_seg(hd + Vector((0, 0.15, 0.3)), tip, 0.016, 0.016, TOOLWOOD, 6))
        bl = prim("cube", tip, (0.12, 0.015, 0.14), m=IRON)
        bl.rotation_euler = (math.atan2(0.35, 0.75), 0, 0)
        parts.append(bl)
    if tool == "basket":
        parts.append(_blob(head_c + Vector((0, 0, 0.16)), 0.27, 0.27, 0.09, BASKET))
        parts.append(_blob(head_c + Vector((0, 0, 0.22)), 0.22, 0.22, 0.06, SOILM))
        for sx in (-1, 1):
            parts.append(_seg(T((sx * 0.19, 0, 0.47)), head_c + Vector((sx * 0.2, 0, 0.12)), 0.04, 0.035, SKIN, 8))
    o = _join(parts, "person")
    o.data.name = "pm_" + "_".join(map(str, key))
    o.location = (0, 0, -1000)  # template hidden far below
    return o


def human(loc, h=1.65, rot=0.0, cloth=None, skin=None, pose="stand", tool=None, seed=0, female=None):
    r_ = RNG(seed)
    if female is None:
        female = bool(r_.integers(0, 2)) and tool != "shovel"
    ci = CLOTHS.index(cloth) if cloth in CLOTHS else int(r_.integers(0, len(CLOTHS)))
    ci2 = (ci + 3) % len(CLOTHS) if female else ((ci + 5) % len(CLOTHS) if ci % 3 else 0)
    key = (pose, female, ci, ci2, tool)
    if key not in _HCACHE:
        _HCACHE[key] = _build_person(key)
    t = _HCACHE[key]
    o = bpy.data.objects.new("p", t.data)
    link(o)
    o.location = loc
    o.rotation_euler = (0, 0, rot)
    s = h / 1.65
    o.scale = (s, s, s)
    return [o]


def inst(template, loc, scale=1.0, rot=(0, 0, 0)):
    o = bpy.data.objects.new("i", template.data)
    link(o)
    o.location = loc
    o.scale = (scale,) * 3 if not isinstance(scale, tuple) else scale
    o.rotation_euler = rot
    return o


def blades_template(name, n, h, w, m, seed=0, spread=0.35, bend=0.25):
    r_ = RNG(seed)
    parts = []
    for i in range(n):
        a = r_.uniform(0, 6.28)
        L = h * r_.uniform(0.6, 1.0)
        tilt = r_.uniform(0.05, spread)
        o = prim("cone", (0, 0, 0), m=m, vertices=3, radius1=w, radius2=0.0, depth=L)
        o.scale = (1, 0.25, 1)
        bpy.ops.object.transform_apply(scale=True)
        o.data.transform(__import__("mathutils").Matrix.Translation((0, 0, L / 2)))
        o.rotation_euler = (tilt * math.cos(a), tilt * math.sin(a), r_.uniform(0, 6.28))
        o.location = (r_.uniform(-1, 1) * w * 3, r_.uniform(-1, 1) * w * 3, 0)
        parts.append(o)
    t = _join(parts, name)
    t.location = (0, 0, -1000)
    return t


def scatter(target, template, density, smin=0.7, smax=1.3, seed=0, align=False, hide_target=False):
    bpy.ops.object.select_all(action="DESELECT")
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    ng = bpy.data.node_groups.new("sc_" + template.name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes
    gi = N.new("NodeGroupInput")
    go = N.new("NodeGroupOutput")
    dist = N.new("GeometryNodeDistributePointsOnFaces")
    dist.inputs["Density"].default_value = density
    dist.inputs["Seed"].default_value = seed
    oi = N.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = template
    oi.transform_space = "ORIGINAL"
    iop = N.new("GeometryNodeInstanceOnPoints")
    rv = N.new("FunctionNodeRandomValue")
    rv.data_type = "FLOAT_VECTOR"
    rv.inputs["Min"].default_value = (-0.12, -0.12, 0)
    rv.inputs["Max"].default_value = (0.12, 0.12, 6.28)
    rv.inputs["Seed"].default_value = seed + 1
    rs = N.new("FunctionNodeRandomValue")
    rs.data_type = "FLOAT"
    fl = [i for i in rs.inputs if i.type == "VALUE" and i.name in ("Min", "Max")]
    fl[0].default_value = smin
    fl[1].default_value = smax
    rs.inputs["Seed"].default_value = seed + 2
    join = N.new("GeometryNodeJoinGeometry")
    L = ng.links
    L.new(gi.outputs[0], dist.inputs["Mesh"])
    L.new(dist.outputs["Points"], iop.inputs["Points"])
    L.new(oi.outputs["Geometry"], iop.inputs["Instance"])
    L.new(rv.outputs[0], iop.inputs["Rotation"])
    L.new([o for o in rs.outputs if o.type == "VALUE"][0], iop.inputs["Scale"])
    if not hide_target:
        L.new(gi.outputs[0], join.inputs[0])
    L.new(iop.outputs[0], join.inputs[0])
    L.new(join.outputs[0], go.inputs[0])
    md = target.modifiers.new("scatter", "NODES")
    md.node_group = ng
    return md


def catenary(p0, p1, sag, n):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    t = np.linspace(0, 1, n)
    pts = p0[None] * (1 - t[:, None]) + p1[None] * t[:, None]
    pts[:, 2] -= sag * 4 * t * (1 - t)
    return pts


_BEAD = {}


def bead_string(p0, p1, sag, n, r, mats, seed=0):
    r_ = RNG(seed)
    objs = []
    for i, p in enumerate(catenary(p0, p1, sag, n)):
        mm = mats[int(r_.integers(0, len(mats)))]
        if mm.name not in _BEAD:
            t = prim("uv_sphere", (0, 0, -1000), m=mm, segments=10, ring_count=6)
            _BEAD[mm.name] = t
        objs.append(inst(_BEAD[mm.name], tuple(p), r))
    return objs


def lingam(loc, h=1.0, stone=None, yoni=True, yoni_m=None):
    """Sivalingam: rounded shaft on a pedestal (pitham) with a spout. h = shaft height"""
    x, y, z = loc
    base_h = 0.0
    parts0 = set(bpy.context.scene.objects)
    if yoni:
        bw = h * 0.95
        prim("cylinder", (x, y, z + h * 0.08), (1, 1, 1), m=yoni_m or stone, vertices=48, radius=bw, depth=h * 0.16)
        p2 = prim("cylinder", (x, y, z + h * 0.22), m=yoni_m or stone, vertices=48, radius=bw * 0.86, depth=h * 0.14)
        smooth(p2)
        sp = prim("cube", (x, y - bw * 1.05, z + h * 0.24), (h * 0.12, bw * 0.45, h * 0.05), m=yoni_m or stone)
        sp.rotation_euler = (0.05, 0, 0)
        base_h = h * 0.29
    r = h * 0.33
    sh = prim("cylinder", (x, y, z + base_h + h * 0.36), m=stone, vertices=64, radius=r, depth=h * 0.72)
    smooth(sh)
    top = prim("uv_sphere", (x, y, z + base_h + h * 0.72), (r, r, r * 0.95), m=stone, segments=64, ring_count=32)
    smooth(top)
    new = [o for o in bpy.context.scene.objects if o not in parts0]
    o = _join(new, "lingam")
    # pivot at the base centre so it can be tilted naturally
    o.data.transform(__import__("mathutils").Matrix.Translation((-x, -y, -z)))
    o.location = (x, y, z)
    return o


def gajjelu(loc, R=0.07, n=14, m=None, rot=(0, 0, 0)):
    tor = prim("torus", loc, rot=rot, m=m, major_radius=R, minor_radius=R * 0.07, major_segments=40, minor_segments=8)
    from mathutils import Matrix, Euler
    E = Euler(rot).to_matrix()
    for i in range(n):
        a = i / n * 6.283
        p = Vector(loc) + E @ Vector((math.cos(a) * R, math.sin(a) * R, -R * 0.12))
        b = prim("uv_sphere", tuple(p), (R * 0.16,) * 3, m=m, segments=12, ring_count=8)
        smooth(b)
    return tor


def muvva(loc, s=0.05, m=None):
    b = prim("uv_sphere", loc, (s, s, s * 1.05), m=m, segments=24, ring_count=16)
    smooth(b)
    prim("torus", (loc[0], loc[1], loc[2] + s * 1.05), rot=(1.57, 0, 0), m=m, major_radius=s * 0.3, minor_radius=s * 0.08)
    sl = prim("cube", (loc[0], loc[1] - s * 0.95, loc[2] - s * 0.2), (s * 0.6, s * 0.1, s * 0.06), m=DARK)
    return b


def diya(loc, s=1.0, track=None):
    x, y, z = loc
    bowl = prim("uv_sphere", (x, y, z + 0.02 * s), (0.06 * s, 0.06 * s, 0.03 * s), m=CLAY, segments=20, ring_count=10)
    smooth(bowl)
    fl = prim("uv_sphere", (x, y + 0.03 * s, z + 0.075 * s), (0.011 * s, 0.011 * s, 0.03 * s), m=FLAME, segments=12, ring_count=8)
    point((x, y + 0.03 * s, z + 0.09 * s), 6 * s, (1, 0.55, 0.18), 0.01)
    if track is not None:
        track.append((x, y + 0.03 * s, z + 0.08 * s))
    return fl


def hut(loc, w=4, d=3.5, h=2.4, rot=0.0, wall=None, roof=None):
    x, y, z = loc
    b = prim("cube", (x, y, z + h / 2), (w / 2, d / 2, h / 2), m=wall)
    r = prim("cone", (x, y, z + h + 1.0), (w * 0.75, d * 0.75, 1), m=roof, vertices=4, radius1=1, radius2=0.05, depth=2.0)
    r.rotation_euler = (0, 0, math.radians(45))
    for o in (b, r):
        o.rotation_euler.z += rot
    return b


# common materials are created per scene (after reset) by mk_common()
def mk_common():
    global TOOLWOOD, IRON, BASKET, CLAY, FLAME, DARK, BRASS, STONE, STONE_WET, MARI, MARI2, LEAF, BARK, SKIN, CLOTHS, HAIRM, SOILM
    _HCACHE.clear()
    _BEAD.clear()
    _LEAFT.clear()
    HAIRM = mat("hair", (0.01, 0.008, 0.007), None, 0.45, bump=0.1)
    SOILM = mat("soilb", (0.33, 0.12, 0.05), (0.5, 0.22, 0.1), 0.85, 20, 0.5)
    TOOLWOOD = mat("wood", (0.25, 0.15, 0.08), (0.4, 0.26, 0.14), 0.6, 30, 0.2)
    IRON = mat("iron", (0.12, 0.11, 0.1), (0.3, 0.2, 0.12), 0.5, 20, 0.3, metal=0.7)
    BASKET = mat("basket", (0.45, 0.3, 0.12), (0.65, 0.48, 0.25), 0.8, 60, 0.6)
    CLAY = mat("clay", (0.35, 0.12, 0.05), (0.5, 0.2, 0.08), 0.8, 30, 0.2)
    FLAME = emissive("flame", (1.0, 0.6, 0.2), 60)
    DARK = mat("dark", (0.02, 0.02, 0.02), None, 0.9, bump=0)
    BRASS = mat("brass", (0.75, 0.5, 0.18), (0.95, 0.72, 0.3), 0.28, 40, 0.15, metal=1.0)
    STONE = mat("stone", (0.06, 0.06, 0.065), (0.16, 0.15, 0.15), 0.35, 18, 0.12, coat=0.3,
                stripes=None)
    STONE_WET = mat("stonewet", (0.05, 0.045, 0.045), (0.12, 0.1, 0.09), 0.18, 14, 0.15, coat=0.8)
    MARI = mat("marigold", (0.95, 0.38, 0.02), (1.0, 0.55, 0.05), 0.7, 80, 0.8)
    MARI2 = mat("marigold2", (1.0, 0.7, 0.05), (1.0, 0.85, 0.2), 0.7, 80, 0.8)
    LEAF = mat("leaf", (0.04, 0.12, 0.03), (0.12, 0.25, 0.06), 0.65, 6, 0.6)
    BARK = mat("bark", (0.12, 0.08, 0.05), (0.25, 0.18, 0.12), 0.85, 12, 0.8)
    SKIN = mat("skin", (0.2, 0.09, 0.045), (0.28, 0.13, 0.07), 0.55, 20, 0.05)
    SKIN.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.15
    CLOTHS = [mat(f"cl{i}", c, tuple(v * 0.7 for v in c), 0.85, 25, 0.25) for i, c in enumerate(
        [(0.75, 0.72, 0.65), (0.5, 0.05, 0.04), (0.04, 0.12, 0.35), (0.7, 0.32, 0.03), (0.1, 0.25, 0.1), (0.4, 0.06, 0.25),
         (0.75, 0.55, 0.1), (0.22, 0.2, 0.2)])]


# ------------------------------------------------------------------ output
def save_points(name, pts):
    sc = bpy.context.scene
    W, H = sc.render.resolution_x, sc.render.resolution_y
    out = []
    for p in pts:
        v = world_to_camera_view(sc, sc.camera, Vector(p))
        if v.z > 0:
            out.append([v.x, 1 - v.y, v.z])
    json.dump(out, open(f"{OUT}/{name}_pts.json", "w"))


def _depth_pass(name):
    sc = bpy.context.scene
    dm = bpy.data.materials.get("depthm")
    if dm is None:
        dm = emissive("depthm", (1, 1, 1), 1)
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
    sc.render.filepath = f"{OUT}/{name}_depth.exr"
    bpy.ops.render.render(write_still=True)
    vl.material_override = None
    sc.world, sc.cycles.samples, sc.cycles.use_denoising, sc.render.filter_size = save
    for o in lights:
        o.hide_render = False


def render(name, q, pts=(), alts=()):
    """alts: (suffix, loc, target, lens, dof, fstop) extra camera set-ups rendered from the same scene"""
    sc = bpy.context.scene
    os.makedirs(OUT, exist_ok=True)
    only = os.environ.get("ONLY_CAM")
    cams = [("", None)] + [(a[0], a) for a in alts]
    for suf, a in cams:
        if only is not None and suf != only:
            continue
        if a is not None:
            co = sc.camera
            co.location = a[1]
            look_at(co, a[2])
            co.data.lens = a[3]
            co.data.dof.use_dof = a[4] is not None
            if a[4] is not None:
                co.data.dof.focus_distance = a[4]
                co.data.dof.aperture_fstop = a[5]
        nm = name + suf
        save_points(nm, pts)
        sc.render.filepath = f"{OUT}/{nm}.exr"
        bpy.ops.render.render(write_still=True)
        _depth_pass(nm)
        print("rendered", nm, flush=True)


# ================================================================== SHOTS
def s1_wide(q):
    reset()
    sc = setup(q)
    mk_common()
    FOG.update(col=(0.85, 0.72, 0.6), dist=420.0, str=1.6)
    world_sky(6, 95, 0.9, haze=2.5)
    sun(95, 8, 3.5, (1, 0.78, 0.55))
    soil = mat("soil", (0.36, 0.12, 0.05), (0.55, 0.24, 0.1), 0.85, 0.8, 0.5)
    wetsoil = mat("wets", (0.22, 0.08, 0.04), (0.35, 0.14, 0.07), 0.3, 1.5, 0.3, coat=0.5)
    grass = mat("grass", (0.12, 0.22, 0.05), (0.3, 0.38, 0.1), 0.8, 0.6, 0.4)
    water = mat("water", (0.15, 0.13, 0.1), None, 0.03, 2, 0.05, trans=0.0, coat=1.0)

    def ground(x, y):
        r = np.hypot(x / 22, (y - 10) / 15)
        pit = -2.2 * np.exp(-r ** 4)
        return pit + 0.25 * fbm(x, y, 1, 4, 0.08) + np.where(r > 1.2, 0.15 * fbm(x, y, 2, 3, 0.03), 0)

    heightfield("ground", 70, 60, 300, 260, ground, (0, 10, 0), soil)
    # muddy water in the bottom of the pit
    prim("plane", (0, 10, -1.95), (14, 8, 1), m=water)
    # grass beyond the pit + mounds of dug earth
    gr = heightfield("grass", 600, 400, 240, 160, lambda x, y: np.where(np.hypot(x / 30, (y - 10) / 24) > 1, 0.3 + 1.2 * np.clip(fbm(x, y, 3, 4, 0.01), 0, 9), -5),
                     (0, 200, 0), grass)
    gmat = mat("tuft", (0.15, 0.25, 0.05), (0.35, 0.4, 0.1), 0.7, 5, 0.1)
    tuft = blades_template("tuft", 10, 0.35, 0.01, gmat, seed=5, spread=0.6)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 40, 0.3))
    tb = bpy.context.active_object
    tb.scale = (90, 40, 1)
    scatter(tb, tuft, 3 if q == "final" else 1, 0.6, 1.4, seed=3, hide_target=True)
    for i in range(9):
        a = i / 9 * 6.28
        if math.sin(a) < -0.3:
            continue
        rock((math.cos(a) * 25, 10 + math.sin(a) * 18, 0.2), RNG(i).uniform(1.5, 3), soil, seed=i, squash=0.35)
    # distant Eastern Ghats ridges
    for k, (yy, amp, col) in enumerate(((330, 55, (0.3, 0.32, 0.3)), (480, 90, (0.32, 0.33, 0.36)), (650, 140, (0.4, 0.4, 0.44)))):
        mm = mat(f"hill{k}", col, tuple(min(1, v * 1.2) for v in col), 0.9, 0.05, 0.2)
        heightfield(f"hill{k}", 2000, 160, 300, 30, lambda x, y, amp=amp, k=k, yy=yy: amp * (0.6 + 0.4 * fbm(x, y * 0.2, 10 + k, 5, 0.0025)) *
                    np.clip(1 - np.abs(y - yy) / 80, 0, 1) ** 0.6, (0, yy, 0), mm)
    # palms / trees around the field
    for i, (x, y) in enumerate(((-60, 70), (-48, 80), (55, 60), (70, 90), (-90, 110), (95, 120), (20, 140))):
        tree((x, y, 0.5), RNG(i).uniform(9, 13), RNG(i).uniform(4, 6), LEAF, BARK, seed=i)
    # villagers working: diggers, basket carriers (silhouetted against the dawn)
    r_ = RNG(5)
    for i in range(22):
        a = r_.uniform(0, 6.28)
        rr = r_.uniform(0.3, 0.95)
        x, y = math.cos(a) * 20 * rr, 10 + math.sin(a) * 13 * rr
        z = float(ground(np.array([x]), np.array([y]))[0])
        pose = ["dig", "dig", "walk", "stand"][i % 4]
        human((x, y, z), r_.uniform(1.55, 1.7), r_.uniform(0, 6.28), CLOTHS[i % len(CLOTHS)], SKIN, pose,
              tool="shovel" if pose == "dig" else ("basket" if pose == "walk" else None), seed=i)
    # baskets and tools in the foreground
    prim("uv_sphere", (-2.5, -6.5, 0.15), (0.45, 0.45, 0.18), m=BASKET)
    st = prim("cylinder", (-1.2, -7.2, 0.4), m=TOOLWOOD, vertices=8, radius=0.025, depth=1.4)
    st.rotation_euler = (0.9, 0.2, 0.4)
    camera((8, -22, 6.5), (0, 14, 0.0), 30)
    render("s1_wide", q, alts=[("b", (3, -3.5, -0.2), (-2, 14, -0.6), 30, None, None)])


def s1_tools(q):
    reset()
    sc = setup(q)
    mk_common()
    FOG.update(col=(0.9, 0.7, 0.5), dist=150.0, str=1.6)
    world_sky(4, 180, 1.0, haze=3)
    sun(180, 6, 4.0, (1, 0.72, 0.45))
    soil = mat("soil", (0.33, 0.11, 0.05), (0.55, 0.24, 0.1), 0.8, 3, 0.8)
    heightfield("ground", 60, 60, 300, 300, lambda x, y: 0.05 * fbm(x, y, 4, 5, 0.6) + 0.15 * fbm(x, y, 5, 3, 0.04) * np.clip((y + 1) / 8, 0, 1), (0, 15, 0), soil)
    for i in range(30):
        r_ = RNG(100 + i)
        rock((r_.uniform(-3, 3), r_.uniform(-1, 6), 0.05), r_.uniform(0.05, 0.25), soil, seed=100 + i, squash=0.6)
    # shovel stuck in the earth + crowbar + basket of soil
    st = prim("cylinder", (0.25, 1.0, 0.75), m=TOOLWOOD, vertices=12, radius=0.025, depth=1.5)
    st.rotation_euler = (0.25, -0.2, 0)
    bl = prim("cube", (0.1, 1.15, 0.05), (0.13, 0.015, 0.17), m=IRON)
    bl.rotation_euler = (0.25, -0.2, 0)
    cb = prim("cylinder", (-0.6, 0.8, 0.06), m=IRON, vertices=8, radius=0.02, depth=1.6)
    cb.rotation_euler = (1.5, 0, 1.1)
    bk = prim("uv_sphere", (-0.35, 1.9, 0.12), (0.4, 0.4, 0.16), m=BASKET, segments=32, ring_count=16)
    prim("uv_sphere", (-0.35, 1.9, 0.2), (0.34, 0.34, 0.12), m=soil)
    # silhouetted workers against the low sun
    for i, (x, y) in enumerate(((1.8, 7), (-2.2, 9), (3.5, 12), (0.2, 14))):
        human((x, y, 0.1), 1.65, RNG(i).uniform(0, 6.28), CLOTHS[i], SKIN, "dig" if i % 2 == 0 else "walk",
              tool="shovel" if i % 2 == 0 else "basket", seed=i)
    camera((0.6, -1.6, 0.35), (0, 6, 0.6), 24, dof=2.8, fstop=4)
    render("s1_tools", q)


def s2_find(q):
    reset()
    sc = setup(q)
    mk_common()
    FOG.update(dist=0)
    world_sky(18, 120, 0.6, haze=2)
    sun(120, 25, 3.0, (1, 0.85, 0.65))
    area((-2, -2, 3), (0, 0.4, 0.3), 120, 2, (1, 0.9, 0.75))
    mud = mat("mud", (0.07, 0.035, 0.018), (0.16, 0.075, 0.035), 0.3, 6, 0.9, coat=0.5)
    heightfield("mud", 8, 8, 300, 300, lambda x, y: 0.02 * fbm(x, y, 6, 6, 1.5) + 0.006 * np.sin(x * 25) * np.cos(y * 21), (0, 0.5, 0), mud)
    stone = mat("lstone", (0.018, 0.017, 0.017), (0.07, 0.04, 0.025), 0.6, 9, 0.3, coat=0.1)
    # lingam emerging from the mud, tilted
    lg = lingam((0, 0.8, -0.12), 0.55, stone, yoni=False)
    lg.rotation_euler = (-0.22, 0.14, 0)
    # anklets and bell in the mud
    gajjelu((-0.42, 0.25, 0.02), 0.08, 16, BRASS, rot=(0.25, 0.1, 0))
    gajjelu((-0.25, 0.05, 0.015), 0.07, 14, BRASS, rot=(-0.2, 0.3, 0.4))
    muvva((0.38, 0.15, 0.04), 0.045, BRASS)
    # wet puddles
    wat = mat("puddle", (0.1, 0.07, 0.05), None, 0.02, 2, 0.02, coat=1.0)
    prim("plane", (0.45, 0.9, 0.0), (0.4, 0.25, 1), m=wat)
    camera((0.1, -1.05, 0.42), (-0.05, 0.6, 0.15), 40, dof=1.25, fstop=2.2)
    render("s2_find", q, alts=[("b", (-0.55, -0.45, 0.22), (-0.33, 0.18, 0.02), 50, 0.62, 2.0)])


def s2_shrine(q):
    reset()
    sc = setup(q)
    mk_common()
    FOG.update(col=(0.8, 0.7, 0.55), dist=160.0, str=1.2)
    world_sky(12, 250, 0.8, haze=2)
    sun(250, 14, 3.5, (1, 0.8, 0.55))
    earth = mat("earth", (0.3, 0.2, 0.1), (0.45, 0.32, 0.18), 0.85, 2, 0.5)
    grass = mat("grass", (0.1, 0.2, 0.05), (0.25, 0.35, 0.08), 0.8, 1.5, 0.4)
    heightfield("ground", 200, 200, 200, 200, lambda x, y: 0.1 * fbm(x, y, 7, 4, 0.2), (0, 60, 0), grass)
    prim("cylinder", (0, 2.0, 0.02), m=earth, vertices=48, radius=4.5, depth=0.06)
    # pond on the right
    water = mat("pond", (0.04, 0.07, 0.06), None, 0.02, 2, 0.02, coat=1.0)
    prim("plane", (14, 12, 0.05), (9, 14, 1), m=water)
    # big banyan tree with aerial roots
    tree((-0.5, 5.0, 0), 10, 8, LEAF, BARK, seed=3, roots=14, crown_n=30, trunk=1.8, stems=7, leaves=60 if q == "final" else 15)
    # stone platform + lingam + yoni
    plat = mat("plat", (0.32, 0.3, 0.27), (0.45, 0.42, 0.38), 0.8, 4, 0.6)
    prim("cube", (0, 1.6, 0.25), (1.2, 1.0, 0.25), m=plat)
    stone = mat("lstone", (0.05, 0.05, 0.05), (0.12, 0.11, 0.11), 0.25, 10, 0.12, coat=0.5, stripes=(0.0, 0.0, 0.0))
    stone = mat("lst2", (0.05, 0.05, 0.05), (0.12, 0.11, 0.11), 0.25, 10, 0.12, coat=0.5)
    lingam((0, 1.5, 0.5), 0.55, stone)
    # marigold garlands draped on the lingam + strung between roots
    bead_string((-0.2, 1.3, 1.02), (0.2, 1.3, 1.02), 0.25, 22, 0.022, [MARI, MARI2], 1)
    bead_string((-1.6, 1.0, 2.4), (1.6, 1.0, 2.4), 0.5, 60, 0.03, [MARI, MARI2], 2)
    bead_string((-1.6, 1.0, 2.4), (-1.6, 1.0, 0.5), 0.0, 30, 0.03, [MARI], 3)
    bead_string((1.6, 1.0, 2.4), (1.6, 1.0, 0.5), 0.0, 30, 0.03, [MARI], 4)
    # oil lamps along the platform edge
    pts = []
    for i in range(9):
        diya((-0.95 + i * 0.24, 0.72, 0.5), 1.2, pts)
    # bells, flags
    muvva((0.9, 1.0, 2.2), 0.08, BRASS)
    flag = mat("flag", (0.9, 0.35, 0.05), None, 0.8, bump=0)
    prim("cylinder", (1.8, 2.6, 1.6), m=TOOLWOOD, vertices=8, radius=0.03, depth=3.2)
    fl = prim("plane", (2.15, 2.6, 2.95), (0.35, 0.22, 1), rot=(1.57, 0, 0), m=flag)
    # a few devotees offering prayers (seen from behind / side)
    for i, (x, y, rt) in enumerate(((-1.8, -0.6, 0.3), (1.9, -0.4, -0.4))):
        human((x, y, 0.04), 1.6, rt + 3.14, CLOTHS[i + 1], SKIN, "pray", seed=i)
    gmat = mat("tuft", (0.12, 0.22, 0.05), (0.3, 0.36, 0.09), 0.7, 5, 0.1)
    tuft = blades_template("tuft", 10, 0.25, 0.008, gmat, seed=6, spread=0.6)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 6, 0.08))
    tb = bpy.context.active_object
    tb.scale = (40, 30, 1)
    scatter(tb, tuft, 6 if q == "final" else 2, 0.5, 1.3, seed=4, hide_target=True)
    camera((0.6, -5.8, 1.25), (0, 1.8, 1.5), 30, dof=5.6, fstop=4)
    render("s2_shrine", q, pts, alts=[("b", (0.35, -0.9, 0.95), (0, 1.5, 0.85), 45, 2.45, 2.4)])


def s3_trail(q):
    reset()
    sc = setup(q)
    mk_common()
    FOG.update(col=(0.85, 0.75, 0.65), dist=90.0, str=1.6)
    world_sky(5, 10, 1.0, haze=4)
    sun(10, 7, 3.5, (1, 0.75, 0.5))
    rockm = mat("rock", (0.13, 0.09, 0.06), (0.25, 0.18, 0.12), 0.85, 1.5, 0.9)
    dirt = mat("dirt", (0.3, 0.2, 0.12), (0.45, 0.33, 0.2), 0.9, 4, 0.5)
    def G(x, y):
        x = np.asarray(x, float)
        y = np.asarray(y, float)
        path = 1.5 * np.sin(y / 10)
        return y * 0.32 + 1.5 * fbm(x, y, 8, 5, 0.05) * np.clip(np.abs(x - path) / 5, 0.15, 1) + 0.02 * x * x

    def gz(x, y):
        return float(G([x], [y])[0])

    heightfield("hill", 120, 160, 260, 340, G, (0, 60, 0), rockm)
    tp = heightfield("trailp", 3, 120, 6, 240, lambda x, y: G(x + 1.5 * np.sin(y / 10), y) + 0.05, (0, 50, 0), dirt)
    co = np.zeros(len(tp.data.vertices) * 3)
    tp.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    co[:, 0] += 1.5 * np.sin(co[:, 1] / 10)
    tp.data.vertices.foreach_set("co", co.ravel())
    tp.data.update()
    r_ = RNG(9)
    for i in range(70):
        x, y = r_.uniform(-25, 25), r_.uniform(2, 90)
        if abs(x - 1.5 * math.sin(y / 10)) < 2.2:
            continue
        rock((x, y, gz(x, y)), r_.uniform(0.6, 2.6), rockm, seed=200 + i)
    for i in range(26):
        x, y = r_.uniform(-30, 30), r_.uniform(8, 110)
        if abs(x) < 5:
            continue
        tree((x, y, gz(x, y) - 0.3), r_.uniform(6, 10), r_.uniform(2.5, 4), LEAF, BARK, seed=300 + i, crown_n=9)
    # devotees climbing the trail in a line
    for i in range(8):
        y = 6 + i * 3.2
        x = 1.5 * math.sin(y / 10)
        human((x, y, gz(x, y) + 0.05), 1.62, 3.14 + r_.uniform(-0.3, 0.3), CLOTHS[i % 8], SKIN, "climb", seed=400 + i)
    camera((0.5, -4, gz(0.5, -4) + 1.7), (0.5, 30, gz(0.5, 30) + 2.0), 30)
    render("s3_trail", q, alts=[("b", (4, 34, gz(4, 34) + 4.5), (0.8, 16, gz(0.8, 16) + 0.8), 32, None, None)])


def s3_reveal(q):
    reset()
    sc = setup(q)
    mk_common()
    FOG.update(col=(0.95, 0.75, 0.55), dist=700.0, str=1.6)
    world_sky(4, 15, 1.1, haze=4)
    sun(180 + 15, 5, 4.5, (1, 0.7, 0.45))
    rockm = mat("rock", (0.22, 0.15, 0.1), (0.4, 0.3, 0.2), 0.85, 0.8, 0.9)
    # hilltop rock dome
    heightfield("top", 80, 80, 260, 260, lambda x, y: 6 - 0.012 * (x * x + y * y) + 0.6 * fbm(x, y, 11, 5, 0.08), (0, 0, 0), rockm)
    # valley far below with forest + distant ridges
    val = mat("valley", (0.08, 0.16, 0.05), (0.18, 0.26, 0.1), 0.9, 0.02, 0.3)
    heightfield("valley", 2500, 2500, 220, 220, lambda x, y: -60 + 12 * fbm(x, y, 12, 5, 0.004), (0, 600, 0), val)
    for k, (yy, amp) in enumerate(((700, 90), (1000, 150), (1400, 220))):
        mm = mat(f"r{k}", (0.32, 0.3, 0.33), (0.4, 0.38, 0.42), 0.9, 0.01, 0.2)
        heightfield(f"r{k}", 4000, 200, 300, 30, lambda x, y, amp=amp, k=k, yy=yy: -60 + amp * (0.6 + 0.4 * fbm(x, y * 0.1, 20 + k, 5, 0.0015)) *
                    np.clip(1 - np.abs(y - yy) / 100, 0, 1) ** 0.5, (0, yy, 0), mm)
    # the 16-feet (~4.9 m) Sivalingam on the summit
    stone = mat("big", (0.08, 0.075, 0.07), (0.2, 0.18, 0.17), 0.45, 3, 0.4)
    rock((0, 6, 5.4), 4.2, rockm, seed=77, squash=0.3)
    lingam((0, 6, 6.2), 4.9, stone, yoni=True)
    bead_string((-1.4, 4.3, 8.0), (1.4, 4.3, 8.0), 1.3, 60, 0.07, [MARI, MARI2], 9)
    for i in range(12):
        rock((RNG(i).uniform(-9, 9), RNG(i + 50).uniform(0, 14), 5.5), RNG(i).uniform(0.6, 1.8), rockm, seed=500 + i)
    # devotees at its base for scale, some with folded hands
    for i, (x, y) in enumerate(((-3.8, 1.5), (-2.6, 0.6), (3.2, 1.0), (4.3, 2.2), (-1.2, -1.2), (1.0, -1.6))):
        human((x, y, 6 - 0.012 * (x * x + y * y) - 0.05), 1.62, 3.14 + RNG(i).uniform(-0.4, 0.4), CLOTHS[i % 8], SKIN,
              "pray" if i % 2 else "stand", seed=600 + i)
    camera((-1.6, -7.5, 6.9), (0, 6, 9.6), 22)
    render("s3_reveal", q, alts=[("b", (-4, -32, 4.5), (0, 6, 7.5), 30, None, None)])


def s4_fields(q):
    reset()
    sc = setup(q)
    mk_common()
    FOG.update(col=(0.95, 0.8, 0.6), dist=500.0, str=1.6)
    world_sky(9, 250, 1.0, haze=2.5)
    sun(250, 10, 4.0, (1, 0.8, 0.55))
    mud = mat("paddymud", (0.12, 0.1, 0.06), None, 0.2, 2, 0.1, coat=0.6)
    g = heightfield("field", 220, 260, 120, 140, lambda x, y: 0.05 * fbm(x, y, 13, 3, 0.1), (0, 110, 0), mud)
    # paddy: instanced clumps scattered with geometry nodes (near plots) + green far fields
    paddy = mat("paddy", (0.12, 0.25, 0.03), (0.3, 0.38, 0.07), 0.55, 4, 0.1)
    paddy_t = mat("paddytip", (0.35, 0.33, 0.07), (0.5, 0.42, 0.1), 0.6, 6, 0.1)
    clump = blades_template("clump", 14, 0.7, 0.012, paddy, seed=1, spread=0.45)
    clump2 = blades_template("clump2", 12, 0.75, 0.012, paddy_t, seed=2, spread=0.5)
    farf = mat("farfield", (0.12, 0.28, 0.04), (0.3, 0.42, 0.08), 0.8, 0.15, 0.6)
    heightfield("farfield", 1200, 800, 60, 40, lambda x, y: 0.4 + 0 * x, (0, 520, 0), farf)
    dens = 9 if q == "final" else 3
    for k, (x0, x1, y0, y1) in enumerate(((-40, 15, -2, 12), (15, 60, -2, 12), (-40, 15, 12, 38), (15, 60, 12, 38),
                                           (-80, -40, -2, 38), (-80, 15, 38, 64), (15, 90, 38, 64), (-90, 90, 64, 120))):
        bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, 0.02))
        bed = bpy.context.active_object
        bed.scale = ((x1 - x0) / 2 * 2 * 0.98 / 2 * 2 / 2, (y1 - y0) * 0.97 / 2 * 2 / 2, 1)
        bed.scale = ((x1 - x0) * 0.98, (y1 - y0) * 0.97, 1)
        scatter(bed, clump if k % 3 else clump2, dens * (1.0 if y1 < 40 else 0.5), 0.75, 1.25, seed=k, hide_target=True)
    # bunds between plots
    bund = mat("bund", (0.25, 0.18, 0.1), (0.35, 0.27, 0.15), 0.9, 2, 0.4)
    for yy in (-2, 12, 38, 64, 120):
        prim("cube", (0, yy, 0.12), (110, 0.35, 0.18), m=bund)
    for xx in (-40, 15):
        prim("cube", (xx, 60, 0.12), (0.35, 62, 0.18), m=bund)
    # a farmer walking on the bund + egrets
    human((14.6, 22, 0.28), 1.62, 3.3, CLOTHS[0], SKIN, "walk", seed=31, female=False)
    human((15.3, 30, 0.28), 1.55, 3.0, CLOTHS[1], SKIN, "walk", tool="basket", seed=32, female=True)
    egret = mat("egret", (0.9, 0.9, 0.88), None, 0.6, bump=0)
    for i in range(6):
        x, y = RNG(i).uniform(-30, 40), RNG(i + 40).uniform(15, 60)
        _blob((x, y, 0.75), 0.12, 0.25, 0.12, egret)
        _blob((x, y - 0.25, 0.92), 0.05, 0.08, 0.05, egret)
    # village with huts and trees at the edge + hills
    wall = mat("wall", (0.75, 0.62, 0.48), (0.85, 0.75, 0.6), 0.9, 2, 0.3)
    roof = mat("roof", (0.35, 0.12, 0.06), (0.5, 0.2, 0.1), 0.8, 3, 0.4)
    for i in range(10):
        hut((-60 + i * 13 + RNG(i).uniform(-3, 3), 235 + RNG(i).uniform(-6, 6), 0), 6, 5, 3, RNG(i).uniform(0, 1), wall, roof)
    for i in range(22):
        tree((RNG(i).uniform(-120, 120), RNG(i + 9).uniform(225, 270), 0), RNG(i).uniform(9, 15), RNG(i).uniform(4, 7), LEAF, BARK, seed=700 + i, crown_n=8)
    for k, (yy, amp) in enumerate(((420, 70), (650, 120))):
        mm = mat(f"h{k}", (0.25, 0.3, 0.26), (0.32, 0.36, 0.33), 0.9, 0.01, 0.2)
        heightfield(f"h{k}", 3000, 200, 300, 30, lambda x, y, amp=amp, k=k, yy=yy: amp * (0.6 + 0.4 * fbm(x, y * 0.1, 30 + k, 5, 0.002)) *
                    np.clip(1 - np.abs(y - yy) / 100, 0, 1) ** 0.5, (0, yy, 0), mm)
    camera((4, 1.5, 1.55), (10, 60, 1.2), 30)
    render("s4_fields", q, alts=[("b", (11.5, 12, 0.75), (15, 26, 1.3), 40, 12.0, 4)])


def s4_temple(q):
    reset()
    sc = setup(q)
    mk_common()
    FOG.update(col=(0.9, 0.7, 0.5), dist=120.0, str=1.2)
    world_sky(7, 230, 0.9, haze=2.5)
    sun(230, 9, 3.5, (1, 0.75, 0.5))
    floor = mat("floor", (0.35, 0.32, 0.28), (0.5, 0.46, 0.4), 0.75, 1.2, 0.5)
    granite = mat("granite", (0.38, 0.34, 0.3), (0.55, 0.5, 0.44), 0.85, 2.5, 0.7)
    grass = mat("grass", (0.1, 0.2, 0.05), (0.25, 0.35, 0.08), 0.8, 1.5, 0.4)
    heightfield("g", 300, 300, 120, 120, lambda x, y: 0.2 * fbm(x, y, 14, 3, 0.05), (0, 100, -0.05), grass)
    prim("cube", (0, 2, 0.15), (5, 5, 0.15), m=floor)
    # rustic stone shrine: pillars + slab roof + small stepped tower
    for x in (-1.6, 1.6):
        for y in (0.4, 3.6):
            prim("cube", (x, y, 1.6), (0.22, 0.22, 1.3), m=granite)
    prim("cube", (0, 2, 3.0), (2.2, 2.2, 0.18), m=granite)
    for k in range(4):
        prim("cube", (0, 2, 3.4 + k * 0.42), (1.6 - k * 0.32, 1.6 - k * 0.32, 0.21), m=granite)
    prim("uv_sphere", (0, 2, 5.3), (0.25, 0.25, 0.35), m=BRASS)
    stone = mat("lst", (0.05, 0.05, 0.05), (0.12, 0.11, 0.11), 0.25, 10, 0.12, coat=0.5)
    lingam((0, 2.2, 0.3), 0.75, stone)
    bead_string((-0.28, 1.95, 1.0), (0.28, 1.95, 1.0), 0.3, 24, 0.025, [MARI, MARI2], 5)
    bead_string((-1.6, 0.4, 2.8), (1.6, 0.4, 2.8), 0.6, 70, 0.035, [MARI, MARI2], 6)
    pts = []
    for i in range(14):
        a = i / 14 * 6.28
        diya((math.cos(a) * 1.3, 2.2 + math.sin(a) * 1.3, 0.3), 1.3, pts)
    for i in range(8):
        diya((-2.8 + i * 0.8, -0.6, 0.3), 1.3, pts)
    # devotees lighting lamps
    human((-1.2, -1.3, 0.3), 1.6, 0.2, CLOTHS[1], SKIN, "pray", seed=1)
    human((1.0, -1.5, 0.3), 1.55, -0.2, CLOTHS[3], SKIN, "pray", seed=2)
    for i in range(8):
        tree((RNG(i).uniform(-30, 30), RNG(i + 3).uniform(15, 40), 0), RNG(i).uniform(8, 12), RNG(i).uniform(3, 5), LEAF, BARK, seed=800 + i, crown_n=9)
    camera((2.6, -6.5, 1.6), (0, 2, 1.8), 30, dof=7.5, fstop=4)
    render("s4_temple", q, pts, alts=[("b", (0.9, -1.1, 0.6), (0.1, 1.2, 0.65), 50, 1.6, 2.0)])


def s5_night(q):
    reset()
    sc = setup(q)
    mk_common()
    FOG.update(col=(0.05, 0.05, 0.1), dist=180.0, str=1.0)
    world_color((0.006, 0.008, 0.02), 1.0, top=(0.002, 0.003, 0.012))
    ground = mat("ng", (0.06, 0.045, 0.03), (0.1, 0.075, 0.05), 0.9, 1, 0.3)
    heightfield("g", 400, 400, 120, 120, lambda x, y: 0.2 * fbm(x, y, 15, 3, 0.03), (0, 150, 0), ground)
    moon = point((-60, 150, 80), 0, (0.6, 0.7, 1))
    sun(-30, 25, 0.04, (0.5, 0.6, 1.0))
    # temple with gopuram-like tower, outlined in lights (wireframe copies with emissive material)
    granite = mat("granite", (0.35, 0.3, 0.26), (0.5, 0.45, 0.4), 0.85, 2, 0.6)
    lightm = emissive("bulbs", (1.0, 0.7, 0.3), 5)
    tower = []
    tower.append(prim("cube", (0, 60, 3), (6, 5, 3), m=granite))
    for k in range(6):
        tower.append(prim("cube", (0, 60, 6.5 + k * 1.6), (4.6 - k * 0.7, 3.8 - k * 0.55, 0.8), m=granite))
    prim("uv_sphere", (0, 60, 16.6), (0.5, 0.5, 0.8), m=BRASS)
    for t in tower:
        w = t.copy()
        w.data = t.data.copy()
        link(w)
        w.scale = tuple(v * 1.02 for v in t.scale)
        md = w.modifiers.new("wf", "WIREFRAME")
        md.thickness = 0.12
        setmat(w, lightm)
    point((0, 52, 4), 1200, (1, 0.65, 0.3), 3)
    # string lights radiating from the tower top
    cols = [emissive(f"sl{i}", c, 10) for i, c in enumerate([(1, 0.2, 0.1), (0.2, 1, 0.3), (0.2, 0.4, 1), (1, 0.85, 0.2), (1, 0.3, 0.8)])]
    pts = []
    for i in range(14):
        a = math.radians(-160 + i * 23)
        end = (math.cos(a) * 40, 60 + math.sin(a) * 40 - 15, 3.5)
        for o in bead_string((0, 60, 15), end, 2.5, 70, 0.09, cols, 10 + i):
            pts.append(tuple(o.location))
    # stalls with glowing interiors in two rows along the approach
    r_ = RNG(16)
    tarp = [mat(f"tp{i}", c, None, 0.8, bump=0) for i, c in enumerate([(0.6, 0.05, 0.05), (0.05, 0.2, 0.6), (0.8, 0.5, 0.05), (0.1, 0.5, 0.2)])]
    for side in (-1, 1):
        for k in range(10):
            x, y = side * 9, 8 + k * 5
            prim("cube", (x, y, 1.2), (1.8, 2.0, 1.2), m=tarp[r_.integers(0, 4)])
            glowm = emissive(f"st{side}{k}", (1.0, 0.8, 0.5), r_.uniform(6, 12))
            prim("cube", (x - side * 1.75, y, 1.0), (0.06, 1.8, 0.9), m=glowm)
            point((x - side * 2.4, y, 2.2), 250, (1, 0.8, 0.55), 0.5)
            for j in range(6):
                pts.append((x - side * 1.9, y - 1.8 + j * 0.7, 2.45))
                bead_string(pts[-1], pts[-1], 0, 1, 0.08, [cols[j % 5]], j)
    # giant wheel (exhibition) on the right, outlined in lights
    wheel_c = (28, 48, 14)
    ring = prim("torus", wheel_c, rot=(1.57, 0, 0.5), m=lightm, major_radius=11, minor_radius=0.12)
    for k in range(24):
        a = k / 24 * 6.283
        p = (wheel_c[0] + math.cos(a) * 11 * math.cos(0.5), wheel_c[1] + math.cos(a) * 11 * math.sin(0.5), wheel_c[2] + math.sin(a) * 11)
        bead_string(p, p, 0, 1, 0.25, [cols[k % 5]], k)
        pts.append(p)
        if k == 0:
            spoke = prim("cylinder", (0, 0, -1000), m=lightm, vertices=4, radius=0.04, depth=11)
        sp = inst(spoke, ((wheel_c[0] + p[0]) / 2, (wheel_c[1] + p[1]) / 2, (wheel_c[2] + p[2]) / 2))
        d = Vector(p) - Vector(wheel_c)
        sp.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    leg = prim("cylinder", (28, 48, 7), m=granite, vertices=6, radius=0.25, depth=14)
    # dense crowd of devotees (simple figures, lit by the stalls)
    for i in range(320 if q == "final" else 160):
        x, y = r_.uniform(-6.5, 6.5), r_.uniform(2, 52)
        if r_.uniform() < 0.25:
            x = r_.uniform(-25, 25)
            y = r_.uniform(48, 58)
        human((x, y, 0.05), r_.uniform(1.45, 1.75), r_.uniform(0, 6.28), CLOTHS[r_.integers(0, 8)], SKIN,
              ["stand", "walk"][r_.integers(0, 2)], seed=900 + i)
    camera((2, -12, 7), (0, 40, 5), 30)
    render("s5_night", q, pts, alts=[("b", (1.5, 1, 1.7), (0, 50, 8), 24, None, None)])


def s5_annadanam(q):
    reset()
    sc = setup(q)
    mk_common()
    FOG.update(col=(0.06, 0.05, 0.08), dist=60.0, str=1.0)
    world_color((0.008, 0.01, 0.025), 1.0)
    ground = mat("ng", (0.25, 0.18, 0.12), (0.35, 0.26, 0.18), 0.9, 1, 0.3)
    heightfield("g", 200, 200, 80, 80, lambda x, y: 0.0 * x, (0, 60, 0), ground)
    # pandal (tent) with lights
    cloth = mat("pandal", (0.85, 0.7, 0.3), (0.95, 0.85, 0.5), 0.9, 2, 0.2)
    prim("cube", (0, 12, 4.2), (8, 16, 0.05), m=cloth)
    lightm = emissive("tubes", (1, 0.95, 0.85), 18)
    for k in range(8):
        prim("cube", (0, 2 + k * 3.6, 4.05), (5, 0.05, 0.03), m=lightm)
        point((0, 2 + k * 3.6, 3.7), 300, (1, 0.9, 0.75), 1.5)
    pole = mat("pole", (0.4, 0.3, 0.2), None, 0.8, bump=0)
    for x in (-7.5, 7.5):
        for y in range(-3, 29, 6):
            prim("cylinder", (x, y, 2.1), m=pole, vertices=8, radius=0.08, depth=4.2)
    # rows of people seated on the ground with banana leaves (annadanam)
    leafm = mat("banana", (0.05, 0.3, 0.04), (0.12, 0.45, 0.08), 0.4, 4, 0.2)
    rice = mat("rice", (0.9, 0.88, 0.8), None, 0.8, bump=0.1)
    r_ = RNG(17)
    for row, x in enumerate((-4.5, -1.5, 1.5, 4.5)):
        for k in range(16):
            y = 1 + k * 1.6
            side = 1 if row % 2 == 0 else -1
            prim("cube", (x + side * 0.55, y, 0.02), (0.32, 0.22, 0.01), m=leafm)
            prim("uv_sphere", (x + side * 0.55, y, 0.06), (0.1, 0.1, 0.05), m=rice)
            human((x, y, 0.0), r_.uniform(1.5, 1.7), (-1.57 if side > 0 else 1.57) + 3.14, CLOTHS[int(r_.integers(0, 8))], SKIN, "sit",
                  seed=2000 + row * 50 + k)
    # servers walking with buckets
    for i in range(5):
        human((r_.uniform(-3, 3), r_.uniform(2, 24), 0), 1.65, r_.uniform(0, 6.28), CLOTHS[i], SKIN, "walk", seed=1000 + i)
    camera((-3.0, -2.5, 1.7), (-1.0, 10, 0.5), 30, dof=7.0, fstop=2.8)
    render("s5_annadanam", q)


def s6_close(q):
    reset()
    sc = setup(q)
    mk_common()
    FOG.update(dist=0)
    world_color((0.004, 0.003, 0.003), 1.0)
    stone = mat("lstone", (0.02, 0.019, 0.019), (0.05, 0.047, 0.045), 0.3, 14, 0.12, coat=0.3)
    # (stripes are placed on the shaft in object space below)
    base = mat("yoni", (0.04, 0.038, 0.036), (0.1, 0.095, 0.09), 0.25, 12, 0.12, coat=0.5)
    floor = mat("fl", (0.1, 0.08, 0.06), (0.18, 0.14, 0.1), 0.6, 3, 0.4)
    prim("plane", (0, 0, 0), (10, 10, 1), m=floor)
    # yoni base
    prim("cylinder", (0, 0, 0.08), m=base, vertices=64, radius=0.55, depth=0.16)
    smooth(prim("cylinder", (0, 0, 0.22), m=base, vertices=64, radius=0.47, depth=0.12))
    sp = prim("cube", (0, -0.6, 0.24), (0.07, 0.26, 0.03), m=base)
    # shaft with tripundra (object space so the bands sit on the front)
    sh = prim("cylinder", (0, 0, 0.5), m=stone, vertices=96, radius=0.2, depth=0.44)
    smooth(sh)
    tp = prim("uv_sphere", (0, 0, 0.72), (0.2, 0.2, 0.19), m=stone, segments=96, ring_count=48)
    smooth(tp)
    # stripes need object coords relative to each part: put them on the shaft only (z in object space -0.22..0.22)
    sh.data.materials.clear()
    sh.data.materials.append(mat("shaft", (0.02, 0.019, 0.019), (0.05, 0.047, 0.045), 0.3, 14, 0.12, coat=0.3,
                                 stripes=(0.0, 0.058, 0.017)))
    # bilva leaves (trifoliate) on top and around + flowers
    bil = mat("bilva", (0.06, 0.25, 0.04), (0.15, 0.38, 0.08), 0.45, 8, 0.3)
    r_ = RNG(18)
    for k in range(9):
        a = r_.uniform(0, 6.28)
        cx, cy = math.cos(a) * r_.uniform(0, 0.12), math.sin(a) * r_.uniform(0, 0.12)
        for j in range(3):
            lf = prim("uv_sphere", (cx, cy, 0.9), (0.06, 0.025, 0.004), m=bil, segments=12, ring_count=6)
            lf.rotation_euler = (r_.uniform(-0.3, 0.3), r_.uniform(-0.3, 0.3), a + j * 2.09)
            lf.location = (cx + math.cos(a + j * 2.09) * 0.05, cy + math.sin(a + j * 2.09) * 0.05, 0.9 - 0.01 * j)
    for k in range(18):
        a = k / 18 * 6.28
        p = (math.cos(a) * 0.36, math.sin(a) * 0.36, 0.3)
        prim("uv_sphere", p, (0.03, 0.03, 0.025), m=MARI if k % 2 else MARI2, segments=10, ring_count=6)
    pts = []
    for p in ((-0.6, -0.45, 0.0), (0.62, -0.42, 0.0), (-0.35, -0.75, 0.0), (0.38, -0.78, 0.0)):
        diya(p, 1.6, pts)
    # incense stick
    inc = mat("inc", (0.2, 0.08, 0.05), None, 0.8, bump=0)
    s = prim("cylinder", (0.7, 0.1, 0.25), m=inc, vertices=6, radius=0.004, depth=0.5)
    s.rotation_euler = (0, -0.25, 0)
    ember = prim("uv_sphere", (0.76, 0.1, 0.49), (0.006,) * 3, m=emissive("emb", (1, 0.3, 0.05), 30))
    pts.append((0.76, 0.1, 0.5))
    area((0.6, -1.4, 1.6), (0, 0, 0.6), 10, 2.5, (1, 0.7, 0.45))
    area((-1.2, 0.8, 1.4), (0, 0, 0.6), 6, 1.0, (0.6, 0.7, 1.0))
    camera((0, -2.3, 0.82), (0, 0, 0.6), 60, dof=2.3, fstop=2.0)
    render("s6_close", q, pts, alts=[("b", (0.5, -0.95, 0.3), (0, 0, 0.62), 50, 1.12, 2.2)])


SHOTS = [s1_wide, s1_tools, s2_find, s2_shrine, s3_trail, s3_reveal, s4_fields, s4_temple, s5_night, s5_annadanam, s6_close]




def t_people(q):
    reset()
    setup(q)
    mk_common()
    FOG.update(dist=0)
    world_sky(20, 200, 0.7)
    sun(200, 30, 3.0)
    prim("plane", (0, 0, 0), (20, 20, 1), m=mat("g", (0.3, 0.2, 0.1), (0.4, 0.3, 0.2), 0.9, 2, 0.3))
    poses = [("stand", True, None), ("stand", False, None), ("walk", True, "basket"), ("dig", False, "shovel"), ("pray", True, None), ("sit", False, None), ("climb", False, None)]
    for i, (p, f, t) in enumerate(poses):
        human((-3 + i, 0, 0), 1.65, 0.3, CLOTHS[i], SKIN, p, tool=t, seed=i, female=f)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 900, 400
    camera((0, -9, 1.3), (0, 0, 0.8), 40)
    render("t_people", q)


SHOTS.append(t_people)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    which = args[0] if args else "all"
    q = args[1] if len(args) > 1 else "preview"
    for f in SHOTS:
        if which in ("all", f.__name__):
            f(q)
