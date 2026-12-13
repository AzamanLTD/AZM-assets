"""Generate the three small procedural proof models as .blend files in blender/models/.

  blender -b --factory-startup -P blender/make_proof_models.py

pouch.blend  stitched leather pouch-like rounded box with flap, clasp and a "leather_livery" material
seal.blend   round embossed seal disc: raised ring, stepped rim blocks, an abstract original mark
table.blend  low wooden table

All shapes are original. The seal mark is a stepped diamond with a bar through it; it is not a copy of
any Adinkra symbol (the finished Azaman emblem is drawn separately and reviewed by a Ghanaian designer).
Units: 1 unit = 1 metre-ish, objects sit on z = 0 and are centred on x/y.
"""
import math
import os

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "models")


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def material(name, colour, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    pb = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    pb.inputs["Base Color"].default_value = colour
    pb.inputs["Roughness"].default_value = rough
    pb.inputs["Metallic"].default_value = metal
    m.diffuse_color = colour
    return m


def finish(obj, mat, bevel=0.0, subsurf=0):
    """Assign material, bevel/subsurf (applied), smooth shading."""
    obj.data.materials.append(mat)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    if bevel:
        md = obj.modifiers.new("Bevel", "BEVEL")
        md.width = bevel
        md.segments = 4
        md.limit_method = "ANGLE"
        bpy.ops.object.modifier_apply(modifier=md.name)
    if subsurf:
        md = obj.modifiers.new("Sub", "SUBSURF")
        md.levels = subsurf
        bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.ops.object.shade_smooth()
    obj.select_set(False)
    return obj


def box(name, size, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    return o


def cylinder(name, radius, depth, loc=(0, 0, 0), rot=(0, 0, 0), verts=48, radius2=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=radius,
                          radius2=radius if radius2 is None else radius2, depth=depth)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    return o


def torus(name, major, minor, loc=(0, 0, 0), major_seg=64, minor_seg=12):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for i in range(major_seg):
        a = 2 * math.pi * i / major_seg
        ring = []
        for j in range(minor_seg):
            b = 2 * math.pi * j / minor_seg
            r = major + minor * math.cos(b)
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), minor * math.sin(b))))
        rings.append(ring)
    for i in range(major_seg):
        for j in range(minor_seg):
            bm.faces.new((rings[i][j], rings[(i + 1) % major_seg][j],
                          rings[(i + 1) % major_seg][(j + 1) % minor_seg], rings[i][(j + 1) % minor_seg]))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    res = bpy.context.view_layer.objects.active
    res.name = name
    res.data.name = name
    res.select_set(False)
    return res


def save(name):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print("AZ_MODEL", path)


# ------------------------------------------------------------------ pouch

def make_pouch():
    reset()
    leather = material("leather_livery", (0.30, 0.13, 0.055, 1), rough=0.55)
    thread = material("thread", (0.86, 0.78, 0.60, 1), rough=0.8)
    brass = material("brass", (0.80, 0.58, 0.20, 1), rough=0.28, metal=1.0)
    W, D, H = 1.0, 0.36, 0.70

    body = finish(box("body", (W, D, H), (0, 0, H / 2)), leather, bevel=0.07, subsurf=1)
    # flap: slightly wider slab over the upper front, angled a touch
    flap = box("flap", (W * 1.02, 0.06, 0.34), (0, -D / 2 - 0.005, H - 0.17), (math.radians(-4), 0, 0))
    finish(flap, leather, bevel=0.05, subsurf=1)
    # clasp
    clasp = cylinder("clasp", 0.06, 0.035, (0, -D / 2 - 0.05, H - 0.34), (math.radians(90), 0, 0), verts=32)
    finish(clasp, brass, bevel=0.008)
    # stitches: capsules around the front panel border, just proud of the surface
    stitches = []
    inset_x, inset_z = W / 2 - 0.1, H / 2 - 0.1
    path = []
    n = 26
    for i in range(n):
        path.append((-inset_x + 2 * inset_x * i / n, -inset_z, 0))
    for i in range(n // 2):
        path.append((inset_x, -inset_z + 2 * inset_z * i / (n // 2), math.pi / 2))
    for i in range(n):
        path.append((inset_x - 2 * inset_x * i / n, inset_z, 0))
    for i in range(n // 2):
        path.append((-inset_x, inset_z - 2 * inset_z * i / (n // 2), math.pi / 2))
    for k, (x, z, rz) in enumerate(path):
        # skip stitches hidden under the flap
        zz = H / 2 + z
        if zz > H - 0.37:
            continue
        s = box(f"st{k}", (0.05, 0.014, 0.012), (x, -D / 2 - 0.004 - 0.04 * (1 - (abs(x) / (W / 2)) ** 6), zz),
                (0, rz, 0))
        stitches.append(s)
    # Keep stitches simple and flush: place on the bevelled front plane.
    for s in stitches:
        s.location.y = -D / 2 - 0.006
        finish(s, thread, bevel=0.004)
    join([body] + [flap, clasp] + stitches, "pouch")
    save("pouch")


# ------------------------------------------------------------------ seal

def make_seal():
    reset()
    gold = material("seal_gold", (0.78, 0.55, 0.16, 1), rough=0.32, metal=1.0)
    ring_mat = gold
    parts = []
    disc = cylinder("disc", 0.5, 0.08, (0, 0, 0.04), verts=96)
    parts.append(finish(disc, gold, bevel=0.018))
    rim = torus("rim", 0.455, 0.022, (0, 0, 0.08))
    parts.append(finish(rim, gold))
    ring = torus("ring", 0.30, 0.016, (0, 0, 0.082))
    parts.append(finish(ring, gold))
    # stepped rim blocks (kente-inspired rhythm): alternating tall/short blocks between rim and ring
    for i in range(24):
        a = 2 * math.pi * i / 24
        tall = i % 2 == 0
        b = box(f"blk{i}", (0.07, 0.034, 0.02 if tall else 0.012),
                (0.375 * math.cos(a), 0.375 * math.sin(a), 0.088 + (0.01 if tall else 0.006)), (0, 0, a))
        parts.append(finish(b, gold, bevel=0.004))
    # central mark: three nested stepped diamonds rising in height, and a bar through them
    for k, (s, h) in enumerate([(0.34, 0.016), (0.24, 0.032), (0.14, 0.048)]):
        d = box(f"dia{k}", (s, s, h), (0, 0, 0.082 + h / 2), (0, 0, math.radians(45)))
        parts.append(finish(d, gold, bevel=0.008))
    bar = box("bar", (0.44, 0.045, 0.028), (0, 0, 0.082 + 0.048 + 0.012))
    parts.append(finish(bar, gold, bevel=0.01))
    for sgn in (-1, 1):
        dot = cylinder(f"dot{sgn}", 0.03, 0.04, (sgn * 0.19, 0, 0.082 + 0.014), verts=24)
        parts.append(finish(dot, gold, bevel=0.008))
    seal = join(parts, "seal")
    # stand the disc upright, face toward -Y (the camera side), resting on z = 0
    seal.rotation_euler = (math.radians(90), 0, 0)
    seal.location = (0, 0, 0.5)
    bpy.context.view_layer.objects.active = seal
    seal.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    save("seal")


# ------------------------------------------------------------------ table

def make_table():
    reset()
    wood = material("wood", (0.55, 0.36, 0.20, 1), rough=0.5)
    dark = material("wood_dark", (0.36, 0.22, 0.12, 1), rough=0.5)
    parts = []
    top = box("top", (1.2, 0.7, 0.05), (0, 0, 0.375))
    parts.append(finish(top, wood, bevel=0.012))
    shelf = box("shelf", (1.0, 0.5, 0.025), (0, 0, 0.12))
    parts.append(finish(shelf, dark, bevel=0.006))
    for sx in (-1, 1):
        for sy in (-1, 1):
            leg = cylinder(f"leg{sx}{sy}", 0.03, 0.35, (sx * 0.52, sy * 0.28, 0.175), radius2=0.022, verts=24)
            parts.append(finish(leg, dark, bevel=0.003))
    join(parts, "table")
    save("table")


if __name__ == "__main__":
    make_pouch()
    make_seal()
    make_table()
