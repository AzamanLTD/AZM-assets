"""TEST SHOP: one drawing per thing on the shelf of Azaman's own testing shop (transparent, square).

  blender -b --factory-startup -P blender/m3b/test_goods.py -- --size 900 --out out/m3b/test_goods

Kinds: tshirt, notebook, bottle, headphones, mug, lamp, tote, candle. They are plain drawn objects with no
brand, so nobody takes the testing shop for a real one. Every shape is original and built from primitives.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dio  # noqa: E402
from dio import mat, box, cyl, sphere, torus  # noqa: E402
import bpy  # noqa: E402


def outline(points, depth, m, bevel=0.03):
    """A flat shape standing up, facing the camera: `points` are (x, z) in order."""
    n = len(points)
    verts = [(x, -depth / 2, z) for x, z in points] + [(x, depth / 2, z) for x, z in points]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new("shape")
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new("shape", me)
    bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    return dio._fin(o, m, bevel)


def tube(points, r, m):
    """A round line through `points`."""
    cu = bpy.data.curves.new("tube", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, 6, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    o = bpy.data.objects.new("tube", cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(m)
    return o


def arc(cx, cz, r, a0, a1, n=10):
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * r, cz + math.sin(a0 + (a1 - a0) * i / n) * r) for i in range(n + 1)]


def build(kind):
    if kind == "tshirt":
        right = [(0.36, 1.27), (0.74, 1.02), (0.58, 0.76), (0.42, 0.85), (0.42, 0.06)]
        left = [(-x, z) for x, z in reversed(right)]
        outline([(-0.17, 1.28)] + arc(0, 1.28, 0.17, math.pi, math.pi * 2, 12)[1:] + right + left, 0.16, mat("#2F7D6B", 0.8), 0.05)
        tube([(x, -0.07, z) for x, z in arc(0, 1.27, 0.185, math.pi, math.pi * 2, 24)], 0.028, mat("#F2B84B", 0.8))
        for i, c in enumerate(("#F2B84B", "#E4572E", "#F2B84B")):
            box((0.83, 0.166, 0.05), (0, 0, 0.62 - i * 0.09), mat(c, 0.7), 0.01)
    elif kind == "notebook":
        box((0.86, 0.14, 1.14), (0, 0, 0.6), mat("#FFFDF7", 0.8), 0.02)
        box((0.92, 0.05, 1.2), (0, -0.09, 0.6), mat("#3D5FA8", 0.55), 0.03)
        box((0.92, 0.05, 1.2), (0, 0.09, 0.6), mat("#32508F", 0.55), 0.03)
        box((0.07, 0.06, 1.21), (0.3, -0.095, 0.6), mat("#F2B84B", 0.5), 0.01)
        box((0.42, 0.02, 0.2), (-0.1, -0.12, 0.86), mat("#FFFDF7", 0.8), 0.01)
        for i in range(9):
            torus(0.055, 0.013, (-0.46, 0, 0.13 + i * 0.118), mat("#C9CDD6", 0.3, 0.7))
    elif kind == "bottle":
        cyl(0.25, 0.92, (0, 0, 0.47), mat("#2E9BC2", 0.3), verts=64, bevel=0.05)
        cyl(0.25, 0.14, (0, 0, 0.99), mat("#2E9BC2", 0.3), verts=64, r2=0.15)
        cyl(0.16, 0.17, (0, 0, 1.13), mat("#1F3B4D", 0.45), verts=48, bevel=0.03)
        torus(0.11, 0.022, (0, 0, 1.27), mat("#1F3B4D", 0.45), rot=(math.radians(90), 0, 0))
        cyl(0.254, 0.09, (0, 0, 0.3), mat("#F7F1E8", 0.5), verts=64)
    elif kind == "headphones":
        tube([(x, 0, z) for x, z in [(-0.5, 0.5)] + arc(0, 0.72, 0.5, math.pi, 0, 40) + [(0.5, 0.5)]], 0.05, mat("#2B2B33", 0.4))
        for s in (-1, 1):
            cyl(0.27, 0.16, (s * 0.47, 0, 0.5), mat("#E4572E", 0.4), verts=48, rot=(0, math.radians(90), 0), bevel=0.04)
            cyl(0.23, 0.12, (s * 0.36, 0, 0.5), mat("#2B2B33", 0.8), verts=48, rot=(0, math.radians(90), 0), bevel=0.05)
    elif kind == "mug":
        torus(0.2, 0.055, (0.42, 0, 0.42), mat("#7B5CD6", 0.35), rot=(math.radians(90), 0, 0))
        cyl(0.4, 0.78, (0, 0, 0.41), mat("#7B5CD6", 0.35), verts=64, bevel=0.04)
        cyl(0.35, 0.02, (0, 0, 0.8), mat("#5B3A22", 0.3), verts=64)
        torus(0.375, 0.03, (0, 0, 0.8), mat("#8E72E0", 0.35))
    elif kind == "lamp":
        cyl(0.3, 0.06, (0, 0, 0.04), mat("#B88746", 0.45), verts=48, bevel=0.02)
        cyl(0.03, 0.66, (0, 0, 0.38), mat("#B88746", 0.45), verts=20)
        sphere(0.13, (0, 0, 0.3), mat("#2F7D6B", 0.4))
        cyl(0.44, 0.52, (0, 0, 0.93), mat("#FFE9BF", 0.9, emit=0.35), verts=64, r2=0.27)
    elif kind == "tote":
        outline([(-0.48, 0.04), (0.48, 0.04), (0.42, 0.9), (-0.42, 0.9)], 0.26, mat("#E9D7B4", 0.9), 0.04)
        for y in (-0.11, 0.11):
            torus(0.23, 0.028, (0, y, 0.92), mat("#B5472B", 0.7), rot=(math.radians(90), 0, 0))
        cyl(0.17, 0.02, (0, -0.135, 0.47), mat("#B5472B", 0.8), verts=48, rot=(math.radians(90), 0, 0))
        cyl(0.1, 0.03, (0, -0.138, 0.47), mat("#F2B84B", 0.8), verts=48, rot=(math.radians(90), 0, 0))
    elif kind == "candle":
        cyl(0.34, 0.56, (0, 0, 0.29), mat("#F6C9B8", 0.35), verts=64, bevel=0.04)
        cyl(0.3, 0.03, (0, 0, 0.575), mat("#FFF6E4", 0.7), verts=64)
        cyl(0.012, 0.09, (0, 0, 0.62), mat("#3A2A20", 0.9), verts=10)
        sphere(0.05, (0, 0, 0.73), mat("#FFB02E", 0.5, emit=1.2), scale=(0.8, 0.8, 1.6))
        cyl(0.344, 0.2, (0, 0, 0.27), mat("#FFFDF7", 0.8), verts=64)


CENTRE = {"tshirt": 0.66, "notebook": 0.6, "bottle": 0.64, "headphones": 0.66, "mug": 0.42, "lamp": 0.6, "tote": 0.58, "candle": 0.38}
SCALE = {"tshirt": 1.85, "notebook": 1.6, "bottle": 1.6, "headphones": 1.6, "mug": 1.4, "lamp": 1.55, "tote": 1.55, "candle": 1.25}


def main():
    a = dio.args(lambda p: p.add_argument("--kinds", default=",".join(CENTRE)))
    for kind in a.kinds.split(","):
        dio.reset()
        build(kind)
        dio.setup(a.size, a.size, a.samples, sun_dir=(0.45, 0.6, -0.75), world_strength=0.7)
        dio.camera((0, 0, CENTRE[kind]), 10, -24, 20, ortho_scale=SCALE[kind])
        dio.render(os.path.join(a.out, f"goods_{kind}.png"))
    print("AZ_DONE test_goods")


main()
