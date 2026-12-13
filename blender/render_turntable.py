"""Turntable frames of one model, lit by the shared studio rig.

  blender -b models/hiace.blend -P blender/render_turntable.py -- \
      --frames 36 --size 512 --livery "#E31B23" --logo logos/vip.png

  --livery  hex colour applied to every material whose name contains "livery"
            (or that carries the custom property livery=1).
  --logo    image applied to every material whose name contains "logo" (base colour + alpha),
            or to an object named LogoDecal's first material.
Frames: <out>/<name>_turntable/<name>_0000.png ... plus manifest.json (frame count, size, rotation per frame).
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402

from common import lighting, scene as sc  # noqa: E402


def apply_livery(hex_colour):
    n = 0
    for m in bpy.data.materials:
        if not m.use_nodes or not ("livery" in m.name.lower() or m.get("livery")):
            continue
        pb = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
        if pb is not None:
            pb.inputs["Base Color"].default_value = sc.hex_to_linear(hex_colour)
            n += 1
    return n


def apply_logo(path):
    img = bpy.data.images.load(os.path.abspath(path))
    n = 0
    for m in bpy.data.materials:
        if not m.use_nodes or "logo" not in m.name.lower():
            continue
        nt = m.node_tree
        pb = next((x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"), None)
        if pb is None:
            continue
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tex.outputs["Color"], pb.inputs["Base Color"])
        nt.links.new(tex.outputs["Alpha"], pb.inputs["Alpha"])
        m.surface_render_method = "BLENDED"
        n += 1
    return n


def main():
    p = sc.parser("Render a turntable of one model.")
    p.add_argument("--frames", type=int, default=36)
    p.add_argument("--livery", help="hex colour, e.g. #E31B23")
    p.add_argument("--logo", help="logo image path")
    p.add_argument("--engine", default="BLENDER_EEVEE", choices=["BLENDER_EEVEE", "CYCLES"])
    args = p.parse_args(sc.script_args())
    t0 = time.time()
    scene = sc.open_model(args.model)
    name = sc.asset_name(args)
    sc.remove_rig(scene)
    objs = sc.asset_meshes(scene)
    if not objs:
        raise SystemExit("no mesh objects to render")
    livery_n = apply_livery(args.livery) if args.livery else 0
    logo_n = apply_logo(args.logo) if args.logo else 0

    centre, radius, _, _ = sc.bounds(objs)
    pivot = bpy.data.objects.new("AzPivot", None)
    scene.collection.objects.link(pivot)
    pivot.location = centre
    bpy.context.view_layer.update()  # pivot.matrix_world must be current before parenting
    for o in objs:
        if o.parent is None:
            mw = o.matrix_world.copy()
            o.parent = pivot
            o.matrix_parent_inverse = pivot.matrix_world.inverted()
            o.matrix_world = mw

    cam = sc.make_camera(scene, centre, radius, ortho=False)
    lighting.add_studio_rig(scene, cam, centre, radius)
    sc.setup_render(scene, args.size, args.samples, engine=args.engine)
    sc.color_standard(scene)
    scene.view_settings.view_transform = "Standard"

    out_dir = os.path.abspath(os.path.join(args.out, f"{name}_turntable"))
    os.makedirs(out_dir, exist_ok=True)
    step = 360.0 / args.frames
    for i in range(args.frames):
        pivot.rotation_euler[2] = math.radians(step * i)
        scene.render.filepath = os.path.join(out_dir, f"{name}_{i:04d}.png")
        bpy.ops.render.render(write_still=True)

    manifest = {
        "name": name, "kind": "turntable", "frames": args.frames, "size": args.size,
        "pattern": f"{name}_{{frame:04d}}.png", "degrees_per_frame": step,
        "rotation_axis": "z, counter-clockwise seen from above", "engine": args.engine,
        "samples": args.samples, "livery": args.livery, "logo": os.path.basename(args.logo) if args.logo else None,
        "livery_materials_changed": livery_n, "logo_materials_changed": logo_n,
        "colour_space": "sRGB", "alpha": "straight, transparent background",
    }
    with open(os.path.join(out_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"AZ_DONE turntable {name} {args.frames}f {time.time() - t0:.1f}s")


main()
