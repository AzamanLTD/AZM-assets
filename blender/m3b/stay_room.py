"""STAY: a cut-away hotel room diorama, rendered as a swipe-to-rotate sprite turntable.

  blender -b --factory-startup -P blender/m3b/stay_room.py -- --variant single|twin|double|suite --frames 12 --size 360

The camera sways between azimuth 18 and 72 degrees around the room (the two open sides stay
open, the two walls always face the camera). Transparent background. One Sun key, Stay teal
accents. Frames are written as room_<variant>_<NN>.png; convert to WebP afterwards
(tools/m3b_to_webp.py). The key on the bedside table is a prop in every variant.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dio  # noqa: E402
from dio import mat, box, bbox, cyl, sphere, torus, plane  # noqa: E402

TEAL, TEAL_D, TEAL_L = "#0E9AA7", "#0A6E78", "#CFEDEF"
WOOD, WOOD_D, CREAM, SAND = "#C79B6B", "#8A5E3B", "#FBF7EF", "#E7D9BE"


def room_shell():
    wall, floor = mat("#F7F2E8", 0.9), mat(SAND, 0.7)
    back = mat(TEAL_L, 0.9)
    base = mat(WOOD_D, 0.6)
    bbox(-2.12, -2.12, -0.14, 2.0, 2.12, 0, floor, 0.01)
    bbox(-2, 2, 0, 2, 2.14, 2.5, back, 0.01)  # back wall (teal tint)
    bbox(-2, 1.98, 0, 2, 2.0, 0.12, base, 0.0)
    # left wall with a window opening y -0.4..1.2, z 0.85..2.05
    bbox(-2.14, -2.14, 0, -2, -0.4, 2.5, wall, 0.01)
    bbox(-2.14, 1.2, 0, -2, 2.14, 2.5, wall, 0.01)
    bbox(-2.14, -0.4, 0, -2, 1.2, 0.85, wall, 0.01)
    bbox(-2.14, -0.4, 2.05, -2, 1.2, 2.5, wall, 0.01)
    # window frame + sky + curtains
    frame = mat("#FFFFFF", 0.5)
    for (y0, y1, z0, z1) in [(-0.4, -0.34, 0.85, 2.05), (1.14, 1.2, 0.85, 2.05),
                             (-0.4, 1.2, 0.85, 0.91), (-0.4, 1.2, 1.99, 2.05), (0.37, 0.43, 0.85, 2.05)]:
        bbox(-2.0, y0, z0, -1.9, y1, z1, frame, 0.005)
    sky = plane((1.7, 1.3), (-2.07, 0.4, 1.45), mat("#BDE8F2", 1.0, emit=1.3), rot=(0, 1.5708, 0))
    sky.visible_shadow = False
    curt = mat(TEAL, 0.95)
    bbox(-1.96, -0.62, 0.3, -1.84, -0.28, 2.15, curt, 0.03)
    bbox(-1.96, 1.08, 0.3, -1.84, 1.42, 2.15, curt, 0.03)
    cyl(0.025, 2.3, (-1.9, 0.4, 2.2), mat("#4A3A2A", 0.4, 0.6), rot=(1.5708, 0, 0), verts=16)


def art():
    """An original abstract picture above the bed (not a real artwork)."""
    f = mat("#FFFFFF", 0.6)
    bbox(-0.85, 1.94, 1.35, 0.85, 2.0, 2.15, f, 0.01)
    for i, c in enumerate([TEAL, "#F2B84B", "#E4572E", TEAL_D]):
        bbox(-0.72 + i * 0.37, 1.915, 1.5, -0.45 + i * 0.37, 1.94, 1.52 + 0.28 + 0.1 * (i % 2), mat(c, 0.8), 0.0)


def bed(cx, w, accent=TEAL, pillows=2):
    y0, y1 = -0.15, 1.92
    wood, frame_m = mat(WOOD_D, 0.55), mat(WOOD, 0.55)
    bbox(cx - w / 2 - 0.05, y0, 0.12, cx + w / 2 + 0.05, y1, 0.34, frame_m, 0.03)
    for dx in (-1, 1):
        for y in (y0 + 0.08, y1 - 0.08):
            bbox(cx + dx * (w / 2 + 0.01) - 0.04, y - 0.04, 0, cx + dx * (w / 2 + 0.01) + 0.04, y + 0.04, 0.14, wood, 0.0)
    bbox(cx - w / 2 - 0.08, y1 - 0.06, 0.12, cx + w / 2 + 0.08, y1 + 0.06, 1.12, wood, 0.04)  # headboard
    bbox(cx - w / 2, y0 + 0.02, 0.34, cx + w / 2, y1 - 0.08, 0.58, mat(CREAM, 0.95), 0.07)  # mattress
    bbox(cx - w / 2 - 0.02, y0 + 0.0, 0.5, cx + w / 2 + 0.02, 1.0, 0.63, mat(accent, 0.9), 0.05)  # blanket
    bbox(cx - w / 2 - 0.02, 0.96, 0.5, cx + w / 2 + 0.02, 1.12, 0.65, mat(TEAL_L, 0.9), 0.05)  # fold
    per = pillows
    pw = (w - 0.12) / per
    for i in range(per):
        px = cx - w / 2 + 0.06 + pw * (i + 0.5)
        sphere(1, (px, 1.58, 0.68), mat("#FFFFFF", 0.95), scale=(pw * 0.46, 0.22, 0.1))


def nightstand(x, y):
    bbox(x - 0.24, y - 0.22, 0, x + 0.24, y + 0.22, 0.52, mat(WOOD, 0.55), 0.03)
    bbox(x - 0.2, y - 0.225, 0.3, x + 0.2, y - 0.2, 0.46, mat(WOOD_D, 0.55), 0.01)  # drawer face
    cyl(0.025, 0.02, (x, y - 0.235, 0.38), mat("#E8C86A", 0.3, 1.0), rot=(1.5708, 0, 0), verts=16)
    return 0.52


def lamp(x, y, top):
    cyl(0.07, 0.04, (x, y, top + 0.02), mat("#4A3A2A", 0.4, 0.5), verts=24)
    cyl(0.018, 0.22, (x, y, top + 0.15), mat("#4A3A2A", 0.4, 0.5), verts=12)
    cyl(0.16, 0.2, (x, y, top + 0.33), mat("#FFE3A8", 0.8, emit=2.2), verts=32, r2=0.1)


def key(x, y, top):
    """The room key: a brass key on an accent tag, lying on the table (about twice life size)."""
    brass = mat("#E8B84A", 0.28, 1.0)
    z = top + 0.012
    torus(0.05, 0.012, (x, y, z + 0.012), brass)
    bbox(x + 0.05, y - 0.011, z, x + 0.27, y + 0.011, z + 0.024, brass, 0.004)
    for i in range(3):
        bbox(x + 0.2 + i * 0.03, y - 0.011 - 0.045, z, x + 0.22 + i * 0.03, y - 0.011, z + 0.024, brass, 0.002)
    tag = mat(TEAL_D, 0.5)
    bbox(x - 0.28, y - 0.05, z - 0.005, x - 0.1, y + 0.07, z + 0.03, tag, 0.012, rot=(0, 0, 0.35))
    cyl(0.03, 0.036, (x - 0.1, y - 0.0, z + 0.014), mat("#FFFFFF", 0.4), verts=20)


def rug(x, y, rx, ry, c=TEAL_D):
    o = cyl(1, 0.025, (x, y, 0.013), mat(c, 0.95), verts=64)
    o.scale = (rx, ry, 1)
    import bpy
    bpy.ops.object.transform_apply(scale=True)
    inner = cyl(1, 0.03, (x, y, 0.014), mat("#12AEBB", 0.95), verts=64)
    inner.scale = (rx * 0.82, ry * 0.82, 1)
    bpy.ops.object.transform_apply(scale=True)


def plant(x, y):
    cyl(0.17, 0.3, (x, y, 0.15), mat("#F2EDE2", 0.6), verts=28, r2=0.13)
    for dx, dy, dz, s in [(0, 0, 0.62, 0.26), (0.1, 0.06, 0.82, 0.2), (-0.1, -0.02, 0.8, 0.19), (0.0, -0.1, 0.98, 0.15)]:
        sphere(s, (x + dx, y + dy, dz), mat("#3F9A52", 0.85), scale=(1, 1, 1.15))
    cyl(0.02, 0.4, (x, y, 0.45), mat("#6B4A2B", 0.8), verts=10)


def desk(x, y, w=1.1):
    wd = mat(WOOD, 0.5)
    bbox(x - w / 2, y - 0.3, 0.72, x + w / 2, y + 0.3, 0.76, wd, 0.015)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bbox(x + sx * (w / 2 - 0.05) - 0.025, y + sy * 0.25 - 0.025, 0, x + sx * (w / 2 - 0.05) + 0.025, y + sy * 0.25 + 0.025, 0.72, mat(WOOD_D, 0.5), 0)
    # chair
    c = mat(TEAL, 0.8)
    bbox(x - 0.2, y - 0.85, 0.42, x + 0.2, y - 0.45, 0.48, c, 0.02)
    bbox(x - 0.2, y - 0.87, 0.48, x + 0.2, y - 0.83, 0.92, c, 0.02)
    cyl(0.02, 0.42, (x, y - 0.65, 0.21), mat("#333333", 0.5, 0.6), verts=10)
    # laptop
    bbox(x - 0.18, y - 0.1, 0.76, x + 0.18, y + 0.12, 0.78, mat("#2B2F36", 0.4, 0.5), 0.005)
    bbox(x - 0.18, y + 0.1, 0.78, x + 0.18, y + 0.12, 0.98, mat("#2B2F36", 0.4, 0.5), 0.005)
    bbox(x - 0.16, y + 0.095, 0.8, x + 0.16, y + 0.1, 0.96, mat("#9ADCE3", 0.2, emit=0.8), 0.0)


def sofa(x, y):
    s, d = mat(TEAL_D, 0.9), mat(TEAL, 0.9)
    bbox(x - 0.45, y - 0.8, 0.1, x + 0.45, y + 0.8, 0.4, s, 0.06)
    bbox(x - 0.45, y - 0.8, 0.4, x - 0.2, y + 0.8, 0.88, s, 0.06)
    bbox(x - 0.2, y - 0.8, 0.4, x + 0.45, y + 0.8, 0.5, d, 0.05)
    bbox(x - 0.45, y - 0.85, 0.1, x + 0.45, y - 0.7, 0.62, s, 0.05)
    bbox(x - 0.45, y + 0.7, 0.1, x + 0.45, y + 0.85, 0.62, s, 0.05)
    cyl(0.4, 0.04, (x + 1.0, y, 0.2), mat(WOOD, 0.5), verts=40)
    cyl(0.04, 0.2, (x + 1.0, y, 0.1), mat(WOOD_D, 0.5), verts=12)


def build(variant):
    room_shell()
    if variant == "single":
        bed(0.55, 1.0, pillows=1)
        top = nightstand(1.4, 1.72)
        lamp(1.4, 1.72, top)
        key(1.4, 1.62, top)
        desk(-0.5, -1.55)
        rug(0.5, -0.7, 0.9, 0.7)
        plant(1.65, -1.55)
    elif variant == "twin":
        bed(-0.75, 0.95, accent=TEAL, pillows=1)
        bed(0.85, 0.95, accent="#2C6E9E", pillows=1)
        top = nightstand(0.05, 1.7)
        lamp(0.05, 1.7, top)
        key(0.05, 1.6, top)
        rug(0.05, -0.8, 1.35, 0.7)
        plant(1.7, -1.5)
    elif variant == "suite":
        bed(0.55, 1.6)
        for x in (-0.7 - 0.0, 1.8):
            pass
        top = nightstand(-0.6, 1.72)
        lamp(-0.6, 1.72, top)
        key(-0.6, 1.62, top)
        top2 = nightstand(1.72, 1.72)
        lamp(1.72, 1.72, top2)
        sofa(-1.5, -1.25)
        desk(1.15, -1.45, 1.0)
        rug(0.55, -0.25, 1.2, 0.85)
        plant(1.75, 0.3)
    else:  # double
        bed(0.4, 1.6)
        top = nightstand(1.65, 1.72)
        lamp(1.65, 1.72, top)
        key(1.65, 1.62, top)
        top2 = nightstand(-0.85, 1.72)
        lamp(-0.85, 1.72, top2)
        rug(0.4, -0.6, 1.3, 0.8)
        plant(-1.6, -1.55)
        plant(1.75, -1.4) if False else None
    art()


def main():
    a = dio.args()
    dio.reset()
    build(a.variant)
    h = int(a.size * 0.75)
    dio.setup(a.size, h, a.samples)
    n = a.frames
    for i in range(n):
        if a.only >= 0 and i != a.only:
            continue
        az = 18 + 54 * (i / max(n - 1, 1))
        import bpy
        for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
            bpy.data.objects.remove(o, do_unlink=True)
        dio.camera((0, 0, 1.0), 14, az, 29, ortho_scale=6.3)
        dio.render(os.path.join(a.out, f"room_{a.variant}_{i:02d}.png"))
    print("AZ_DONE stay_room", a.variant)


main()
