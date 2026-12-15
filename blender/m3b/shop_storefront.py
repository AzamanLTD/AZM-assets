"""SHOP: an isometric cut-away store with empty shelves, plus one goods sprite per category.

  blender -b --factory-startup -P blender/m3b/shop_storefront.py -- --size 720 --out out/m3b/shop

The store (store.png) has six empty shelf tiers. The goods sprites (goods_<kind>.png) are rendered with the
SAME orthographic camera and scale, so the app can place any of them on any tier and they line up. Prints
AZ_SLOTS (image position of each tier centre), AZ_SIGN (door sign anchor) and AZ_PXM (pixels per metre of
store.png at its own width, for sizing the sprites).
Kinds: grocery, fashion, tech, beauty, home, general. Shop violet accents, One Sun key.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dio  # noqa: E402
from dio import mat, bbox, cyl, sphere, torus  # noqa: E402

V, V_D, V_L = "#7B5CD6", "#5A3FB0", "#E6DEFA"
WOOD, WOOD_D, CREAM = "#C79B6B", "#8A5E3B", "#FBF5EA"
CAM_AZ, CAM_EL, ORTHO = 38, 34, 11.0
SLOTS = {}
UNIT_X = (-2.6, 0.0, 2.6)
TIERS = (0.62, 1.32)


def shelf_unit(cx, y_back=3.0):
    w, d = 2.3, 0.5
    wd = mat(WOOD, 0.55)
    bbox(cx - w / 2, y_back - d, 0, cx - w / 2 + 0.06, y_back, 2.0, wd, 0.01)
    bbox(cx + w / 2 - 0.06, y_back - d, 0, cx + w / 2, y_back, 2.0, wd, 0.01)
    bbox(cx - w / 2, y_back - 0.03, 0, cx + w / 2, y_back, 2.0, mat(V_L, 0.8), 0.0)
    for z in (0.0, *TIERS, 2.0):
        bbox(cx - w / 2, y_back - d, z, cx + w / 2, y_back, z + 0.05, wd, 0.01)
    bbox(cx - w / 2, y_back - d - 0.01, 1.95, cx + w / 2, y_back - d + 0.02, 2.12, mat(V, 0.6), 0.01)  # header band


def build():
    floor = mat("#E8E2F2", 0.7)
    bbox(-4.7, -3.2, -0.14, 4.6, 3.2, 0, floor, 0.01)
    tile = mat("#D9D0EE", 0.7)
    for i in range(-4, 5):
        for j in range(-3, 3):
            if (i + j) % 2 == 0:
                bbox(i, j, 0.0, i + 1.0, j + 1.0, 0.004, tile, 0.0)
    wall = mat(CREAM, 0.9)
    bbox(-4.7, 3.0, 0, 4.6, 3.16, 3.0, wall, 0.01)
    bbox(-4.86, -3.36, 0, -4.7, 3.16, 3.0, wall, 0.01)
    bbox(-4.7, 2.98, 0, 4.6, 3.0, 0.15, mat(V_D, 0.7), 0.0)
    # left wall: door opening y -2.0..-0.9, window y 0.2..2.2
    # (the wall is one slab; the door is drawn on it and the window is a lighter pane)
    bbox(-4.7, -2.0, 0, -4.64, -0.9, 2.2, mat("#B79CF2", 0.5), 0.0)  # door leaf (glass tint)
    bbox(-4.7, -2.04, 0, -4.62, -2.0, 2.25, mat("#FFFFFF", 0.5), 0.0)
    bbox(-4.7, -0.9, 0, -4.62, -0.86, 2.25, mat("#FFFFFF", 0.5), 0.0)
    bbox(-4.7, -2.04, 2.2, -4.62, -0.86, 2.25, mat("#FFFFFF", 0.5), 0.0)
    bbox(-4.7, 0.2, 0.9, -4.62, 2.2, 2.4, mat("#FFFFFF", 0.5), 0.01)
    sky = bbox(-4.64, 0.28, 0.98, -4.6, 2.12, 2.32, mat("#D9CCF8", 1.0, emit=1.0), 0.0)
    sky.visible_shadow = False
    # awning (striped) over the window, outside
    for k in range(8):
        c = V if k % 2 == 0 else "#FFFFFF"
        o = bbox(-5.35, 0.1 + k * 0.27, 2.45, -4.66, 0.1 + (k + 1) * 0.27, 2.52, mat(c, 0.8), 0.0, rot=(0, -0.35, 0))
    # shelving along the back wall
    for cx in UNIT_X:
        shelf_unit(cx)
    for i, cx in enumerate(UNIT_X):
        for j, z in enumerate(TIERS):
            SLOTS[f"s{i * 2 + j}"] = (cx, 2.72, z + 0.05)
    # two island gondolas (low), empty crates
    for (x, y) in [(-1.2, 0.0), (1.3, -0.4)]:
        bbox(x - 0.9, y - 0.35, 0, x + 0.9, y + 0.35, 0.8, mat(WOOD, 0.6), 0.03)
        bbox(x - 0.86, y - 0.3, 0.8, x + 0.86, y + 0.3, 0.84, mat(V_L, 0.7), 0.0)
        for k in range(3):
            bbox(x - 0.72 + k * 0.5, y - 0.2, 0.84, x - 0.32 + k * 0.5, y + 0.2, 0.96, mat(V if k % 2 == 0 else V_D, 0.7), 0.02)
    # counter with a till at the front right
    bbox(2.6, -2.3, 0, 4.3, -1.5, 1.0, mat(V_D, 0.6), 0.03)
    bbox(2.55, -2.35, 1.0, 4.35, -1.45, 1.06, mat("#F3EEFB", 0.5), 0.02)
    bbox(3.5, -2.0, 1.06, 3.9, -1.7, 1.12, mat("#2B2F36", 0.5), 0.01)
    bbox(3.55, -1.78, 1.12, 3.85, -1.74, 1.4, mat("#9ADCE3", 0.2, emit=0.7), 0.0)
    # bags and a plant
    for k in range(2):
        bbox(2.8 + k * 0.3, -2.1, 1.06, 3.05 + k * 0.3, -1.85, 1.38, mat(V if k == 0 else "#FFFFFF", 0.7), 0.02)
    cyl(0.22, 0.4, (-4.2, -2.8, 0.2), mat("#F2EDE2", 0.6), verts=24, r2=0.17)
    for dz, s in [(0.7, 0.3), (1.0, 0.24)]:
        sphere(s, (-4.2, -2.8, dz), mat("#3F9A52", 0.85), scale=(1, 1, 1.1))
    # sign pole outside the door (the hanging sign is drawn by the app)
    bbox(-5.0, -1.5, 2.3, -4.7, -1.46, 2.34, mat("#4A3A2A", 0.5, 0.4), 0.0)


# ── goods sprites ──────────────────────────────────────────────────────────

def can(x, y, c, h=0.3, r=0.07):
    cyl(r, h, (x, y, h / 2), mat(c, 0.35, 0.2), verts=20)
    cyl(r * 1.02, 0.02, (x, y, h * 0.55), mat("#FFFFFF", 0.5), verts=20)


def goods(kind):
    if kind == "grocery":
        for i, c in enumerate(["#E4572E", "#F2B84B", "#3F9A52", "#E4572E", "#F2B84B", "#3F9A52"]):
            can(-0.7 + i * 0.28, -0.0, c)
        for i, c in enumerate(["#F2B84B", "#E4572E", "#FFFFFF"]):
            bbox(-0.6 + i * 0.55, -0.22, 0, -0.2 + i * 0.55, -0.02, 0.36, mat(c, 0.7), 0.01)
        cyl(0.07, 0.34, (0.9, 0.0, 0.17), mat("#7CBF4B", 0.3), verts=16)
    elif kind == "fashion":
        for i, c in enumerate([V, "#F2B84B", "#FFFFFF", "#E4572E"]):
            for k in range(3 - (i % 2)):
                bbox(-0.8 + i * 0.4, -0.2, k * 0.07, -0.45 + i * 0.4, 0.2, k * 0.07 + 0.065, mat(c, 0.95), 0.015)
        cyl(0.015, 0.5, (0.7, 0, 0.3), mat("#555555", 0.4, 0.6), verts=8)
        bbox(0.55, -0.05, 0.28, 0.85, 0.05, 0.56, mat(V_D, 0.9), 0.02)
        sphere(0.1, (0.0, 0.0, 0.34), mat("#E4572E", 0.9), scale=(1.2, 1.2, 0.6))
    elif kind == "tech":
        for i, c in enumerate(["#2B2F36", "#FFFFFF", V_D]):
            bbox(-0.8 + i * 0.5, -0.18, 0, -0.45 + i * 0.5, 0.18, 0.3, mat(c, 0.4), 0.015)
            bbox(-0.74 + i * 0.5, 0.17, 0.05, -0.5 + i * 0.5, 0.18, 0.25, mat("#9ADCE3", 0.3, emit=0.4), 0.0)
        bbox(0.8, -0.07, 0, 0.96, 0.07, 0.3, mat("#2B2F36", 0.3), 0.01)
        torus(0.1, 0.02, (0.55, 0.0, 0.14), mat("#FFFFFF", 0.4), rot=(1.5708, 0, 0))
    elif kind == "beauty":
        for i, c in enumerate(["#F7C7D2", V, "#F2B84B", "#FFFFFF", "#F7C7D2"]):
            h = 0.22 + 0.08 * (i % 3)
            cyl(0.06, h, (-0.75 + i * 0.3, 0.0, h / 2), mat(c, 0.25), verts=20)
            cyl(0.04, 0.06, (-0.75 + i * 0.3, 0.0, h + 0.03), mat("#E8B84A", 0.3, 1.0), verts=14)
        cyl(0.14, 0.12, (0.85, 0.0, 0.06), mat("#FFFFFF", 0.3), verts=24)
        cyl(0.13, 0.03, (0.85, 0.0, 0.13), mat("#F7C7D2", 0.4), verts=24)
    elif kind == "home":
        cyl(0.17, 0.4, (-0.7, 0, 0.2), mat("#E4572E", 0.5), verts=24, r2=0.12)
        for dz in (0.5, 0.65):
            sphere(0.1, (-0.7, 0, dz), mat("#3F9A52", 0.85))
        cyl(0.2, 0.3, (-0.1, 0, 0.15), mat("#C79B6B", 0.7), verts=24, r2=0.24)
        cyl(0.12, 0.5, (0.55, 0, 0.25), mat("#F3E3C8", 0.3), verts=24, r2=0.08)
        cyl(0.16, 0.18, (0.55, 0, 0.55), mat("#FFE3A8", 0.8, emit=1.2), verts=24, r2=0.1)
        bbox(0.85, -0.12, 0, 1.0, 0.12, 0.36, mat(V, 0.6), 0.015)
    else:  # general
        for i, (w, h) in enumerate([(0.34, 0.3), (0.3, 0.42), (0.36, 0.24)]):
            bbox(-0.75 + i * 0.5, -0.2, 0, -0.75 + i * 0.5 + w, 0.2, h, mat("#D9B27C", 0.8), 0.015)
            bbox(-0.75 + i * 0.5, -0.02, h * 0.5, -0.75 + i * 0.5 + w, 0.02, h * 0.5 + 0.05, mat("#FFFFFF", 0.5), 0.0)
        bbox(0.7, -0.15, 0, 1.0, 0.15, 0.2, mat(V, 0.7), 0.01)


def main():
    a = dio.args(lambda p: p.add_argument("--kinds", default="grocery,fashion,tech,beauty,home,general"))
    dio.reset()
    build()
    h = int(a.size * 0.75)
    dio.setup(a.size, h, a.samples, sun_dir=(0.5, -0.45, -0.75))
    co = dio.camera((0, 0, 0.9), 16, CAM_AZ, CAM_EL, ortho_scale=ORTHO)
    print("AZ_SLOTS " + json.dumps({k: dio.project(co, p) for k, p in SLOTS.items()}))
    print("AZ_SIGN " + json.dumps(dio.project(co, (-4.85, -1.48, 2.3))))
    print("AZ_PXM %.2f" % (a.size / ORTHO))
    dio.render(os.path.join(a.out, "store.png"))
    # goods sprites: same camera angle and scale, 128 x 96 at the store's pixels per metre (scaled by size/720)
    sprite_w = int(round(128 * a.size / 720))
    sprite_h = int(round(96 * a.size / 720))
    for kind in a.kinds.split(","):
        dio.reset()
        goods(kind)
        dio.setup(sprite_w, sprite_h, a.samples, sun_dir=(0.5, -0.45, -0.75))
        # same ortho scale per pixel: ortho_scale is the width in metres
        dio.camera((0, 0, 0.22), 16, CAM_AZ, CAM_EL, ortho_scale=sprite_w * ORTHO / a.size)
        dio.render(os.path.join(a.out, f"goods_{kind}.png"))
    print("AZ_DONE shop_storefront")


main()
