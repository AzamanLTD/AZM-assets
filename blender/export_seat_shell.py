"""Export the original upper body in the same metre coordinates as the seat turntable."""

import os
import sys
import json
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import scene as sc


def export(folder):
    name = os.path.basename(folder)
    scene = sc.open_model(
        os.path.join(os.path.dirname(__file__), "models", name + ".blend")
    )
    meshes = [o for o in scene.objects if o.type == "MESH"]
    body = next(o for o in meshes if o.name.lower().endswith("body"))
    centre = sc.bounds([body])[0]
    front = sc.bounds(
        [o for o in meshes if any(k in o.name.lower() for k in ("grille", "head"))]
    )[0]
    sign = 1 if front.y > centre.y else -1

    def local(p):
        return Vector(((p.y - centre.y) * sign, (centre.x - p.x) * sign, p.z))

    faces = []
    for o in meshes:
        kind = (
            "body"
            if o == body
            else "glass"
            if "win" in o.name.lower() or "glass" in o.name.lower()
            else None
        )
        if kind is None:
            continue
        vertices = [local(o.matrix_world @ v.co) for v in o.data.vertices]
        for f in o.data.polygons:
            points = [vertices[i] for i in f.vertices]
            normal = (points[1] - points[0]).cross(points[2] - points[0]).normalized()
            mid = sum(points, Vector()) / len(points)
            radial = mid - Vector((0, 0, centre.z))
            if normal.dot(radial) < 0:
                normal.negate()
            if kind == "glass":
                if (
                    min((points[i] - points[i - 1]).length for i in range(len(points)))
                    < 0.055
                ):
                    continue
                if (mid - sum(vertices, Vector()) / len(vertices)).dot(normal) <= 0:
                    continue
            if max(p.z for p in points) <= 0.56:
                continue

            def row(p):
                return [round(v, 4) for v in p]

            faces.append([kind, row(normal), *[row(p) for p in points]])
    print(name, len(faces))
    with open(os.path.join(folder, "shell.json"), "w") as out:
        json.dump(faces, out, separators=(",", ":"))


for folder in sc.script_args():
    export(os.path.abspath(folder))
