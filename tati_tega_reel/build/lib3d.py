"""Shared Blender (bpy 5.x, Cycles) helpers for the Tati Tega reel: materials, primitives, characters, props."""
import math

import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix

RNG = np.random.default_rng


# ------------------------------------------------------------------ scene basics
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup(q, res=None, samples=None):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    if res is None:
        res = {"final": (1080, 1920), "mid": (720, 1280), "preview": (360, 640)}[q]
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.cycles.samples = samples or {"final": 64, "mid": 32, "preview": 16}[q]
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.blur_glossy = 1.0
    sc.cycles.sample_clamp_indirect = 6.0
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "16"
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    return sc


def look_at(obj, target):
    f = (Vector(target) - Vector(obj.location)).normalized()
    up = Vector((0, 0, 1))
    if abs(f.dot(up)) > 0.999:
        up = Vector((0, 1, 0))
    r = f.cross(up).normalized()
    u = r.cross(f)
    M = Matrix(((r.x, u.x, -f.x), (r.y, u.y, -f.y), (r.z, u.z, -f.z)))
    obj.rotation_euler = M.to_euler()


def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def camera(loc, target, lens=50, focus=None, fstop=2.8):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.clip_start = 0.01
    cd.clip_end = 500
    co = link(bpy.data.objects.new("cam", cd))
    co.location = loc
    look_at(co, target)
    sc.camera = co
    if focus:
        cd.dof.use_dof = True
        cd.dof.focus_distance = focus if not isinstance(focus, (tuple, list)) else (Vector(focus) - Vector(loc)).length
        cd.dof.aperture_fstop = fstop
    return co


def sun(az, elev, strength=3.0, color=(1, 0.92, 0.8), angle=3.0):
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy = strength
    ld.color = color
    ld.angle = math.radians(angle)
    o = link(bpy.data.objects.new("sun", ld))
    o.rotation_euler = (math.radians(90 - elev), 0, math.radians(az))
    return o


def point(loc, energy, color=(1, 0.55, 0.2), radius=0.05):
    ld = bpy.data.lights.new("pt", "POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    o = link(bpy.data.objects.new("pt", ld))
    o.location = loc
    return o


def area(loc, target, energy, size=2.0, color=(1, 1, 1)):
    ld = bpy.data.lights.new("ar", "AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    o = link(bpy.data.objects.new("ar", ld))
    o.location = loc
    look_at(o, target)
    return o


def world_grad(bottom, top, strength=1.0):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = (*top, 1)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1
    mr.inputs["From Max"].default_value = 1
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


# ------------------------------------------------------------------ materials
def _bsdf(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"], nt.nodes["Material Output"]


def pmat(name, c1, c2=None, rough=0.6, scale=6.0, bump=0.15, sss=0.0, sss_r=(1, 0.4, 0.2), coat=0.0,
         wave=None, emit=None, emit_str=0.0, trans=0.0, ior=1.45, spec=0.5, check=None, detail=4.0, ramp=(0.35, 0.7),
         metal=0.0, stretch=None):
    """Principled material: base colour from noise between c1/c2 (or wave stripes / checks), bump, SSS."""
    m, nt, bs, out = _bsdf(name)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Coat Weight"].default_value = coat
    bs.inputs["Specular IOR Level"].default_value = spec
    if trans:
        bs.inputs["Transmission Weight"].default_value = trans
        bs.inputs["IOR"].default_value = ior
    if sss:
        bs.inputs["Subsurface Weight"].default_value = sss
        bs.inputs["Subsurface Radius"].default_value = sss_r
        bs.inputs["Subsurface Scale"].default_value = 0.02
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if wave:  # (scale, distortion, axis) lengthwise fibre stripes
        tx = nt.nodes.new("ShaderNodeTexWave")
        tx.wave_type = "BANDS"
        tx.bands_direction = wave[2] if len(wave) > 2 else "X"
        tx.inputs["Scale"].default_value = wave[0]
        tx.inputs["Distortion"].default_value = wave[1]
        tx.inputs["Detail"].default_value = 3
        fac = tx.outputs["Fac"]
    elif check:
        tx = nt.nodes.new("ShaderNodeTexChecker")
        tx.inputs["Scale"].default_value = check
        tx.inputs["Color1"].default_value = (*c1, 1)
        tx.inputs["Color2"].default_value = (*c2, 1)
        fac = tx.outputs["Fac"]
    else:
        tx = nt.nodes.new("ShaderNodeTexNoise")
        tx.inputs["Scale"].default_value = scale
        tx.inputs["Detail"].default_value = detail
        fac = tx.outputs["Fac"]
    if stretch:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    else:
        nt.links.new(tc.outputs["Object"], tx.inputs["Vector"])
    if c2 is not None:
        rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].color = (*c1, 1)
        rp.color_ramp.elements[1].color = (*c2, 1)
        rp.color_ramp.elements[0].position = ramp[0]
        rp.color_ramp.elements[1].position = ramp[1]
        nt.links.new(fac, rp.inputs["Fac"])
        col = rp.outputs["Color"]
    else:
        bs.inputs["Base Color"].default_value = (*c1, 1)
        col = None
    if col is not None:
        nt.links.new(col, bs.inputs["Base Color"])
        if sss:
            nt.links.new(col, bs.inputs["Subsurface Radius"]) if False else None
    if bump:
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = bump
        nt.links.new(fac, bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], bs.inputs["Normal"])
    if emit:
        bs.inputs["Emission Color"].default_value = (*emit, 1)
        bs.inputs["Emission Strength"].default_value = emit_str
    return m


def ember_mat(name="embers", hot=1.0):
    """charcoal: dark rough surface whose cracks glow orange (noise thresholded into emission)."""
    m, nt, bs, out = _bsdf(name)
    bs.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeNewGeometry")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 70.0
    nt.links.new(tc.outputs["Position"], vor.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 30.0
    nz.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Position"], nz.inputs["Vector"])
    crack = nt.nodes.new("ShaderNodeMapRange")
    crack.inputs["From Min"].default_value = 0.0
    crack.inputs["From Max"].default_value = 0.025
    crack.inputs["To Min"].default_value = 1.0
    crack.inputs["To Max"].default_value = 0.0
    nt.links.new(vor.outputs["Distance"], crack.inputs["Value"])
    heat = nt.nodes.new("ShaderNodeMapRange")
    heat.inputs["From Min"].default_value = 0.62
    heat.inputs["From Max"].default_value = 0.75
    nt.links.new(nz.outputs["Fac"], heat.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(crack.outputs["Result"], mul.inputs[0])
    hm = nt.nodes.new("ShaderNodeMapRange")
    hm.inputs["From Min"].default_value = 0.42
    hm.inputs["From Max"].default_value = 0.62
    nt.links.new(nz.outputs["Fac"], hm.inputs["Value"])
    nt.links.new(hm.outputs["Result"], mul.inputs[1])
    nt.links.new(mul.outputs[0], mx.inputs[0])
    nt.links.new(heat.outputs["Result"], mx.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1)
    ramp.color_ramp.elements[1].color = (0.9, 0.18, 0.02, 1)
    ramp.color_ramp.elements[1].position = 0.6
    e = ramp.color_ramp.elements.new(0.95)
    e.color = (1.0, 0.5, 0.12, 1)
    nt.links.new(mx.outputs[0], ramp.inputs["Fac"])
    emn = nt.nodes.new("ShaderNodeEmission")
    emn.inputs["Strength"].default_value = 3.0 * hot
    nt.links.new(ramp.outputs["Color"], emn.inputs["Color"])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(bs.outputs["BSDF"], add.inputs[0])
    nt.links.new(emn.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    ash = nt.nodes.new("ShaderNodeValToRGB")
    ash.color_ramp.elements[0].color = (0.01, 0.008, 0.007, 1)
    ash.color_ramp.elements[1].color = (0.06, 0.055, 0.05, 1)
    ash.color_ramp.elements[0].position = 0.5
    nt.links.new(nz.outputs["Fac"], ash.inputs["Fac"])
    nt.links.new(ash.outputs["Color"], bs.inputs["Base Color"])
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = 0.6
    nt.links.new(vor.outputs["Distance"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], bs.inputs["Normal"])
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


def subsurf(obj, lv=2):
    md = obj.modifiers.new("ss", "SUBSURF")
    md.levels = lv
    md.render_levels = lv
    return obj


# ------------------------------------------------------------------ primitives
def prim(kind, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), m=None, **kw):
    getattr(bpy.ops.mesh, f"primitive_{kind}_add")(location=loc, rotation=rot, **kw)
    o = bpy.context.active_object
    o.scale = scale
    if m:
        setmat(o, m)
    return o


def blob(c, sx, sy, sz, m, seg=32, rot=(0, 0, 0)):
    o = prim("uv_sphere", c, (sx, sy, sz), rot, m=m, segments=seg, ring_count=seg // 2)
    return smooth(o)


def seg(a, b, r1, r2, m, verts=24):
    a, b = Vector(a), Vector(b)
    d = b - a
    o = prim("cone", (a + b) / 2, m=m, vertices=verts, radius1=r1, radius2=r2, depth=max(d.length, 1e-4))
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return smooth(o)


def capsule(a, b, r1, r2, m, verts=24):
    """limb: tapered cone with sphere caps (no visible seams at the joints)."""
    return [seg(a, b, r1, r2, m, verts), blob(a, r1, r1, r1, m, 20), blob(b, r2, r2, r2, m, 20)]


def mesh_obj(name, verts, faces, m=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    o = link(bpy.data.objects.new(name, me))
    if m:
        setmat(o, m)
    return o


def tube(path, radii, m, ring=20, name="tube", cap=True):
    """sweep a circle along a polyline (list of points) with per-point radius; returns object."""
    P = [Vector(p) for p in path]
    n = len(P)
    verts, faces = [], []
    prev_n = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        nx = t.cross(ref).normalized() if prev_n is None else (prev_n - t * prev_n.dot(t)).normalized()
        prev_n = nx
        ny = t.cross(nx)
        for k in range(ring):
            a = 2 * math.pi * k / ring
            verts.append(p + (nx * math.cos(a) + ny * math.sin(a)) * radii[i])
    for i in range(n - 1):
        for k in range(ring):
            a0 = i * ring + k
            a1 = i * ring + (k + 1) % ring
            faces.append((a0, a1, a1 + ring, a0 + ring))
    if cap:
        verts.append(P[0])
        verts.append(P[-1])
        c0, c1 = len(verts) - 2, len(verts) - 1
        for k in range(ring):
            faces.append((c0, (k + 1) % ring, k))
            faces.append((c1, (n - 1) * ring + k, (n - 1) * ring + (k + 1) % ring))
    o = mesh_obj(name, verts, faces, m)
    return smooth(o)


def join(objs, name):
    objs = [o for o in objs if o is not None]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    o.name = name
    return o


def displace(o, strength, scale=0.5, kind="CLOUDS", coords="GLOBAL"):
    tex = bpy.data.textures.new("d" + o.name, kind)
    tex.noise_scale = scale
    d = o.modifiers.new("d", "DISPLACE")
    d.texture = tex
    d.strength = strength
    d.texture_coords = coords
    return o


# ------------------------------------------------------------------ materials palette
M = {}


def palette():
    M["skin"] = pmat("skin", (0.34, 0.17, 0.09), (0.40, 0.21, 0.12), rough=0.45, scale=40, bump=0.03, sss=0.25,
                     sss_r=(1.0, 0.35, 0.2))
    M["skin_kid"] = pmat("skin_kid", (0.42, 0.22, 0.12), (0.47, 0.26, 0.15), rough=0.42, scale=40, bump=0.02,
                         sss=0.3)
    M["lip"] = pmat("lip", (0.22, 0.07, 0.05), rough=0.35, bump=0)
    M["eyew"] = pmat("eyew", (0.85, 0.83, 0.8), rough=0.15, bump=0, coat=1.0)
    M["iris"] = pmat("iris", (0.06, 0.025, 0.01), (0.16, 0.07, 0.02), rough=0.05, scale=60, bump=0, coat=1.0)
    M["pupil"] = pmat("pupil", (0.005, 0.005, 0.005), rough=0.05, bump=0, coat=1.0)
    M["hair_grey"] = pmat("hair_grey", (0.42, 0.41, 0.4), (0.62, 0.61, 0.6), rough=0.7, scale=80, bump=0.3)
    M["hair_black"] = pmat("hair_black", (0.012, 0.01, 0.01), (0.04, 0.035, 0.03), rough=0.45, scale=90, bump=0.3)
    M["vest"] = pmat("vest", (0.82, 0.8, 0.74), (0.9, 0.88, 0.83), rough=0.85, scale=120, bump=0.05)
    M["towel"] = pmat("towel", (0.86, 0.84, 0.78), (0.95, 0.93, 0.88), rough=0.85, wave=(60, 2, "Z"), bump=0.1)
    M["lungi"] = pmat("lungi", (0.08, 0.16, 0.34), (0.18, 0.28, 0.48), rough=0.85, wave=(18, 0.5, "Z"), bump=0.05)
    M["shirt_kid"] = pmat("shirt_kid", (0.85, 0.55, 0.05), (0.92, 0.65, 0.12), rough=0.8, scale=60, bump=0.05)
    M["shorts"] = pmat("shorts", (0.1, 0.3, 0.2), (0.15, 0.36, 0.25), rough=0.85, scale=60, bump=0.05)
    M["saree"] = pmat("saree", (0.4, 0.03, 0.07), (0.55, 0.08, 0.1), rough=0.6, scale=40, bump=0.05)
    M["nail"] = pmat("nail", (0.55, 0.38, 0.3), rough=0.3, bump=0)
    # food & plants
    M["husk"] = pmat("husk", (0.4, 0.19, 0.11), (0.5, 0.26, 0.16), rough=0.55, wave=(14, 3.0, "Z"), bump=0.3)
    M["husk_roast"] = pmat("husk_roast", (0.015, 0.01, 0.008), (0.3, 0.13, 0.06), rough=0.75, scale=9, bump=0.5,
                           ramp=(0.4, 0.62))
    M["tega_core"] = pmat("tega_core", (0.9, 0.85, 0.72), (0.98, 0.94, 0.82), rough=0.4, wave=(22, 2.0, "Z"),
                          bump=0.08, sss=0.4, sss_r=(1, 0.9, 0.6))
    M["fruit"] = pmat("fruit", (0.012, 0.007, 0.01), (0.035, 0.018, 0.025), rough=0.42, scale=5, bump=0.05, coat=0.25)
    M["calyx"] = pmat("calyx", (0.25, 0.22, 0.08), (0.45, 0.38, 0.14), rough=0.6, scale=30, bump=0.3)
    M["munja"] = pmat("munja", (0.92, 0.9, 0.82), rough=0.08, trans=0.55, ior=1.35, sss=0.6, sss_r=(1, 1, 0.9),
                      bump=0.02, coat=1.0)
    M["munja_skin"] = pmat("munja_skin", (0.62, 0.55, 0.38), (0.75, 0.68, 0.5), rough=0.4, scale=40, bump=0.1)
    M["fruit_inner"] = pmat("fruit_inner", (0.85, 0.85, 0.75), (0.7, 0.72, 0.55), rough=0.5, scale=20, bump=0.1)
    M["pulp"] = pmat("pulp", (0.85, 0.45, 0.04), (1.0, 0.65, 0.12), rough=0.55, wave=(40, 6, "Z"), bump=0.4,
                     sss=0.2)
    M["seed"] = pmat("seed", (0.22, 0.09, 0.02), (0.75, 0.45, 0.12), rough=0.8, scale=18, bump=1.2, detail=12, stretch=(6, 6, 0.6), ramp=(0.3, 0.75))
    M["soil_top"] = pmat("soil_top", (0.16, 0.08, 0.04), (0.28, 0.15, 0.08), rough=0.95, scale=30, bump=0.6)
    M["soil_moist"] = pmat("soil_moist", (0.05, 0.028, 0.016), (0.13, 0.07, 0.04), rough=0.55, scale=60, bump=0.8, detail=10)
    M["soil_deep"] = pmat("soil_deep", (0.14, 0.075, 0.04), (0.3, 0.17, 0.09), rough=0.95, scale=60, bump=0.8, detail=10)
    M["sand"] = pmat("sand", (0.5, 0.36, 0.22), (0.62, 0.47, 0.3), rough=0.95, scale=50, bump=0.4)
    M["grass"] = pmat("grass", (0.12, 0.3, 0.05), (0.3, 0.48, 0.1), rough=0.6, scale=20, bump=0.1, sss=0.1)
    M["palm_leaf"] = pmat("palm_leaf", (0.12, 0.28, 0.06), (0.32, 0.45, 0.12), rough=0.5, wave=(30, 1, "X"),
                          bump=0.2, sss=0.15)
    M["palm_leaf_dry"] = pmat("palm_leaf_dry", (0.42, 0.33, 0.15), (0.55, 0.45, 0.25), rough=0.7, wave=(30, 1, "X"),
                              bump=0.2)
    M["trunk"] = pmat("trunk", (0.1, 0.085, 0.07), (0.22, 0.19, 0.15), rough=0.9, scale=14, bump=0.8, detail=8)
    M["sheath"] = pmat("sheath", (0.78, 0.62, 0.42), (0.9, 0.78, 0.6), rough=0.45, wave=(18, 2, "Z"), bump=0.15,
                       sss=0.35, sss_r=(1, 0.7, 0.4))
    M["root"] = pmat("root", (0.55, 0.4, 0.25), (0.72, 0.58, 0.4), rough=0.6, scale=30, bump=0.2)
    M["wood"] = pmat("wood", (0.2, 0.1, 0.045), (0.27, 0.145, 0.07), rough=0.5, scale=3, bump=0.05, detail=12)
    M["clay"] = pmat("clay", (0.45, 0.17, 0.07), (0.58, 0.25, 0.1), rough=0.75, scale=25, bump=0.2)
    M["brass"] = pmat("brass", (0.75, 0.5, 0.15), (0.85, 0.62, 0.25), rough=0.25, scale=20, bump=0.02, metal=1.0)
    M["iron"] = pmat("iron", (0.12, 0.11, 0.1), (0.25, 0.22, 0.2), rough=0.5, scale=30, bump=0.2, metal=0.8)
    M["stone"] = pmat("stone", (0.25, 0.23, 0.21), (0.4, 0.37, 0.33), rough=0.85, scale=6, bump=0.5)
    M["water"] = pmat("water", (0.75, 0.85, 0.85), rough=0.05, trans=1.0, ior=1.2, bump=0)
    M["leafplate"] = pmat("leafplate", (0.15, 0.32, 0.06), (0.28, 0.45, 0.12), rough=0.35, wave=(25, 1, "X"),
                          bump=0.1, sss=0.1)
    M["ember"] = ember_mat()
    M["ash"] = pmat("ash", (0.08, 0.075, 0.07), (0.22, 0.21, 0.2), rough=0.95, scale=50, bump=0.4)
    return M


# ------------------------------------------------------------------ props
def tega(loc, length=0.3, r=0.017, rot=(0, 0, 0), state="raw", bend=0.25, seed=0, name="tega"):
    """palmyra tuber: spindle, thick near the top, pointed at the bottom, slightly curved.
    state: raw (pink-brown husk) | roast (charred) | peeled (white core) | half (cut, showing core)"""
    r_ = RNG(seed)
    n = 26
    path, rad = [], []
    for i in range(n):
        u = i / (n - 1)
        z = -u * length
        x = bend * length * 0.35 * (u ** 2) + r_.uniform(-0.0006, 0.0006)
        path.append((x, 0, z))
        prof = (min(1.0, u / 0.08) ** 0.5) * (1 - u) ** 0.7 + 0.03
        rad.append(r * max(0.08, prof) * (0.95 + 0.08 * math.sin(u * 23 + seed)))
    rad[0] *= 0.7
    rad[-1] = r * 0.05
    m = {"raw": M["husk"], "roast": M["husk_roast"], "peeled": M["tega_core"], "half": M["tega_core"]}[state]
    o = tube(path, rad, m, ring=24, name=name)
    subsurf(o, 1)
    if state == "half":
        # flat cut face: squash in Y so it reads as a split tuber lying on the plate
        o.scale = (1, 0.55, 1)
    o.location = loc
    o.rotation_euler = rot
    return o


def palm_fruit(loc, r=0.07, m=None, cap=True, rot=(0, 0, 0)):
    o = blob(loc, r, r, r * 0.93, m or M["fruit"], 48, rot)
    parts = [o]
    if cap:
        top = Vector(loc) + Vector((0, 0, r * 0.88))
        c = blob(top, r * 0.42, r * 0.42, r * 0.14, M["calyx"], 24)
        parts.append(c)
        for k in range(4):  # four sepals
            a = k * math.pi / 2 + 0.3
            s = blob(top + Vector((math.cos(a) * r * 0.32, math.sin(a) * r * 0.32, -r * 0.05)), r * 0.24, r * 0.13,
                     r * 0.05, M["calyx"], 16, (0, 0.35, a))
            parts.append(s)
    return parts


def palm_seed(loc, s=0.05, rot=(0, 0, 0), seed=0, hair=False):
    """ripe tenka: fibrous orange-brown ovoid, slightly flattened, covered in short fibres (particle hair)."""
    o = blob(loc, s * 0.85, s * 0.6, s, M["seed"], 32, rot)
    displace(o, s * 0.04, 0.01 + seed * 0.001)
    if hair:
        if "fibre" not in M:
            M["fibre"] = pmat("fibre", (0.55, 0.3, 0.08), (0.8, 0.55, 0.2), rough=0.6, scale=200, bump=0)
        o.data.materials.append(M["fibre"])
        ps = o.modifiers.new("hair", "PARTICLE_SYSTEM").particle_system
        st = ps.settings
        st.type = "HAIR"
        st.count = 2500
        st.hair_length = s * 0.18
        st.material = 2
        st.use_advanced_hair = True
        st.normal_factor = 0.3
        st.factor_random = 0.25
        st.brownian_factor = 0.0
        st.root_radius = 0.6
        st.tip_radius = 0.2
        st.radius_scale = 0.0008
        st.child_type = "NONE"
        ps.seed = seed
    return o


def munja_fruit_cut(loc, r=0.075, rot_z=0.0):
    """a fresh palmyra fruit with its top sliced off showing three translucent munjalu sockets."""
    x, y, z = loc
    parts = []
    body = blob((x, y, z), r, r, r * 0.8, M["fruit"], 48)
    parts.append(body)
    # cut face disc (pale green-white flesh)
    face = prim("cylinder", (x, y, z + r * 0.55), (r * 0.82, r * 0.82, 0.004), m=M["fruit_inner"], vertices=48,
                radius=1, depth=1)
    smooth(face)
    parts.append(face)
    for k in range(3):
        a = rot_z + k * 2 * math.pi / 3
        c = (x + math.cos(a) * r * 0.4, y + math.sin(a) * r * 0.4, z + r * 0.56)
        sk = blob(c, r * 0.31, r * 0.31, r * 0.08, M["munja_skin"], 32)
        jl = blob((c[0], c[1], c[2] + 0.002), r * 0.27, r * 0.27, r * 0.13, M["munja"], 32)
        parts += [sk, jl]
    return parts


def munja(loc, s=0.03):
    """a single peeled munja: translucent jelly dome."""
    return [blob(loc, s, s, s * 0.78, M["munja"], 40), blob((loc[0], loc[1], loc[2] - s * 0.25), s * 0.98, s * 0.98,
                                                               s * 0.45, M["munja_skin"], 32)]


def fan_leaf(base, direction, size=1.0, m=None, seed=0, droop=0.25):
    """palmyra fan leaf: pleated half-disc on a petiole. returns objects."""
    r_ = RNG(seed)
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    up = side.cross(d).normalized()
    pet_len = 0.9 * size
    tip = Vector(base) + d * pet_len + Vector((0, 0, -droop * 0.3 * size))
    parts = [seg(base, tip, 0.03 * size, 0.02 * size, m or M["palm_leaf"], 8)]
    nseg, nrad = 34, 8
    verts, faces = [], []
    for i in range(nseg + 1):
        a = -1.35 + 2.7 * i / nseg
        pleat = 0.05 * size * (1 if i % 2 else -1)
        for j in range(nrad + 1):
            rr = 1.05 * size * (0.12 + 0.88 * j / nrad)
            dirv = d * math.cos(a) + side * math.sin(a)
            p = tip + dirv * rr + up * (pleat * j / nrad + math.cos(a) * rr * 0.15) + Vector(
                (0, 0, -droop * (rr / size) ** 2 * size))
            verts.append(p)
    for i in range(nseg):
        for j in range(nrad):
            a0 = i * (nrad + 1) + j
            faces.append((a0, a0 + 1, a0 + nrad + 2, a0 + nrad + 1))
    lf = mesh_obj("leaf", verts, faces, m or M["palm_leaf"])
    sol = lf.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.004 * size
    parts.append(smooth(lf))
    return parts


def palm_tree(loc, h=9.0, seed=0, crown=14, leaf_size=1.4, dry=3):
    r_ = RNG(seed)
    x, y, z = loc
    lean = Vector((r_.uniform(-0.04, 0.04), r_.uniform(-0.04, 0.04), 1)).normalized()
    path = [Vector(loc) + lean * h * i / 12 for i in range(13)]
    rad = [0.22 * (1.15 - 0.3 * i / 12) for i in range(13)]
    rad[0] = 0.3
    parts = [tube(path, rad, M["trunk"], 20, "trunk")]
    top = path[-1]
    parts.append(blob(top + Vector((0, 0, 0.2)), 0.3, 0.3, 0.45, M["palm_leaf_dry"], 16))
    for k in range(crown):
        a = k * 2.399 + r_.uniform(-0.2, 0.2)
        el = r_.uniform(-0.3, 0.9)
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        parts += fan_leaf(top + Vector((0, 0, 0.2)), d, leaf_size * r_.uniform(0.8, 1.1),
                          M["palm_leaf"], seed * 50 + k, droop=r_.uniform(0.1, 0.4))
    for k in range(dry):
        a = r_.uniform(0, 6.28)
        d = Vector((math.cos(a), math.sin(a), -1.2))
        parts += fan_leaf(top + Vector((0, 0, -0.2)), d, leaf_size * 0.8, M["palm_leaf_dry"], seed * 70 + k, 0.1)
    return parts


def ember_bed(center, rx=0.35, ry=0.25, n=90, seed=0, hot=1.0):
    r_ = RNG(seed)
    cx, cy, cz = center
    em = ember_mat("emb%d" % seed, hot)
    parts = []
    base = blob((cx, cy, cz - 0.02), rx * 1.2, ry * 1.2, 0.035, M["ash"], 32)
    displace(base, 0.012, 0.05)
    parts.append(base)
    glow = blob((cx, cy, cz - 0.004), rx * 0.95, ry * 0.95, 0.02, emissive("emglow%d" % seed, (0.6, 0.08, 0.01), 0.2 * hot), 32)
    parts.append(glow)
    for i in range(n):
        a = r_.uniform(0, 6.28)
        rr = math.sqrt(r_.uniform(0, 1))
        p = (cx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr, cz + r_.uniform(0, 0.025) * (1 - rr))
        s = r_.uniform(0.014, 0.03)
        o = prim("ico_sphere", p, (s * r_.uniform(1, 1.6), s * r_.uniform(0.8, 1.2), s * 0.7),
                 (r_.uniform(-0.4, 0.4), r_.uniform(-0.4, 0.4), r_.uniform(0, 6.28)),
                 m=em if r_.uniform() < 0.8 else M["ash"], subdivisions=2)
        displace(o, s * 0.35, s * 0.6)
        parts.append(o)
    return parts


def ground(size=40, m=None, z=0.0, disp=0.05, sub=6, scale=1.5):
    o = prim("plane", (0, 0, z), (size, size, 1), m=m or M["soil_top"], size=1)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=2 ** sub)
    bpy.ops.object.mode_set(mode="OBJECT")
    displace(o, disp, scale)
    return o


def grass_tufts(center, radius, n, seed=0, h=0.12, m=None):
    r_ = RNG(seed)
    parts = []
    for i in range(n):
        a = r_.uniform(0, 6.28)
        rr = radius * math.sqrt(r_.uniform())
        bx, by = center[0] + math.cos(a) * rr, center[1] + math.sin(a) * rr
        for k in range(5):
            b = r_.uniform(0, 6.28)
            L = h * r_.uniform(0.6, 1.3)
            tip = (bx + math.cos(b) * L * 0.35, by + math.sin(b) * L * 0.35, center[2] + L)
            parts.append(seg((bx, by, center[2]), tip, 0.004, 0.0005, m or M["grass"], 4))
    if parts:
        return [join(parts, "grass")]
    return []


# ------------------------------------------------------------------ characters
def eye(c, fwd, r, blink=0.0, look=(0, 0), lid_m=None):
    """eyeball facing `fwd` (unit vector). blink 0 open .. 1 shut."""
    c = Vector(c)
    f = Vector(fwd).normalized()
    side = f.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(f).normalized()
    g = (f + side * look[0] + up * look[1]).normalized()
    parts = [blob(c, r, r, r, M["eyew"], 32)]
    parts.append(blob(c + g * r * 0.78, r * 0.52, r * 0.52, r * 0.28, M["iris"], 32,
                      g.to_track_quat("Z", "Y").to_euler()))
    parts.append(blob(c + g * r * 0.93, r * 0.27, r * 0.27, r * 0.12, M["pupil"], 24,
                      g.to_track_quat("Z", "Y").to_euler()))
    # upper lid: skin dome rotated down by blink
    lid = blob(c, r * 1.07, r * 1.07, r * 1.07, lid_m, 32)
    bpy.context.view_layer.objects.active = lid
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(lid.data)
    cut = 0.35 - 1.1 * blink  # keep the upper part of the sphere
    for v in [v for v in bm.verts if v.co.z < cut]:
        bm.verts.remove(v)
    bmesh.update_edit_mesh(lid.data)
    bpy.ops.object.mode_set(mode="OBJECT")
    lid.rotation_euler = (f.to_track_quat("-Y", "Z").to_euler())
    lid.rotation_euler.rotate_axis("X", -0.25)
    parts.append(lid)
    return parts


def character(kind="thatha", loc=(0, 0, 0), rot=0.0, pose=None, blink=0.0, look=(0, 0), smile=0.6, scale=1.0):
    """stylised (big-head, Pixar-like) villager built from smooth primitives.
    kind: thatha (grandfather, towel turban, vest, lungi, moustache) | kid (boy) | ammamma (grandmother, saree)
    pose: dict of joint targets in character space (facing -Y): hand_l, hand_r, elbow_l, elbow_r,
          crouch (0..1), lean (rad), head_tilt (rad)"""
    pose = pose or {}
    kid = kind == "kid"
    fem = kind == "ammamma"
    skin = M["skin_kid"] if kid else M["skin"]
    H = 1.15 if kid else 1.6  # total height
    head_r = 0.16 if kid else 0.145
    crouch = pose.get("crouch", 0.0)
    lean = pose.get("lean", 0.0)
    parts = []
    hip_z = (0.5 if kid else 0.78) * (1 - 0.55 * crouch)
    hip = Vector((0, 0, hip_z))
    R = Matrix.Rotation(lean, 3, "X")

    def T(v):
        return hip + R @ Vector(v)

    torso_len = 0.36 if kid else 0.5
    # legs
    for sx in (-1, 1):
        if crouch > 0.3:
            knee = Vector((sx * 0.13, -0.32 * crouch, hip_z * 0.95 + 0.1))
            foot = Vector((sx * 0.14, -0.05, 0.04))
        else:
            knee = Vector((sx * 0.1, -0.02, hip_z * 0.5))
            foot = Vector((sx * 0.1, -0.02, 0.05))
        hipj = hip + Vector((sx * 0.1, 0, 0))
        leg_r = 0.055 if kid else 0.06
        parts += capsule(hipj, knee, leg_r * 1.1, leg_r * 0.85, skin)
        parts += capsule(knee, foot, leg_r * 0.85, leg_r * 0.6, skin)
        parts.append(blob(foot + Vector((0, -0.05, -0.02)), 0.055, 0.1, 0.035, skin, 20))
    # lower garment
    if fem:
        parts.append(seg(hip + Vector((0, 0, 0.08)), Vector((0, -0.05 * crouch, 0.03 + 0.25 * crouch)),
                         0.18, 0.3 + 0.1 * crouch, M["saree"], 40))
    elif kid:
        parts += capsule(hip + Vector((0, 0, 0.06)), hip + Vector((0, -0.02, -0.08)), 0.15, 0.16, M["shorts"], 32)
    else:
        if crouch > 0.3:
            parts.append(blob(hip + Vector((0, -0.18 * crouch, 0.02)), 0.24, 0.3, 0.14, M["lungi"], 32))
        else:
            parts.append(seg(hip + Vector((0, 0, 0.08)), Vector((0, 0, 0.32)), 0.19, 0.2, M["lungi"], 40))
    # torso (pear-shaped, belly for thatha)
    top_m = M["shirt_kid"] if kid else (M["saree"] if fem else M["vest"])
    ch = T((0, 0, torso_len))
    parts += capsule(T((0, 0, 0.05)), ch, 0.19 if not kid else 0.15, 0.17 if not kid else 0.14, top_m, 40)
    if not kid and not fem:
        parts.append(blob(T((0, -0.06, 0.18)), 0.19, 0.17, 0.17, M["vest"], 32))  # belly
    if fem:
        pl = blob(T((0.05, -0.08, torso_len * 0.6)), 0.17, 0.05, torso_len * 0.55, M["saree"], 24)
        pl.rotation_euler = (lean, 0.45, 0)
        parts.append(pl)
    neck_top = T((0, 0, torso_len + 0.08))
    parts += capsule(ch, neck_top, 0.06, 0.055, skin)
    # head
    tilt = pose.get("head_tilt", 0.0)
    turn = pose.get("head_turn", 0.0)
    HR = Matrix.Rotation(turn, 3, "Z") @ Matrix.Rotation(tilt, 3, "X") @ R
    hc = neck_top + HR @ Vector((0, -0.01, head_r * 0.95))

    def Hd(v):
        return hc + HR @ Vector(v)

    fwd = HR @ Vector((0, -1, 0))
    parts.append(blob(hc, head_r, head_r * 0.98, head_r * 1.08, skin, 48))
    parts.append(blob(Hd((0, -head_r * 0.35, -head_r * 0.5)), head_r * 0.72, head_r * 0.62, head_r * 0.5, skin, 32))
    # ears
    for sx in (-1, 1):
        parts.append(blob(Hd((sx * head_r * 0.98, 0.0, -0.01)), head_r * 0.14, head_r * 0.08, head_r * 0.22, skin, 16))
    # eyes
    er = head_r * (0.25 if kid else 0.21)
    for sx in (-1, 1):
        parts += eye(Hd((sx * head_r * 0.36, -head_r * 0.84, head_r * 0.12)), fwd, er, blink, look, skin)
        # brows
        b = blob(Hd((sx * head_r * 0.38, -head_r * 0.9, head_r * 0.42)), er * 1.05, er * 0.3, er * 0.25,
                 M["hair_grey"] if kind == "thatha" else M["hair_black"], 16)
        b.rotation_euler = (HR.to_euler().x, sx * -0.15 + HR.to_euler().y, HR.to_euler().z)
        parts.append(b)
    # nose
    parts.append(blob(Hd((0, -head_r * 1.0, -head_r * 0.12)), head_r * 0.16, head_r * 0.16, head_r * 0.15, skin, 24))
    # mouth: a smiling torus-ish arc (dark lip line) + moustache for thatha
    mw = head_r * 0.36
    for k in range(9):
        u = (k - 4) / 4
        p = Hd((u * mw, -head_r * 0.92 + abs(u) * 0.01, -head_r * 0.42 + smile * 0.025 * u * u))
        parts.append(blob(p, head_r * 0.06, head_r * 0.04, head_r * 0.03, M["lip"], 12))
    if kind == "thatha":
        for sx in (-1, 1):
            mo = blob(Hd((sx * head_r * 0.2, -head_r * 0.96, -head_r * 0.3)), head_r * 0.24, head_r * 0.08,
                      head_r * 0.08, M["hair_grey"], 20)
            mo.rotation_euler = (HR.to_euler().x, sx * 0.3, HR.to_euler().z)
            parts.append(mo)
        # towel turban (talapaga)
        tb = prim("torus", Hd((0, 0.0, head_r * 0.62)), (1, 1, 0.75), m=M["towel"], major_radius=head_r * 0.95,
                  minor_radius=head_r * 0.28, major_segments=48, minor_segments=16)
        tb.rotation_euler = HR.to_euler()
        tb.rotation_euler.rotate_axis("X", 0.12)
        parts.append(smooth(tb))
        parts.append(blob(Hd((0, 0.02, head_r * 0.82)), head_r * 0.9, head_r * 0.9, head_r * 0.42, M["towel"], 32))
    elif kid:
        parts.append(blob(Hd((0, head_r * 0.1, head_r * 0.35)), head_r * 1.04, head_r * 1.0, head_r * 0.85,
                          M["hair_black"], 40))
        parts.append(blob(Hd((head_r * 0.2, -head_r * 0.6, head_r * 0.72)), head_r * 0.5, head_r * 0.3,
                          head_r * 0.18, M["hair_black"], 24))
    elif fem:
        parts.append(blob(Hd((0, head_r * 0.12, head_r * 0.35)), head_r * 1.04, head_r * 1.0, head_r * 0.82,
                          M["hair_grey"], 40))
        parts.append(blob(Hd((0, head_r * 0.95, -head_r * 0.15)), head_r * 0.38, head_r * 0.3, head_r * 0.36,
                          M["hair_grey"], 24))
        parts.append(blob(Hd((0, -head_r * 0.97, head_r * 0.42)), head_r * 0.07, head_r * 0.03, head_r * 0.07,
                          M["lip"], 12))  # bottu
    # arms
    arm_r = 0.042 if kid else 0.05
    for sx, side in ((-1, "l"), (1, "r")):
        sh = T((sx * (0.17 if kid else 0.22), 0, torso_len - 0.05))
        hand = Vector(pose.get("hand_" + side, (sx * 0.24, -0.02, hip_z - 0.05)))
        if "elbow_" + side in pose:
            el = Vector(pose["elbow_" + side])
        else:
            mid = (sh + hand) / 2
            el = mid + Vector((sx * 0.08, 0.05, 0))
        arm_m = top_m if (kid or fem) else skin
        parts += capsule(sh, el, arm_r * 1.1, arm_r * 0.9, arm_m if kid else skin)
        parts += capsule(el, hand, arm_r * 0.9, arm_r * 0.75, skin)
        parts += hand_mesh(hand, (hand - el).normalized(), sx, arm_r * 1.3, skin, pose.get("grip_" + side, 0.5))
    o = join(parts, kind)
    o.scale = (scale, scale, scale)
    o.location = loc
    o.rotation_euler = (0, 0, rot)
    return o


def hand_mesh(wrist, d, sx, s, skin, grip=0.5):
    """palm + four fingers + thumb; grip 0 open .. 1 fist."""
    wrist = Vector(wrist)
    d = Vector(d).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side = side.normalized() * sx
    nrm = side.cross(d).normalized()
    parts = []
    palm_c = wrist + d * s * 0.9
    parts.append(blob(palm_c, s * 0.85, s * 0.85, s * 0.85, skin, 24))
    for k in range(4):
        off = (k - 1.5) * s * 0.42
        b0 = palm_c + d * s * 0.7 + side * off
        L = s * (0.95 - 0.12 * abs(k - 1.3))
        b1 = b0 + (d * math.cos(grip * 1.4) - nrm * math.sin(grip * 1.4)) * L
        b2 = b1 + (d * math.cos(grip * 2.6) - nrm * math.sin(grip * 2.6)) * L * 0.75
        parts += capsule(b0, b1, s * 0.2, s * 0.18, skin, 12)
        parts += capsule(b1, b2, s * 0.18, s * 0.15, skin, 12)
    t0 = palm_c - side * s * 0.6 + d * s * 0.1
    t1 = t0 + (d * 0.6 - side * 0.5 - nrm * 0.4 * grip).normalized() * s * 0.85
    parts += capsule(t0, t1, s * 0.24, s * 0.18, skin, 12)
    return parts


# ------------------------------------------------------------------ metaball characters (smooth, organic)
class MB:
    """one metaball family = one smooth surface with one material."""
    _n = 0

    def __init__(self, m, res=0.006, thresh=0.1):
        MB._n += 1
        self.mb = bpy.data.metaballs.new("mb%d" % MB._n)
        self.mb.resolution = res * 2
        self.mb.render_resolution = res
        self.mb.threshold = thresh
        self.k = 1.0 / math.sqrt(1 - math.sqrt(thresh))  # radius so that visible size == given radius
        self.obj = link(bpy.data.objects.new("mbo%d" % MB._n, self.mb))
        self.obj.data.materials.append(m)

    def ball(self, c, r, stiff=2.0):
        e = self.mb.elements.new()
        e.type = "BALL"
        e.co = c
        e.radius = r * self.k
        e.stiffness = stiff
        return e

    def ell(self, c, sx, sy, sz, rot=(0, 0, 0), stiff=2.0):
        e = self.mb.elements.new()
        e.type = "ELLIPSOID"
        e.co = c
        r = min(sx, sy, sz)
        e.radius = r * self.k
        e.size_x, e.size_y, e.size_z = sx / r, sy / r, sz / r
        from mathutils import Euler
        e.rotation = Euler(rot).to_quaternion()
        e.stiffness = stiff
        return e

    def cap(self, a, b, r, stiff=2.0, r2=None):
        """capsule from a to b; optional taper by chaining balls."""
        a, b = Vector(a), Vector(b)
        if r2 is not None and abs(r2 - r) > 1e-4:
            n = max(2, int((b - a).length / (min(r, r2) * 0.8)))
            for i in range(n + 1):
                u = i / n
                self.ball(a.lerp(b, u), r + (r2 - r) * u, stiff)
            return
        e = self.mb.elements.new()
        e.type = "CAPSULE"
        e.co = (a + b) / 2
        e.radius = r * self.k
        e.size_x = max((b - a).length / 2, 1e-4) / (r * self.k) * self.k if False else max((b - a).length / 2, 1e-4)
        e.rotation = (b - a).to_track_quat("X", "Z")
        e.stiffness = stiff
        return e


def mb_character(kind="thatha", loc=(0, 0, 0), rot=0.0, pose=None, blink=0.0, look=(0, 0), smile=0.6, scale=1.0):
    """organic stylised villager. kind: thatha | kid | ammamma.
    pose keys (character space, facing -Y, metres): crouch 0..1, lean, head_tilt, head_turn,
    hand_l/hand_r, elbow_l/elbow_r, grip_l/grip_r, knee_l/knee_r, foot_l/foot_r"""
    pose = pose or {}
    kid = kind == "kid"
    fem = kind == "ammamma"
    skin_m = M["skin_kid"] if kid else M["skin"]
    sk = MB(skin_m)
    top_m = M["shirt_kid"] if kid else (M["saree"] if fem else M["vest"])
    top = MB(top_m, thresh=0.12)
    low_m = M["shorts"] if kid else (M["saree"] if fem else M["lungi"])
    low = MB(low_m, thresh=0.12) if not fem else top
    extra = []
    hr = 0.15 if kid else 0.135          # head radius
    crouch = pose.get("crouch", 0.0)
    lean = pose.get("lean", 0.0)
    leg_len = 0.42 if kid else 0.72
    hip_z = leg_len * (1 - 0.62 * crouch) + 0.04
    hip = Vector((0, 0, hip_z))
    R = Matrix.Rotation(lean, 3, "X")

    def T(v):
        return hip + R @ Vector(v)

    tl = 0.32 if kid else 0.46            # torso length
    tw = 0.13 if kid else 0.17            # torso half-width
    # ---- legs
    for sx, sd in ((-1, "l"), (1, "r")):
        hj = hip + Vector((sx * tw * 0.55, 0, 0))
        if crouch > 0.3:
            kn = Vector(pose.get("knee_" + sd, (sx * tw * 0.9, -leg_len * 0.48, hip_z + 0.1)))
            ft = Vector(pose.get("foot_" + sd, (sx * tw * 0.75, -0.06, 0.04)))
        else:
            kn = Vector(pose.get("knee_" + sd, (sx * tw * 0.5, -0.01, leg_len * 0.52)))
            ft = Vector(pose.get("foot_" + sd, (sx * tw * 0.5, 0.0, 0.045)))
        lr = 0.05 if kid else 0.058
        sk.cap(hj, kn, lr * 1.15, r2=lr * 0.9)
        sk.cap(kn, ft, lr * 0.9, r2=lr * 0.62)
        sk.ell(ft + Vector((0, -0.05, -0.015)), 0.05, 0.1, 0.03, stiff=3)
        if kid:
            low.cap(hj, hj.lerp(kn, 0.45), lr * 1.45)
    # ---- lower garment
    if fem:
        top.cap(hip + Vector((0, 0, 0.1)), Vector((0, -0.08 * crouch, 0.08 + 0.2 * crouch)), 0.2, r2=0.3)
    elif not kid:
        if crouch > 0.3:
            for sx in (-1, 1):
                kn = Vector(pose.get("knee_" + ("l" if sx < 0 else "r"), (sx * tw * 0.9, -leg_len * 0.48, hip_z + 0.1)))
                low.cap(hip + Vector((sx * tw * 0.5, 0, 0)), kn, 0.075)
            low.ell(hip + Vector((0, -0.03, -0.02)), tw * 1.1, 0.13, 0.1)
        else:
            low.cap(hip + Vector((0, 0, 0.06)), Vector((0, 0, 0.3)), 0.18, r2=0.2)
    else:
        low.ell(hip + Vector((0, 0, 0.03)), tw * 1.15, 0.13, 0.1)
    # ---- torso
    top.ell(T((0, 0, tl * 0.32)), tw * 1.05, tw * 0.82, tl * 0.38)
    top.ell(T((0, 0.0, tl * 0.75)), tw * 1.12, tw * 0.75, tl * 0.28)
    if not kid and not fem:
        top.ell(T((0, -0.04, tl * 0.3)), tw * 1.0, tw * 0.95, tl * 0.3)  # belly
    if fem:
        extra.append(blob(T((0.05, -tw * 0.72, tl * 0.55)), tw * 0.9, 0.03, tl * 0.5, M["saree"], 24, (lean, 0.45, 0)))
    nb = T((0, 0, tl + 0.02))
    nt = T((0, 0.0, tl + 0.1))
    sk.cap(nb, nt, 0.055 if not kid else 0.045)
    # ---- head
    tilt, turn = pose.get("head_tilt", 0.0), pose.get("head_turn", 0.0)
    HR = Matrix.Rotation(turn, 3, "Z") @ Matrix.Rotation(tilt, 3, "X") @ R
    hc = nt + HR @ Vector((0, -0.01, hr * 0.9))

    def Hd(v):
        return hc + HR @ Vector(v)

    he = HR.to_euler()
    fwd = HR @ Vector((0, -1, 0))
    sk.ell(hc, hr, hr * 0.97, hr * 1.06, tuple(he))
    sk.ell(Hd((0, -hr * 0.28, -hr * 0.45)), hr * 0.74, hr * 0.66, hr * 0.55, tuple(he))  # cheeks/jaw
    sk.ball(Hd((0, -hr * 0.98, -hr * 0.1)), hr * 0.17, stiff=4)  # nose
    for sx in (-1, 1):
        sk.ell(Hd((sx * hr * 0.98, 0.02, -0.0)), hr * 0.1, hr * 0.15, hr * 0.22, tuple(he), stiff=4)  # ears
        sk.ball(Hd((sx * hr * 0.45, -hr * 0.82, -hr * 0.3)), hr * 0.2, stiff=3)  # cheeks
    er = hr * (0.24 if kid else 0.2)
    for sx in (-1, 1):
        extra += eye(Hd((sx * hr * 0.36, -hr * 0.8, hr * 0.12)), fwd, er, blink, look, skin_m)
        b = blob(Hd((sx * hr * 0.37, -hr * 0.92, hr * 0.4 + (0.01 if kid else 0))), er * 1.1, er * 0.32, er * 0.25,
                 M["hair_grey"] if kind != "kid" else M["hair_black"], 16)
        b.rotation_euler = (he.x, he.y - sx * 0.18, he.z)
        extra.append(b)
    # mouth: smile line
    mw = hr * 0.34
    for k in range(11):
        u = (k - 5) / 5
        p = Hd((u * mw, -hr * 0.9 - (1 - abs(u)) * 0.004, -hr * 0.47 + smile * 0.03 * u * u))
        extra.append(blob(p, hr * 0.05, hr * 0.035, hr * 0.028, M["lip"], 12))
    if kind == "thatha":
        mo = MB(M["hair_grey"], thresh=0.1)
        for sx in (-1, 1):
            mo.cap(Hd((sx * hr * 0.05, -hr * 0.97, -hr * 0.28)), Hd((sx * hr * 0.33, -hr * 0.86, -hr * 0.38)),
                   hr * 0.075, r2=hr * 0.04, stiff=3)
        # talapaga (towel turban) - wrapped rolls
        tb = MB(M["towel"], thresh=0.12)
        tb.mb.threshold = 0.3
        tb.k = 1.0 / math.sqrt(1 - math.sqrt(0.3))
        for k in range(28):
            a = k / 28 * 2 * math.pi
            tb.ball(Hd((math.cos(a) * hr * 0.92, math.sin(a) * hr * 0.9, hr * 0.52 + 0.012 * math.sin(a * 3))),
                    hr * 0.27)
        tb.ell(Hd((0, 0.01, hr * 0.78)), hr * 0.85, hr * 0.85, hr * 0.38, tuple(he))
        tb.ball(Hd((hr * 0.7, 0.4 * hr, hr * 0.75)), hr * 0.22)  # knot
        hb = MB(M["hair_grey"], thresh=0.12)
        hb.ell(Hd((0, hr * 0.25, -hr * 0.05)), hr * 0.95, hr * 0.8, hr * 0.5, tuple(he))
    elif kid:
        hb = MB(M["hair_black"], thresh=0.12)
        hb.ell(Hd((0, hr * 0.12, hr * 0.32)), hr * 1.04, hr * 1.0, hr * 0.82, tuple(he))
        hb.ell(Hd((hr * 0.25, -hr * 0.6, hr * 0.68)), hr * 0.55, hr * 0.3, hr * 0.2, tuple(he))
        hb.ell(Hd((-hr * 0.3, -hr * 0.62, hr * 0.62)), hr * 0.45, hr * 0.28, hr * 0.18, tuple(he))
    elif fem:
        hb = MB(M["hair_grey"], thresh=0.12)
        hb.ell(Hd((0, hr * 0.14, hr * 0.33)), hr * 1.04, hr * 1.0, hr * 0.8, tuple(he))
        hb.ball(Hd((0, hr * 0.98, -hr * 0.12)), hr * 0.36)
        extra.append(blob(Hd((0, -hr * 0.97, hr * 0.4)), hr * 0.06, hr * 0.03, hr * 0.06, M["lip"], 12))
    # ---- arms + hands
    ar = 0.04 if kid else 0.048
    for sx, sd in ((-1, "l"), (1, "r")):
        sh = T((sx * tw * 1.05, 0, tl * 0.85))
        hand = Vector(pose.get("hand_" + sd, (sx * (tw + 0.08), -0.02, hip_z - 0.02)))
        el = Vector(pose["elbow_" + sd]) if "elbow_" + sd in pose else (sh + hand) / 2 + Vector((sx * 0.06, 0.05, 0))
        if kid or fem:
            top.cap(sh, sh.lerp(el, 0.55), ar * 1.35)
        sk.cap(sh, el, ar * 1.1, r2=ar * 0.9)
        sk.cap(el, hand, ar * 0.9, r2=ar * 0.7)
        mb_hand(sk, hand, (hand - el).normalized(), sx, ar * 1.05, pose.get("grip_" + sd, 0.4))
        if fem:
            extra.append(prim("torus", hand - (hand - el).normalized() * 0.02, (1, 1, 1),
                              tuple((hand - el).to_track_quat("Z", "Y").to_euler()), m=M["brass"],
                              major_radius=ar * 0.95, minor_radius=ar * 0.18))
    # ---- assemble: parent everything to an empty so loc/rot/scale apply to all
    root = link(bpy.data.objects.new(kind + "_root", None))
    objs = [sk.obj, top.obj, low.obj] + extra
    for v in ("mo", "tb", "hb"):
        if v in dir():
            pass
    for o in list(objs) + [x.obj for x in _mb_extra(locals())]:
        if o.parent is None and o is not root:
            o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, rot)
    root.scale = (scale,) * 3
    return root


def _mb_extra(ns):
    return [ns[k] for k in ("mo", "tb", "hb") if k in ns]


def mb_hand(sk, wrist, d, sx, s, grip=0.4):
    wrist = Vector(wrist)
    d = Vector(d).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side = side.normalized() * sx
    nrm = side.cross(d).normalized()
    pc = wrist + d * s * 0.9
    sk.ell(pc, s * 0.95, s * 0.95, s * 0.95, stiff=3)
    for k in range(4):
        off = (k - 1.5) * s * 0.45
        b0 = pc + d * s * 0.75 + side * off
        L = s * (1.0 - 0.15 * abs(k - 1.3))
        b1 = b0 + (d * math.cos(grip * 1.3) - nrm * math.sin(grip * 1.3)) * L
        b2 = b1 + (d * math.cos(grip * 2.5) - nrm * math.sin(grip * 2.5)) * L * 0.7
        sk.cap(b0, b1, s * 0.2, stiff=6)
        sk.cap(b1, b2, s * 0.17, stiff=6)
    t0 = pc - side * s * 0.7
    t1 = t0 + (d * 0.55 - side * 0.55 - nrm * 0.45 * grip).normalized() * s * 0.9
    sk.cap(t0, t1, s * 0.24, stiff=5)
