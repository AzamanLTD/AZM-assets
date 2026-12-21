"""Render one Ride body for the 3D seat picker: cutaway turntable, manifest.json and shell.json.

  blender -b -P blender/ride/render_ride_body.py -- --model blender/ride/van_urvan.blend --out <dir>
  blender -b -P blender/ride/render_ride_body.py -- --model blender/models/coach_intercity.blend \
      --deck 1.45 --cut 1.54 --width 528 --door-side right --out <dir>

Same camera, light, colours and manifest as blender/render_seat_turntable.py, and the same car frame (+x forward,
+y left, +z up, origin on the ground under the body centre). Two things differ, for vehicles whose passenger deck
is not next to the sill: the deck height is an argument, and the frame is fitted to the cutaway that is drawn, so a
12 m coach keeps the pixels per metre of the vans without huge frames. The shell starts at this body's own belt.
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from common import lighting, scene as sc  # noqa: E402

# Parts that belong to the removed upper body.
DROP = ("win", "seam", "mirror", "stripe", "door", "dest_board")
ELEVATION_DEG = 46.0
WALL = 0.07
MARGIN = 1.05


def named(objs, *keys):
    return [o for o in objs if any(k in o.name.lower() for k in keys)]


def corners(objs):
    return [o.matrix_world @ v.co for o in objs for v in o.data.vertices]


def write_shell(path, objs, body, centre, sign, belt):
    """The untouched upper body and its glass as flat faces in the car frame."""
    mid = sum((Vector(c) for c in body.bound_box), Vector()) / 8

    def local(p):
        return Vector(((p.y - centre.y) * sign, (centre.x - p.x) * sign, p.z))

    faces = []
    for o in objs:
        glass = o is not body
        if glass and not named([o], "win", "door"):
            continue
        pts = [local(o.matrix_world @ v.co) for v in o.data.vertices]
        own = sum(pts, Vector()) / len(pts)
        for f in o.data.polygons:
            poly = [pts[i] for i in f.vertices]
            if max(p.z for p in poly) <= belt:
                continue
            normal = Vector()  # Newell: right for panels with many corners
            for i, p in enumerate(poly):
                q = poly[i - 1]
                normal += Vector(((q.y - p.y) * (q.z + p.z), (q.z - p.z) * (q.x + p.x), (q.x - p.x) * (q.y + p.y)))
            normal.normalize()
            at = sum(poly, Vector()) / len(poly)
            if normal.dot(at - (own if glass else Vector((0, 0, mid.z)))) < 0:
                normal.negate()
            if glass:
                # Keep the outer face of each pane only: not its edges, not its back.
                if min((poly[i] - poly[i - 1]).length for i in range(len(poly))) < 0.055:
                    continue
                if normal.dot(at - Vector((0, 0, mid.z))) <= 0:
                    continue
            faces.append(["glass" if glass else "body", *[[round(v, 4) for v in p] for p in (normal, *poly)]])
    with open(path, "w") as out:
        json.dump(faces, out, separators=(",", ":"))
    return len(faces)


def hollow(body, cut_z, deck_z, mat):
    """Cut the body at cut_z, leave a rim and sink the rest to the deck. Returns the deck's x and y range."""
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.transform(body.matrix_world)
    body.matrix_world.identity()
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, cut_z),
                           plane_no=(0, 0, 1), clear_outer=True)
    caps = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)["faces"]
    if len(caps) != 1:
        raise SystemExit(f"the cut should leave one opening, not {len(caps)}")
    bmesh.ops.inset_region(bm, faces=caps, thickness=WALL, depth=0.0)
    inner = [f for f in caps if f.is_valid]
    geom = bmesh.ops.extrude_face_region(bm, geom=inner)["geom"]
    verts = [g for g in geom if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=verts, vec=(0, 0, deck_z - cut_z))
    bmesh.ops.delete(bm, geom=inner, context="FACES_ONLY")
    body.data.materials.append(mat)
    for g in geom:
        if isinstance(g, bmesh.types.BMFace):
            g.material_index = len(body.data.materials) - 1
    xs, ys = [v.co.x for v in verts], [v.co.y for v in verts]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(body.data)
    bm.free()
    return (min(xs), max(xs)), (min(ys), max(ys))


def main():
    p = sc.parser("Render one Ride seat-picker body.")
    p.add_argument("--frames", type=int, default=36)
    p.add_argument("--width", type=int, default=384, help="frame width in px (height is 3/4 of it)")
    p.add_argument("--cut", type=float, default=0.56, help="belt height of the cut, metres")
    p.add_argument("--deck", type=float, default=0.45, help="passenger floor height, metres")
    p.add_argument("--door-side", choices=["left", "right"], help="put a '*_door' part on this side of the vehicle")
    p.add_argument("--paint", default="#AEB9C9")
    args = p.parse_args(sc.script_args())
    t0 = time.time()
    scene = sc.open_model(args.model)
    name = sc.asset_name(args)
    sc.remove_rig(scene)
    objs = sc.asset_meshes(scene)
    bodies = [o for o in objs if o.name.lower().endswith("body")]
    front = named(objs, "grille", "head")
    if len(bodies) != 1 or not front:
        raise SystemExit("need one '*body' mesh and a grille or headlamp")
    body = bodies[0]
    centre, _, blo, bhi = sc.bounds([body])
    centre.z = 0.0
    sign = 1 if sc.bounds(front)[0].y > centre.y else -1
    for door in named(objs, "_door"):
        # The vehicle's left is -x when it faces +y and +x when it faces -y.
        is_left = (sc.bounds([door])[0].x - centre.x) * sign < 0
        if args.door_side and is_left != (args.door_side == "left"):
            for v in door.data.vertices:
                v.co = door.matrix_world.inverted() @ Vector(
                    (2 * centre.x - (door.matrix_world @ v.co).x, *(door.matrix_world @ v.co).yz))

    out = os.path.abspath(os.path.join(args.out, name))
    os.makedirs(out, exist_ok=True)
    shell_faces = write_shell(os.path.join(out, "shell.json"), objs, body, centre, sign, args.cut)

    for o in named(objs, *DROP):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in body.data.materials:
        pb = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if pb:
            pb.inputs["Base Color"].default_value = sc.hex_to_linear(args.paint)
    cabin = bpy.data.materials.new("seat3d_cabin")
    cabin.use_nodes = True
    pb = next(n for n in cabin.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    pb.inputs["Base Color"].default_value = sc.hex_to_linear("#3F4756")
    pb.inputs["Roughness"].default_value = 0.9
    xs, ys = hollow(body, args.cut, args.deck, cabin)
    fwd = sorted((y - centre.y) * sign for y in ys)
    left = sorted((centre.x - x) * sign for x in xs)

    objs = sc.asset_meshes(scene)
    pts = corners(objs)
    size = [max(v[i] for v in pts) - min(v[i] for v in pts) for i in range(3)]
    height = bhi.z  # the whole vehicle: the app centres the full shell on it
    zc = height * 0.32
    el = math.radians(ELEVATION_DEG)
    # Fit the widest and the tallest the cutaway gets over a full turn.
    reach = [(math.hypot(v.x - centre.x, v.y - centre.y), abs(v.z - zc)) for v in pts]
    wide = 2 * max(r for r, _ in reach)
    tall = 2 * max(r * math.sin(el) + z * math.cos(el) for r, z in reach)
    scale = MARGIN * max(wide, tall / 0.75)

    pivot = bpy.data.objects.new("AzPivot", None)
    scene.collection.objects.link(pivot)
    pivot.location = centre
    bpy.context.view_layer.update()
    for o in objs:
        mw = o.matrix_world.copy()
        o.parent = pivot
        o.matrix_parent_inverse = pivot.matrix_world.inverted()
        o.matrix_world = mw
    target = Vector((centre.x, centre.y, zc))
    radius = max(size[0], size[1], height) / 2
    cam = sc.make_camera(scene, target, radius, ortho=True, azimuth_deg=0.0, elevation_deg=ELEVATION_DEG)
    cam.data.ortho_scale = scale
    lighting.add_studio_rig(scene, cam, target, radius)
    h_px = round(args.width * 0.75)
    sc.setup_render(scene, args.width, args.samples)
    scene.render.resolution_y = h_px
    sc.color_standard(scene)
    scene.view_settings.exposure = -0.6

    step = 360.0 / args.frames
    for i in range(args.frames):
        pivot.rotation_euler[2] = -sign * math.pi / 2 + math.radians(step * i)
        scene.render.filepath = os.path.join(out, f"{name}_{i:04d}.png")
        bpy.ops.render.render(write_still=True)

    def r3(v):
        return round(v, 3)

    manifest = {
        "name": name, "kind": "seat_turntable", "frames": args.frames, "width": args.width, "height": h_px,
        "pattern": f"{name}_{{frame:04d}}.webp", "degrees_per_frame": step,
        "rotation": "yaw counter-clockwise seen from above; frame 0 faces screen right",
        "projection": "orthographic; car frame +x forward, +y left, +z up, origin on the ground under the body centre",
        "elevation_deg": ELEVATION_DEG, "world_units_across_width": round(scale, 4),
        "image_centre_height_m": round(zc, 4),
        "length_m": r3(size[1]), "width_m": r3(size[0]), "height_m": r3(height),
        "cabin_x_m": [r3(v) for v in fwd], "cabin_y_m": [r3(v) for v in left],
        "cabin_floor_z_m": r3(args.deck), "belt_z_m": r3(args.cut),
        "engine": scene.render.engine, "samples": args.samples, "alpha": "straight, transparent background",
    }
    with open(os.path.join(out, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"AZ_DONE {name} {args.frames} frames, {shell_faces} shell faces, {time.time() - t0:.1f}s")


main()
