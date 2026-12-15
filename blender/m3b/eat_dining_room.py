"""EAT: an isometric cut-away dining room (transparent), with the four kinds of table the app can seat.

  blender -b --factory-startup -P blender/m3b/eat_dining_room.py -- --size 720 --out out/m3b/eat

Prints AZ_SLOTS {...}: the image position (0..1, origin top-left) of each table kind, which the app
uses to draw its "your table" ring. Kinds: t2 (two-seat, x2), t4 (four-seat, x2), t6 (round),
t8 (booth). Eat orange accents, One Sun key.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dio  # noqa: E402
from dio import mat, bbox, cyl, sphere, plane  # noqa: E402

OR, OR_D, CREAM = "#E4572E", "#B53E1C", "#FBF3E6"
WOOD, WOOD_D = "#C79B6B", "#8A5E3B"
TOPS = {}


def chair(x, y, face, c="#F3E3C8"):
    """Chair at (x, y) turned so its back is on the side opposite `face` (radians, 0 = faces +y)."""
    import bpy
    parts = []
    parts.append(bbox(x - 0.19, y - 0.19, 0.4, x + 0.19, y + 0.19, 0.46, mat(c, 0.7), 0.02))
    parts.append(bbox(x - 0.19, y - 0.19, 0.46, x + 0.19, y - 0.15, 0.88, mat(c, 0.7), 0.02))
    for dx in (-0.15, 0.15):
        for dy in (-0.15, 0.15):
            parts.append(bbox(x + dx - 0.02, y + dy - 0.02, 0, x + dx + 0.02, y + dy + 0.02, 0.4, mat(WOOD_D, 0.6), 0))
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    pivot = bpy.context.scene.tool_settings.transform_pivot_point
    bpy.context.scene.cursor.location = (x, y, 0)
    bpy.context.scene.tool_settings.transform_pivot_point = "CURSOR"
    bpy.ops.transform.rotate(value=face, orient_axis="Z")
    bpy.context.scene.tool_settings.transform_pivot_point = pivot
    for p in parts:
        p.select_set(False)


def square_table(x, y, w, d, seats, cloth=CREAM, key=None):
    bbox(x - w / 2, y - d / 2, 0.72, x + w / 2, y + d / 2, 0.76, mat(cloth, 0.8), 0.015)
    cyl(0.05, 0.72, (x, y, 0.36), mat(WOOD_D, 0.5), verts=12)
    cyl(0.22, 0.03, (x, y, 0.015), mat(WOOD_D, 0.5), verts=20)
    cyl(0.06, 0.1, (x, y, 0.81), mat(OR, 0.6), verts=16)  # candle pot
    for (dx, dy, f) in seats:
        chair(x + dx, y + dy, f)
    if key:
        TOPS[key] = (x, y, 0.78)


def round_table(x, y, r, n, key):
    cyl(r, 0.04, (x, y, 0.74), mat(CREAM, 0.8), verts=48)
    cyl(0.07, 0.72, (x, y, 0.36), mat(WOOD_D, 0.5), verts=12)
    cyl(0.3, 0.03, (x, y, 0.015), mat(WOOD_D, 0.5), verts=24)
    cyl(0.07, 0.12, (x, y, 0.82), mat(OR, 0.6), verts=16)
    for i in range(n):
        a = i * math.tau / n
        chair(x + math.sin(a) * (r + 0.28), y - math.cos(a) * (r + 0.28), a + math.pi)
    TOPS[key] = (x, y, 0.78)


def build():
    floor = mat("#E9D5B3", 0.75)
    floor2 = mat("#DDC59C", 0.75)
    bbox(-4.7, -3.4, -0.14, 4.6, 3.4, 0, floor, 0.01)
    for i in range(-4, 5):
        for j in range(-3, 3):
            if (i + j) % 2 == 0:
                bbox(i - 0.0, j + 0.0, 0.0, i + 1.0, j + 1.0, 0.004, floor2, 0.0)
    wall = mat("#FBF5EA", 0.9)
    accent = mat(OR, 0.85)
    # back wall (y = 3.4) and left wall (x = -4.7) with a window band
    bbox(-4.7, 3.4, 0, 4.6, 3.56, 3.0, wall, 0.01)
    bbox(-4.7, 3.38, 0, 4.6, 3.4, 1.0, accent, 0.0)  # wainscot
    bbox(-4.86, -3.56, 0, -4.7, 3.56, 3.0, wall, 0.01)
    bbox(-4.7, -3.4, 0, -4.68, 3.4, 1.0, accent, 0.0)
    for k in range(3):  # windows on the left wall
        y0 = -2.4 + k * 2.1
        bbox(-4.7, y0, 1.3, -4.62, y0 + 1.5, 2.5, mat("#FFFFFF", 0.5), 0.01)
        s = plane((1.36, 1.06), (-4.62, y0 + 0.75, 1.9), mat("#BDE8F2", 1.0, emit=1.2), rot=(0, 1.5708, 0))
        s.visible_shadow = False
    # kitchen pass-through window with a sign band on the back wall
    bbox(-1.0, 3.38, 1.25, 1.0, 3.4, 2.1, mat("#2B2F36", 0.6), 0.0)
    bbox(-1.1, 3.3, 2.15, 1.1, 3.4, 2.45, accent, 0.02)
    # bar along the back wall (left)
    bar = mat(WOOD_D, 0.55)
    bbox(-4.5, 2.35, 0, -1.4, 3.0, 1.05, bar, 0.03)
    bbox(-4.55, 2.3, 1.05, -1.35, 3.05, 1.12, mat("#F3E3C8", 0.5), 0.02)
    for i, c in enumerate([OR, "#F2B84B", "#3F9A52", "#7B5CD6", OR, "#F2B84B", "#E4572E"]):
        cyl(0.07, 0.3, (-4.2 + i * 0.4, 3.25, 1.6), mat(c, 0.3), verts=14)
    bbox(-4.5, 3.2, 1.45, -1.4, 3.4, 1.5, mat(WOOD, 0.6), 0.01)
    for i in range(4):
        x = -3.9 + i * 0.75
        cyl(0.17, 0.05, (x, 1.8, 0.7), mat(OR, 0.7), verts=24)
        cyl(0.03, 0.7, (x, 1.8, 0.35), mat("#333333", 0.4, 0.6), verts=10)
    # booth, back wall right: bench along the wall, table, low bench opposite
    seat = mat(OR_D, 0.85)
    bbox(1.7, 2.75, 0.1, 4.5, 3.38, 0.5, seat, 0.06)
    bbox(1.7, 3.2, 0.5, 4.5, 3.38, 1.2, seat, 0.06)
    bbox(1.7, 1.15, 0.1, 4.5, 1.65, 0.5, seat, 0.06)
    square_table(3.1, 2.15, 1.5, 0.7, [], key="t8")
    # 4-tops, round 6-top, 2-tops
    four = [(-0.55, 0, math.pi / 2), (0.55, 0, -math.pi / 2), (0, -0.55, 0), (0, 0.55, math.pi)]
    two = [(0, -0.5, 0), (0, 0.5, math.pi)]
    square_table(-2.8, -0.2, 0.9, 0.9, four, key="t4a")
    square_table(2.6, -0.9, 0.9, 0.9, four, key="t4b")
    round_table(-0.2, 0.9, 0.7, 6, "t6")
    square_table(-1.4, -2.2, 0.7, 0.7, two, key="t2a")
    square_table(0.9, -2.2, 0.7, 0.7, two, key="t2b")
    # plants and a rug
    for (x, y) in [(-4.3, -3.0), (4.2, 0.2)]:
        cyl(0.22, 0.4, (x, y, 0.2), mat("#F2EDE2", 0.6), verts=24, r2=0.17)
        for dz, s in [(0.7, 0.3), (1.0, 0.24), (1.25, 0.18)]:
            sphere(s, (x, y, dz), mat("#3F9A52", 0.85), scale=(1, 1, 1.1))
    # menu board on the wall
    bbox(-3.9, 3.3, 1.7, -2.1, 3.38, 2.8, mat("#2B2F36", 0.7), 0.02)
    for i in range(4):
        bbox(-3.7, 3.28, 2.5 - i * 0.22, -3.7 + 1.0 + (i % 2) * 0.3, 3.3, 2.54 - i * 0.22, mat("#F3E3C8", 0.7), 0.0)


def main():
    a = dio.args()
    dio.reset()
    build()
    dio.setup(a.size, int(a.size * 0.75), a.samples, sun_dir=(0.5, -0.45, -0.75))
    co = dio.camera((0, 0, 0.9), 16, 38, 34, ortho_scale=11.4)
    slots = {k: dio.project(co, p) for k, p in TOPS.items()}
    print("AZ_SLOTS " + json.dumps(slots))
    dio.render(os.path.join(a.out, "dining_room.png"))
    print("AZ_DONE eat_dining_room")


main()
