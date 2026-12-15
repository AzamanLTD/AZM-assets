"""EAT: stylised dish illustrations, one per kind of menu section (transparent, square).

  blender -b --factory-startup -P blender/m3b/eat_dishes.py -- --size 256 --out out/m3b/eat

Kinds: rice, grill, soup, burger, pizza, drink, dessert, breakfast, bowl. These are illustrations of a
KIND of food for a menu section header; they never stand in for a restaurant's own dish photo.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dio  # noqa: E402
from dio import mat, bbox, cyl, sphere, torus  # noqa: E402
import bpy  # noqa: E402

WHITE = "#FFFFFF"


def plate(r=0.62, c=WHITE, rim="#E4572E"):
    cyl(r, 0.04, (0, 0, 0.02), mat(c, 0.35), verts=64)
    torus(r * 0.82, 0.012, (0, 0, 0.045), mat(rim, 0.4))


def bowl(r=0.5, c="#F3E3C8", inner="#E4572E"):
    cyl(r, 0.28, (0, 0, 0.16), mat(c, 0.35), verts=64, r2=r * 0.62)
    cyl(r * 0.92, 0.02, (0, 0, 0.3), mat(inner, 0.4), verts=64)


def drumstick(x, y, rot, c="#B8651F"):
    o = sphere(0.17, (x, y, 0.24), mat(c, 0.55), scale=(1.4, 1, 0.9))
    o.rotation_euler = (0, 0, rot)
    d = (math.cos(rot), math.sin(rot))
    b = cyl(0.03, 0.26, (x - d[0] * 0.3, y - d[1] * 0.3, 0.2), mat("#F3E3C8", 0.5), verts=10, rot=(0, 1.5708, rot))
    sphere(0.045, (x - d[0] * 0.43, y - d[1] * 0.43, 0.2), mat("#F3E3C8", 0.5))


def build(kind):
    random.seed(3)
    if kind == "rice":
        plate()
        sphere(0.32, (-0.12, 0.08, 0.2), mat("#D9482B", 0.7), scale=(1, 1, 0.8))
        for i in range(26):
            a, r = random.random() * math.tau, random.random() * 0.28
            sphere(0.022, (-0.12 + math.cos(a) * r, 0.08 + math.sin(a) * r, 0.36 - r * 0.3), mat("#F2A33C", 0.6), seg=8)
        drumstick(0.26, -0.18, 0.5)
        for i in range(3):
            cyl(0.07, 0.03, (0.18 + i * 0.12, 0.3 - i * 0.05, 0.065), mat("#F2B84B", 0.5), verts=16)
        sphere(0.1, (-0.38, -0.22, 0.1), mat("#3F9A52", 0.8), scale=(1, 1, 0.5))
    elif kind == "grill":
        plate(c="#F3E3C8", rim="#B53E1C")
        drumstick(-0.1, 0.2, 0.2)
        drumstick(0.12, -0.1, 0.6)
        drumstick(-0.2, -0.22, -0.2)
        cyl(0.1, 0.04, (0.32, 0.22, 0.07), mat("#D9482B", 0.5), verts=20)
        for i in range(2):
            sphere(0.06, (0.3 + i * 0.1, -0.3, 0.1), mat("#3F9A52", 0.8))
    elif kind == "soup":
        bowl(0.55, "#F3E3C8", "#E4572E")
        sphere(0.2, (-0.08, 0, 0.36), mat("#FFF8EC", 0.8))
        for i, (x, y) in enumerate([(0.2, 0.1), (0.15, -0.18), (-0.25, 0.2), (-0.22, -0.15)]):
            sphere(0.07, (x, y, 0.33), mat("#8A4A22", 0.6), scale=(1.2, 1, 0.8))
        cyl(0.01, 0.4, (0.3, 0.3, 0.45), mat("#333333", 0.4), verts=6, rot=(0.5, 0, 0.5))
    elif kind == "burger":
        plate(0.66, "#F3E3C8", "#E4572E")
        sphere(0.34, (0, 0, 0.11), mat("#E2A25A", 0.6), scale=(1, 1, 0.38))
        cyl(0.33, 0.07, (0, 0, 0.17), mat("#6B3A1E", 0.7), verts=40)
        cyl(0.35, 0.03, (0, 0, 0.22), mat("#7CBF4B", 0.7), verts=40)
        bbox(-0.3, -0.3, 0.235, 0.3, 0.3, 0.255, mat("#F2B84B", 0.5), 0.0, rot=(0, 0, 0.78))
        cyl(0.3, 0.04, (0, 0, 0.27), mat("#D9482B", 0.5), verts=40)
        sphere(0.36, (0, 0, 0.29), mat("#E2A25A", 0.6), scale=(1, 1, 0.55))
        for i in range(6):
            a = i * 1.05
            sphere(0.02, (math.cos(a) * 0.17, math.sin(a) * 0.17, 0.46 - 0.02 * (i % 2)), mat("#FBF5EA", 0.5), seg=8)
    elif kind == "pizza":
        cyl(0.62, 0.05, (0, 0, 0.03), mat("#E2A25A", 0.6), verts=64)
        cyl(0.55, 0.03, (0, 0, 0.065), mat("#D9482B", 0.7), verts=64)
        cyl(0.5, 0.03, (0, 0, 0.09), mat("#F6D27A", 0.5), verts=64)
        for i in range(9):
            a = i * 0.7 + 0.3
            r = 0.2 + 0.15 * ((i * 7) % 3) / 2
            cyl(0.07, 0.03, (math.cos(a) * r, math.sin(a) * r, 0.12), mat("#B53E1C", 0.5), verts=20)
        for i in range(4):
            sphere(0.035, (-0.3 + i * 0.2, 0.28 - i * 0.12, 0.13), mat("#3F9A52", 0.8), seg=10)
    elif kind == "drink":
        torus(0.2, 0.015, (0, 0, 0.55), mat("#E9F6F8", 0.15))
        cyl(0.2, 0.04, (0, 0, 0.02), mat("#E9F6F8", 0.15), verts=40)
        cyl(0.2, 0.54, (0, 0, 0.29), mat("#B0123A", 0.3), verts=40, r2=0.175)
        cyl(0.2, 0.03, (0, 0, 0.56), mat("#F7C7D2", 0.5), verts=40)
        cyl(0.018, 0.55, (0.05, 0.03, 0.55), mat("#FFFFFF", 0.4), verts=8, rot=(0.12, 0.1, 0))
        cyl(0.17, 0.02, (0.2, 0, 0.66), mat("#F2B84B", 0.5), verts=32, rot=(1.57, 0, 0))
        for dx in (-0.08, 0.0, 0.08):
            sphere(0.04, (dx, 0.0, 0.5), mat("#F7C7D2", 0.2, alpha=0.8), seg=10)
    elif kind == "dessert":
        cyl(0.3, 0.55, (0, 0, 0.27), mat("#E2A25A", 0.7), verts=24, rot=(math.pi, 0, 0), r2=0.01)
        sphere(0.27, (0, 0, 0.62), mat("#F7C7D2", 0.6))
        sphere(0.24, (0, 0, 0.9), mat("#FBF3E6", 0.6))
        sphere(0.05, (0, 0, 1.15), mat("#B0123A", 0.4))
    elif kind == "breakfast":
        plate(0.66, WHITE, "#F2B84B")
        sphere(0.3, (-0.12, 0.05, 0.07), mat("#FFFFFF", 0.4), scale=(1, 0.85, 0.2))
        sphere(0.12, (-0.1, 0.05, 0.13), mat("#F2B84B", 0.3), scale=(1, 1, 0.7))
        bbox(0.1, -0.3, 0.05, 0.4, -0.02, 0.12, mat("#E2A25A", 0.7), 0.03, rot=(0, 0, 0.3))
        bbox(0.15, -0.05, 0.05, 0.42, 0.25, 0.12, mat("#E2A25A", 0.7), 0.03, rot=(0, 0, -0.2))
        sphere(0.07, (-0.35, -0.2, 0.1), mat("#D9482B", 0.5))
    else:  # bowl
        bowl(0.55, "#F3E3C8", "#7CBF4B")
        for (x, y, c) in [(-0.2, 0.1, "#D9482B"), (0.15, 0.18, "#F2B84B"), (0.1, -0.2, "#D9482B"), (-0.18, -0.15, "#F6F0DE")]:
            sphere(0.09, (x, y, 0.36), mat(c, 0.5), scale=(1, 1, 0.7))
        for i in range(5):
            a = i * 1.2
            cyl(0.07, 0.02, (math.cos(a) * 0.28, math.sin(a) * 0.28, 0.37), mat("#9BD36B", 0.6), verts=16)


def main():
    a = dio.args(lambda p: p.add_argument("--kinds", default="rice,grill,soup,burger,pizza,drink,dessert,breakfast,bowl"))
    for kind in a.kinds.split(","):
        dio.reset()
        build(kind)
        dio.setup(a.size, a.size, a.samples, sun_dir=(0.45, -0.5, -0.75), world_strength=0.7)
        z = 0.5 if kind in ("drink", "dessert") else 0.2
        dio.camera((0, 0, z), 10, 20, 42, ortho_scale=1.9 if kind not in ("drink", "dessert") else 1.45)
        dio.render(os.path.join(a.out, f"dish_{kind}.png"))
    print("AZ_DONE eat_dishes")


main()
