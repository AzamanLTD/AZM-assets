"""Cutaway turntable of a passenger vehicle, for the Ride seat picker.

  blender -b blender/models/sedan_corolla.blend -P blender/render_seat_turntable.py -- \
      --frames 36 --width 320 --out out/seat3d

The body is cut at belt height and hollowed, so the cabin floor is open to a high camera and the app can draw the
seats itself (any layout, any seat state) over the sprite. Glass, pillars, mirrors and stripes above the cut are
removed; wheels, bumpers and lamps stay, so the vehicle is still recognisably that model.

The camera is orthographic, so the app projects a point of the vehicle onto a frame exactly (see manifest.json).
Car frame used by the manifest and the app: origin on the ground under the body centre, +x forward, +y to the
vehicle's left, +z up. At yaw 0 the vehicle faces screen right and the camera sees its right side. The yaw of
frame i is i * degrees_per_frame, counter-clockwise seen from above.

Outputs: <out>/<name>/<name>_0000.png ... and manifest.json.
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from common import lighting, scene as sc  # noqa: E402

DROP = ("win", "windscreen", "backglass", "seam", "mirror", "stripe", "cabwin")
ELEVATION_DEG = 46.0
WALL = 0.07  # wall thickness of the tub, metres
FLOOR_MIN_ABOVE_SILL = 0.05  # the floor stays this far above the underside of the body, metres


def body_of(scene):
    for o in scene.objects:
        if o.type == "MESH" and o.name.lower().endswith("body"):
            return o
    raise SystemExit("no body mesh (an object whose name ends with 'body')")


def world_bbox(objs):
    pts = []
    for o in objs:
        pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def material(name, rgb, rough=0.8):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    pb = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    pb.inputs["Base Color"].default_value = (*rgb, 1.0)
    pb.inputs["Roughness"].default_value = rough
    return m


def hollow_body(body, cut_z, floor_depth):
    """Cut the body at cut_z, cap it, inset the cap and sink it to a floor. Returns the floor rectangle."""
    me = body.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(body.matrix_world)
    body.matrix_world.identity()
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, cut_z), plane_no=(0, 0, 1), clear_outer=True, clear_inner=False)
    bm.verts.ensure_lookup_table()
    boundary = [e for e in bm.edges if e.is_boundary]
    filled = bmesh.ops.holes_fill(bm, edges=boundary, sides=0)["faces"]
    if not filled:
        raise SystemExit("cut left no cap to hollow")
    # Inset the cap to the rim, then drop the inner face to the floor.
    inset = bmesh.ops.inset_region(bm, faces=filled, thickness=WALL, depth=0.0)
    inner = [f for f in filled if f.is_valid]
    ext = bmesh.ops.extrude_face_region(bm, geom=inner)
    moved = [v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=moved, vec=(0.0, 0.0, -floor_depth))
    bmesh.ops.delete(bm, geom=inner, context="FACES_ONLY")
    new_faces = [f for f in ext["geom"] if isinstance(f, bmesh.types.BMFace)]
    for f in new_faces:
        f.material_index = 1  # cabin
    floor_pts = [v.co for f in new_faces for v in f.verts]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    xs = [p.x for p in floor_pts]
    ys = [p.y for p in floor_pts]
    return (min(xs), max(xs)), (min(ys), max(ys)), cut_z - floor_depth


def main():
    p = sc.parser("Render a cutaway seat-picker turntable of one vehicle.")
    p.add_argument("--frames", type=int, default=36)
    p.add_argument("--width", type=int, default=320, help="frame width in px (height is 3/4 of it)")
    p.add_argument("--cut", type=float, default=0.56, help="belt height of the cut, metres")
    p.add_argument("--paint", default="#AEB9C9", help="shell colour: one neutral blue-grey so the app can tint around it")
    p.add_argument("--engine", default="BLENDER_EEVEE", choices=["BLENDER_EEVEE", "CYCLES"])
    args = p.parse_args(sc.script_args())
    t0 = time.time()
    scene = sc.open_model(args.model)
    name = sc.asset_name(args)
    sc.remove_rig(scene)

    for o in list(scene.objects):
        if o.type == "MESH" and any(k in o.name.lower() for k in DROP):
            bpy.data.objects.remove(o, do_unlink=True)

    body = body_of(scene)
    for m in body.data.materials:
        pb = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.use_nodes else None
        if pb is not None:
            pb.inputs["Base Color"].default_value = sc.hex_to_linear(args.paint)
    lo, hi = world_bbox([body])
    centre_xy = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0.0))

    # Which end is the front: the grille / headlamps sit there.
    front_objs = [o for o in scene.objects if o.type == "MESH" and any(k in o.name.lower() for k in ("grille", "head"))]
    if not front_objs:
        raise SystemExit("no grille or headlamp to find the front")
    flo, fhi = world_bbox(front_objs)
    front_sign = 1.0 if (flo.y + fhi.y) / 2 > centre_xy.y else -1.0

    cut_z = min(args.cut, hi.z * 0.6)
    floor_x_y, floor_y_y, floor_z = hollow_body(body, cut_z, max(0.08, cut_z - lo.z - FLOOR_MIN_ABOVE_SILL))  # floor rectangle, in model axes
    body.data.materials.append(material("seat3d_cabin", sc.hex_to_linear("#3F4756")[:3], 0.9))
    # Floor rectangle (model x = across, model y = along) -> car frame (x forward, y left).
    across = (floor_x_y[0] - centre_xy.x, floor_x_y[1] - centre_xy.x)
    along = (floor_y_y[0] - centre_xy.y, floor_y_y[1] - centre_xy.y)
    if front_sign > 0:
        fwd = (along[0], along[1])
        left = (-across[1], -across[0])  # facing +y, the vehicle's left is -x
    else:
        fwd = (-along[1], -along[0])
        left = (across[0], across[1])  # facing -y, the vehicle's left is +x

    objs = sc.asset_meshes(scene)
    lo, hi = world_bbox(objs)
    length = hi.y - lo.y
    width_m = hi.x - lo.x
    height = hi.z

    # Pivot at the body centre on the ground; the car is first turned to face +x.
    pivot = bpy.data.objects.new("AzPivot", None)
    scene.collection.objects.link(pivot)
    pivot.location = centre_xy
    bpy.context.view_layer.update()
    for o in objs:
        mw = o.matrix_world.copy()
        o.parent = pivot
        o.matrix_parent_inverse = pivot.matrix_world.inverted()
        o.matrix_world = mw
    base_yaw = -math.pi / 2 if front_sign > 0 else math.pi / 2

    el = math.radians(ELEVATION_DEG)
    zc = height * 0.32
    # Frame size: the longest vehicle at its worst yaw must fit with a margin.
    w_px = args.width
    h_px = int(round(w_px * 0.75))
    worst_up = length * math.sin(el) + width_m * 0 + (height - zc) * math.cos(el) * 2
    scale = max(length * 1.06, worst_up * 1.06 / 0.75)
    target = Vector((centre_xy.x, centre_xy.y, zc))
    radius = max(length, width_m, height) / 2
    cam = sc.make_camera(scene, target, radius, ortho=True, azimuth_deg=0.0, elevation_deg=ELEVATION_DEG)
    cam.data.ortho_scale = scale
    lighting.add_studio_rig(scene, cam, target, radius)
    sc.setup_render(scene, w_px, args.samples, engine=args.engine)
    scene.render.resolution_x = w_px
    scene.render.resolution_y = h_px
    sc.color_standard(scene)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.6

    out_dir = os.path.abspath(os.path.join(args.out, name))
    os.makedirs(out_dir, exist_ok=True)
    step = 360.0 / args.frames
    for i in range(args.frames):
        pivot.rotation_euler[2] = base_yaw + math.radians(step * i)
        scene.render.filepath = os.path.join(out_dir, f"{name}_{i:04d}.png")
        bpy.ops.render.render(write_still=True)

    manifest = {
        "name": name, "kind": "seat_turntable", "frames": args.frames, "width": w_px, "height": h_px,
        "pattern": f"{name}_{{frame:04d}}.png", "degrees_per_frame": step,
        "rotation": "yaw counter-clockwise seen from above; frame 0 faces screen right",
        "projection": "orthographic; car frame +x forward, +y left, +z up, origin on the ground under the body centre",
        "elevation_deg": ELEVATION_DEG,
        "world_units_across_width": round(scale, 4),
        "image_centre_height_m": round(zc, 4),
        "length_m": round(length, 3), "width_m": round(width_m, 3), "height_m": round(height, 3),
        "cabin_x_m": [round(v, 3) for v in fwd], "cabin_y_m": [round(v, 3) for v in left],
        "cabin_floor_z_m": round(floor_z, 3), "belt_z_m": round(cut_z, 3),
        "engine": args.engine, "samples": args.samples, "alpha": "straight, transparent background",
    }
    with open(os.path.join(out_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"AZ_DONE seat_turntable {name} {args.frames}f {time.time() - t0:.1f}s")


main()
