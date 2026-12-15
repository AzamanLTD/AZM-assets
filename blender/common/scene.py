"""Shared scene helpers: argument parsing, model loading, camera, render setup.

Every script in blender/ is run as
    blender -b [model.blend] -P script.py -- <script args>
and uses these helpers so cameras, sizes and colour handling are identical.
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

# Fixed camera convention shared by every asset (see lighting.py).
CAM_AZIMUTH_DEG = 30.0    # rotation of the camera around the object, from the front (-Y axis)
CAM_ELEVATION_DEG = 24.0  # camera height angle above the ground plane


def script_args():
    """Arguments after the first '--' on the command line."""
    argv = sys.argv
    return argv[argv.index("--") + 1:] if "--" in argv else []


def parser(description):
    p = argparse.ArgumentParser(description=description, prog="blender -b -P script.py --")
    p.add_argument("--model", help=".blend to open (omit if blender was started with the .blend)")
    p.add_argument("--out", default="out", help="output folder (created if missing)")
    p.add_argument("--name", help="asset name (default: model file name)")
    p.add_argument("--size", type=int, default=256, help="square render size in px")
    p.add_argument("--samples", type=int, default=16, help="samples (EEVEE/Cycles)")
    return p


def open_model(path):
    if path:
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path))
    return bpy.context.scene


def asset_name(args):
    if args.name:
        return args.name
    src = args.model or bpy.data.filepath
    return os.path.splitext(os.path.basename(src))[0] or "asset"


def asset_meshes(scene=None):
    """Meshes that belong to the asset: every visible mesh object in the scene."""
    scene = scene or bpy.context.scene
    return [o for o in scene.objects if o.type == "MESH" and not o.hide_render]


def remove_rig(scene=None):
    """Delete cameras and lights a model file may carry; the shared rig replaces them."""
    scene = scene or bpy.context.scene
    for o in list(scene.objects):
        if o.type in {"CAMERA", "LIGHT"}:
            bpy.data.objects.remove(o, do_unlink=True)


def bounds(objs):
    """World-space centre and bounding-sphere radius of a set of objects."""
    pts = []
    for o in objs:
        pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centre = (lo + hi) / 2
    radius = max((p - centre).length for p in pts)
    return centre, radius, lo, hi


def make_camera(scene, centre, radius, ortho=True, fov_deg=28.0, azimuth_deg=None, elevation_deg=None):
    """Camera on the fixed azimuth/elevation looking at `centre`, framing the bounding sphere.

    `azimuth_deg` / `elevation_deg` override the shared angles for the few assets that need a
    higher view (the cutaway seat turntables); every other asset keeps the defaults."""
    cam_data = bpy.data.cameras.new("AzCamera")
    cam = bpy.data.objects.new("AzCamera", cam_data)
    scene.collection.objects.link(cam)
    az = math.radians(CAM_AZIMUTH_DEG if azimuth_deg is None else azimuth_deg)
    el = math.radians(CAM_ELEVATION_DEG if elevation_deg is None else elevation_deg)
    if ortho:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = radius * 2.0 * 1.08
        dist = radius * 6.0
    else:
        cam_data.type = "PERSP"
        cam_data.angle = math.radians(fov_deg)
        dist = radius * 1.08 / math.sin(cam_data.angle / 2)
    direction = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = centre + direction * dist
    look = (centre - cam.location).normalized()
    cam.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
    cam_data.clip_start = max(dist - radius * 3, 0.001)
    cam_data.clip_end = dist + radius * 3
    scene.camera = cam
    return cam


def setup_render(scene, size, samples, engine="BLENDER_EEVEE", transparent=True):
    r = scene.render
    r.resolution_x = r.resolution_y = size
    r.resolution_percentage = 100
    r.film_transparent = transparent
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    r.image_settings.color_depth = "8"
    r.image_settings.compression = 15
    set_engine(scene, engine, samples)


def set_engine(scene, engine, samples):
    scene.render.engine = engine
    if engine == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
        scene.cycles.use_adaptive_sampling = True
    else:
        scene.eevee.taa_render_samples = samples


def color_standard(scene):
    """sRGB output, no filmic/AgX tone mapping: colours land in the PNG as authored."""
    v = scene.view_settings
    v.view_transform = "Standard"
    v.look = "None"
    v.exposure = 0.0
    v.gamma = 1.0


def color_raw(scene):
    """Data output: values are written to the PNG untouched (normals, AO)."""
    v = scene.view_settings
    v.view_transform = "Raw"
    v.look = "None"
    v.exposure = 0.0
    v.gamma = 1.0


def hex_to_linear(hex_str):
    h = hex_str.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [(x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, 1.0)
