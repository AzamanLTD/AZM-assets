"""Export a model as a lean GLB for the portal (AzStage / three.js).

  blender -b models/table.blend -P blender/export_glb.py -- --out out/proofs --bake-ao

Design: no heavy textures. Materials stay plain PBR factors. --bake-ao bakes ambient occlusion into a
vertex colour attribute ("AzAO") with Cycles and exports it as COLOR_0; the portal multiplies it into
the shading. Meshopt compression and KTX2 are NOT done here: run the later gltf-transform step
(`gltf-transform optimize in.glb out.glb --compress meshopt --texture-compress ktx2`) at publish time.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402

from common import scene as sc  # noqa: E402


def bake_vertex_ao(scene, objs, samples):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    baked = 0
    for o in objs:
        if "AzAO" not in o.data.color_attributes:
            o.data.color_attributes.new("AzAO", "FLOAT_COLOR", "POINT")
        o.data.color_attributes.active_color = o.data.color_attributes["AzAO"]
        o.data.color_attributes.render_color_index = list(o.data.color_attributes).index(o.data.color_attributes["AzAO"])
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    scene.render.bake.target = "VERTEX_COLORS"
    bpy.ops.object.bake(type="AO")
    baked = len(objs)
    return baked


def main():
    p = sc.parser("Export a model as GLB.")
    p.add_argument("--bake-ao", action="store_true", help="bake AO into vertex colours (COLOR_0)")
    args = p.parse_args(sc.script_args())
    t0 = time.time()
    scene = sc.open_model(args.model)
    name = sc.asset_name(args)
    sc.remove_rig(scene)
    objs = sc.asset_meshes(scene)
    baked = 0
    if args.bake_ao:
        baked = bake_vertex_ao(scene, objs, args.samples)
    os.makedirs(args.out, exist_ok=True)
    path = os.path.abspath(os.path.join(args.out, f"{name}.glb"))
    kw = dict(filepath=path, export_format="GLB", export_apply=True, export_cameras=False,
              export_lights=False, export_yup=True, export_image_format="NONE")
    if args.bake_ao:
        kw["export_vertex_color"] = "ACTIVE"
    bpy.ops.export_scene.gltf(**kw)
    print(f"AZ_DONE glb {name} {os.path.getsize(path)}B ao_objects={baked} {time.time() - t0:.1f}s")


main()
