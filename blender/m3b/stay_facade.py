"""STAY: the hotel facade hero, a low-poly three-storey hotel on a transparent background.

  blender -b --factory-startup -P blender/m3b/stay_facade.py -- --size 720 --out out/m3b/stay

The sky, sun and clouds are painted live by the app behind this image, so it stays a cut-out.
No sign text is baked in: the hotel's own name is set by the app.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dio  # noqa: E402
from dio import mat, bbox, cyl, sphere  # noqa: E402

TEAL, TEAL_D = "#0E9AA7", "#0A6E78"


def palm(x, y, h, lean=0.0):
    import math
    cyl(0.14, h, (x, y, h / 2), mat("#8A5E3B", 0.8), verts=14, r2=0.09)
    leaf = mat("#2F9A4F", 0.8)
    for k in range(8):
        a = k * math.tau / 8
        o = sphere(1, (x + math.cos(a) * 0.75, y + math.sin(a) * 0.75, h + 0.05 - 0.1 * (k % 2)), leaf,
                   scale=(0.8, 0.16, 0.07))
        o.rotation_euler = (0, 0, a)


def main():
    a = dio.args()
    dio.reset()
    wall, band, glass = mat("#FBF5EA", 0.9), mat(TEAL, 0.8), mat("#9FD8E2", 0.2, emit=0.55)
    white = mat("#FFFFFF", 0.7)
    # ground slab
    bbox(-5.5, -4.2, -0.12, 5.5, 3.5, 0, mat("#E5D8BE", 0.9), 0.01)
    bbox(-5.5, -4.2, 0, 5.5, -3.2, 0.06, mat("#C9BEA6", 0.9), 0.0)
    # main block (x -4..4, y 0..2.2, z 0..7.6), three floors of 2.4
    bbox(-4, 0, 0, 4, 2.4, 7.6, wall, 0.02)
    bbox(-4.05, -0.02, 7.6, 4.05, 2.45, 7.85, band, 0.02)  # roof band
    bbox(-4.05, -0.02, 2.55, 4.05, 0.0 + 0.02, 2.75, white, 0.0)
    # wings
    bbox(-5.0, -0.6, 0, -4, 1.9, 4.9, wall, 0.02)
    bbox(4, -0.6, 0, 5.0, 1.9, 4.9, wall, 0.02)
    bbox(-5.05, -0.62, 4.9, -3.95, 1.95, 5.1, band, 0.02)
    bbox(3.95, -0.62, 4.9, 5.05, 1.95, 5.1, band, 0.02)
    # windows + balconies on floors 2 and 3
    for fl, z0 in enumerate((2.95, 5.35)):
        for i in range(6):
            x = -3.3 + i * 1.32
            bbox(x - 0.42, -0.04, z0, x + 0.42, 0.03, z0 + 1.35, white, 0.01)
            bbox(x - 0.36, -0.06, z0 + 0.06, x + 0.36, 0.0, z0 + 1.29, glass, 0.0).visible_shadow = False
            bbox(x - 0.5, -0.5, z0 - 0.05, x + 0.5, 0.0, z0 + 0.03, white, 0.01)
            bbox(x - 0.5, -0.5, z0 + 0.03, x + 0.5, -0.46, z0 + 0.5, mat("#D7F0F3", 0.2, 0.0, emit=0.15), 0.0)
        if fl == 0:
            pass
    for wx in (-4.5, 4.5):
        for z0 in (0.95, 3.1):
            bbox(wx - 0.32, -0.64, z0, wx + 0.32, -0.58, z0 + 1.2, glass, 0.0)
    # ground floor entrance: glass doors under a teal canopy
    bbox(-1.6, -0.08, 0, 1.6, 0.04, 2.3, glass, 0.0)
    bbox(0.0 - 0.03, -0.1, 0, 0.03, 0.06, 2.3, white, 0.0)
    bbox(-2.2, -1.9, 2.45, 2.2, 0.1, 2.75, band, 0.04)
    for x in (-2.0, 2.0):
        bbox(x - 0.08, -1.8, 0, x + 0.08, -1.64, 2.45, white, 0.01)
    bbox(-2.2, -1.9, 2.75, 2.2, -1.82, 3.3, mat(TEAL_D, 0.8), 0.02)  # fascia where the name is set by the app
    # door mat and steps
    bbox(-1.2, -1.7, 0, 1.2, -0.1, 0.08, mat("#D2C7AF", 0.9), 0.01)
    bbox(-0.9, -1.0, 0.08, 0.9, -0.5, 0.11, mat(TEAL, 0.9), 0.0)
    # planters, palms, cars-free forecourt
    palm(-5.3, -2.2, 4.6, 0.12)
    palm(5.4, -2.0, 3.8, -0.12)
    for x in (-3.2, 3.2):
        cyl(0.3, 0.45, (x, -1.2, 0.22), mat("#F3ECDD", 0.6), verts=24)
        sphere(0.38, (x, -1.2, 0.7), mat("#3F9A52", 0.85))
    # rooftop pool deck hint
    bbox(-1.8, 0.4, 7.85, 1.8, 2.0, 7.95, mat("#7FD3DE", 0.2, emit=0.4), 0.0)
    bbox(-1.9, 0.3, 7.85, 1.9, 2.1, 7.9, white, 0.0)
    dio.setup(a.size, int(a.size * 0.78), a.samples, sun_dir=(0.5, -0.6, -0.65))
    dio.camera((0, -0.4, 4.1), 30, 24, 10, ortho_scale=15.5)
    dio.render(os.path.join(a.out, "facade.png"))
    print("AZ_DONE stay_facade")


main()
