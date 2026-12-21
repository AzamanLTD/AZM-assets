"""Render the Ride and Fuel cover illustrations. Pass the output directory after --."""

import sys
import os
import bpy

root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, root)
from common import lighting, scene as sc

out = os.path.abspath(sc.script_args()[0])
os.makedirs(out, exist_ok=True)
for name in ["van_hiace", "fuel_pump"]:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(root, "models", name + ".blend"))
    scene = bpy.context.scene
    sc.remove_rig(scene)
    c, r, lo, hi = sc.bounds(sc.asset_meshes(scene))
    print(name, c, r, lo, hi)

    def block(pos, size, col, bevel=0.04):
        bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
        ob = bpy.context.object
        ob.dimensions = size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        m = bpy.data.materials.new("Enamel")
        m.use_nodes = True
        m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (
            *col,
            1,
        )
        ob.data.materials.append(m)
        mod = ob.modifiers.new("Rounded edges", "BEVEL")
        mod.width = bevel
        mod.segments = 6

    slate = (0.07, 0.12, 0.17)
    cream = (0.88, 0.83, 0.67)
    mint = (0.04, 0.55, 0.32)
    amber = (1, 0.38, 0.024)
    if name == "van_hiace":
        sc.CAM_AZIMUTH_DEG = -58
        sc.CAM_ELEVATION_DEG = 19
        block((0, 0, -0.14), (3.9, 7.6, 0.28), slate, 0.13)
        for j in range(-3, 4):
            block((-1.55, j, 0.01), (0.09, 0.55, 0.02), cream)
        block((1.54, 0, 0.08), (0.68, 7.35, 0.16), mint)
        block((1.54, 2.65, 1.43), (0.09, 0.09, 3), slate)
        block((1.54, 2.65, 2.53), (0.16, 1.12, 0.84), amber, 0.078)
        block((1.435, 2.65, 2.53), (0.052, 0.65, 0.12), cream)
        scale = 11.4
    else:
        sc.CAM_AZIMUTH_DEG = 32
        sc.CAM_ELEVATION_DEG = 18
        block((0, 0, -0.09), (3.5, 1.9, 0.18), slate, 0.085)
        block((0, 0.52, 1.06), (2.72, 0.14, 2.12), (0.12, 0.28, 0.31))
        block((0, 0.43, 1.74), (2.56, 0.06, 0.12), cream)
        block((0, 0, 2.16), (3.52, 1.88, 0.23), amber, 0.11)
        block((0, 0, 2.02), (3.34, 1.74, 0.09), cream)
        for i in [-1.18, 1.18]:
            block((i, -0.48, 0.32), (0.14, 0.14, 0.64), amber)
            block((i, -0.48, 0.43), (0.146, 0.146, 0.09), cream)
        c.z = 1.05
        scale = 6.1
    cam = sc.make_camera(scene, c, r, ortho=True)
    cam.data.ortho_scale = scale
    cam.data.clip_start = 0.01
    cam.data.clip_end = 100
    lighting.add_studio_rig(scene, cam, c, r)
    sc.setup_render(scene, 800, 10, engine="CYCLES")
    scene.render.resolution_y = 450
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = -1.45
    scene.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
