"""Build the original low-poly Nissan Urvan (E26, wide and long body, high roof) for the Ride seat picker.

  blender -b -P blender/ride/build_urvan.py

Writes blender/ride/van_urvan.blend. Every shape is made here from primitives; no outside mesh, texture or
badge is used. The size is Nissan's published specification for the wide, long, high-roof minibus:
5320 x 1880 x 2285 mm, wheelbase 2940 mm, ground clearance 195 mm, 16 seats. The remaining proportions (rake
of the windscreen, window line, lamps, V-shaped grille frame, sliding door rail) were judged by eye.

Model axes match the other vehicles: metres, the nose points to -y, the vehicle's left is +x, ground at z 0.
The wheels stand 3 cm proud of the body, as on the other vehicles, because the body has no cut-out arches.
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

LENGTH, WIDTH, HEIGHT, WHEELBASE = 5.320, 1.880, 2.285, 2.940
HL, HW = LENGTH / 2 - 0.012, WIDTH / 2  # the trim on both ends fills the last 12 mm
FRONT_AXLE = -1.56
TYRE_R = 0.345
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "van_urvan.blend")

# Side profile, nose at -y, from the front sill over the roof to the rear sill.
PROFILE = [
    (-2.60, 0.30), (-HL, 0.42), (-HL, 0.74), (-2.60, 1.02), (-2.47, 1.19), (-2.20, 1.29),
    (-1.62, 1.88), (-1.30, 2.10), (-0.90, 2.225), (-0.35, HEIGHT), (2.30, HEIGHT), (2.52, 2.16),
    (2.60, 1.30), (HL, 0.74), (HL, 0.42), (2.58, 0.30),
]


def material(name, rgb, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    return m


def add(name, bm, mat, bevel=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, 3, "ANGLE"
    return o


def prism(name, points, normal, depth, mat, bevel=0.0):
    """A flat polygon given in space, thickened outwards along its normal."""
    n = Vector(normal).normalized() * depth
    bm = bmesh.new()
    a = [bm.verts.new(Vector(p)) for p in points]
    b = [bm.verts.new(Vector(p) + n) for p in points]
    bm.faces.new(a)
    bm.faces.new(b)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return add(name, bm, mat, bevel)


def slab(name, y0, y1, z0, z1, side, mat, depth=0.008):
    x = side * HW
    return prism(name, [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (side, 0, 0), depth, mat)


def cylinder(name, radius, width, x, y, mat):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=radius, radius2=radius, depth=width)
    for v in bm.verts:
        v.co = Vector((v.co.z + x, v.co.x + y, v.co.y + TYRE_R))
    return add(name, bm, mat)


def body(mat):
    bm = bmesh.new()
    left = [bm.verts.new((-HW, y, z)) for y, z in PROFILE]
    right = [bm.verts.new((HW, y, z)) for y, z in PROFILE]
    bm.faces.new(left)
    bm.faces.new(right)
    for i in range(len(PROFILE)):
        j = (i + 1) % len(PROFILE)
        bm.faces.new((left[i], left[j], right[j], right[i]))
    # Shape it with flat cuts, so every panel stays flat: nose corners, tail corners, the high roof's lean-in.
    for s in (-1, 1):
        for co, no in (
            ((s * HW, -2.34, 0), (s * 0.32, -0.21, 0)),
            ((s * HW, 2.54, 0), (s * 0.12, 0.10, 0)),
            ((s * HW, 0, 1.93), (s * 0.355, 0, 0.15)),
        ):
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_outer=True)
            bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    return add("urvan_body", bm, mat, 0.03)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    paint = material("body_paint", (0.80, 0.82, 0.84), 0.35)
    glass = material("glass", (0.02, 0.03, 0.04), 0.12)
    trim = material("trim_black", (0.015, 0.016, 0.018), 0.6)
    chrome = material("chrome", (0.72, 0.74, 0.77), 0.25, 0.8)
    lamp = material("lamp", (0.42, 0.50, 0.58), 0.15)
    tail = material("tail", (0.55, 0.02, 0.02), 0.3)
    seam = material("seam", (0.12, 0.13, 0.14), 0.8)
    tyre = material("tyre", (0.012, 0.012, 0.013), 0.9)
    rim = material("rim", (0.55, 0.57, 0.60), 0.35, 0.6)
    body(paint)

    # Windscreen: on the raked panel between the bonnet and the roof.
    lo, hi = Vector((0, -2.20, 1.29)), Vector((0, -1.62, 1.88))
    along = hi - lo
    n = Vector((0, -along.z, along.y))
    a, b = lo + along * 0.07, lo + along * 0.95
    prism("urvan_windscreen", [(-0.86, a.y, a.z), (0.86, a.y, a.z), (0.79, b.y, b.z), (-0.79, b.y, b.z)], n, 0.008, glass)

    # Front, on the sloping panel above the bumper: dark grille with the V-shaped frame, blank where the badge goes.
    p0, p1 = Vector((0, -HL, 0.74)), Vector((0, -2.60, 1.02))
    fn = Vector((0, -(p1.z - p0.z), p1.y - p0.y))

    def front(x, t):
        q = p0 + (p1 - p0) * t
        return (x, q.y, q.z)

    prism("urvan_grille", [front(-0.60, 0.95), front(0.60, 0.95), front(0.44, 0.02), front(-0.44, 0.02)], fn, 0.005, trim)
    for s in (-1, 1):
        prism(f"urvan_grille_v{s}", [front(s * 0.47, 0.95), front(s * 0.38, 0.95), front(s * 0.26, 0.02), front(s * 0.37, 0.02)], fn, 0.012, chrome)
    prism("urvan_grille_v_base", [front(-0.37, 0.14), front(0.37, 0.14), front(0.33, 0.0), front(-0.33, 0.0)], fn, 0.012, chrome)

    for s in (-1, 1):
        # Large lamps that wrap round the nose corner: one plate on the front, one on the corner cut.
        prism(f"urvan_head{s}", [front(s * 0.62, 0.9), front(s * 0.665, 0.9), front(s * 0.63, 0.1), front(s * 0.50, 0.1)], fn, 0.014, lamp)

        def corner(t, z, s=s):
            return (s * (HW - 0.21 * t), -2.34 - 0.32 * t, z)

        prism(f"urvan_head_side{s}", [corner(0.12, 1.02), corner(0.80, 1.00), corner(0.95, 0.78), corner(0.30, 0.80)], (s * 0.32, -0.21, 0), 0.012, lamp)
        prism(f"urvan_fogpod{s}", [corner(0.45, 0.66), corner(0.98, 0.66), corner(0.98, 0.42), corner(0.55, 0.40)], (s * 0.32, -0.21, 0), 0.012, trim)

        # Side glass: cab window dipping towards the mirror, then one long band with a cut lower front corner.
        x = s * HW
        out = (s, 0, 0)
        prism(f"urvan_cabwin{s}", [(x, -1.98, 1.31), (x, -1.04, 1.35), (x, -1.04, 1.84), (x, -1.45, 1.86)], out, 0.008, glass)
        prism(f"urvan_win1{s}", [(x, -0.72, 1.30), (x, 0.42, 1.27), (x, 0.42, 1.85), (x, -0.86, 1.85), (x, -0.84, 1.48)], out, 0.008, glass)
        prism(f"urvan_win2{s}", [(x, 0.48, 1.27), (x, 1.40, 1.27), (x, 1.40, 1.85), (x, 0.48, 1.85)], out, 0.008, glass)
        prism(f"urvan_win3{s}", [(x, 1.46, 1.27), (x, 2.40, 1.29), (x, 2.40, 1.84), (x, 1.46, 1.85)], out, 0.008, glass)
        slab(f"urvan_seam_cab{s}", -0.965, -0.955, 0.40, 1.92, s, seam)

        prism(f"urvan_mirror{s}", [(s * 1.00, -2.06, 1.30), (s * 1.14, -2.06, 1.30), (s * 1.14, -2.06, 1.58), (s * 1.00, -2.06, 1.58)], (0, 1, 0), 0.14, trim, 0.03)
        # Tall rear lamps on the tail corners.
        prism(f"urvan_tail{s}", [(s * 0.90, 2.573, 0.86), (s * 0.80, 2.643, 0.86), (s * 0.80, 2.613, 1.28), (s * 0.90, 2.548, 1.28)], (s * 0.12, 0.10, 0), 0.008, tail)
        for i, y in enumerate((FRONT_AXLE, FRONT_AXLE + WHEELBASE)):
            cylinder(f"urvan_tyre{i}{s}", TYRE_R, 0.195, s * (HW + 0.03 - 0.0975), y, tyre)
            cylinder(f"urvan_rim{i}{s}", 0.20, 0.03, s * (HW + 0.03), y, rim)

    # Sliding door on the kerb side (the vehicle's right, -x), with its rail behind it.
    slab("urvan_seam_door", 0.44, 0.45, 0.40, 1.92, -1, seam)
    slab("urvan_seam_rail", 0.48, 2.20, 1.10, 1.15, -1, trim)
    slab("urvan_seam_handle", -0.80, -0.75, 0.98, 1.16, -1, trim)

    # Lower air intake and dark sills under the painted bumpers.
    prism("urvan_intake", [(-0.52, -HL, 0.70), (0.52, -HL, 0.70), (0.44, -HL, 0.56), (-0.44, -HL, 0.56)], (0, -1, 0), 0.006, trim)
    prism("urvan_plate_f", [(-0.26, -HL, 0.55), (0.26, -HL, 0.55), (0.26, -HL, 0.43), (-0.26, -HL, 0.43)], (0, -1, 0), 0.010, lamp)

    if os.path.exists(OUT):
        os.remove(OUT)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("AZ_DONE", OUT)


build()
