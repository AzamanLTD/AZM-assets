"""Shared helpers for the milestone M3b vertical dioramas (Stay, Eat, Shop).

Run any script in this folder headless:

  blender -b --factory-startup -P blender/m3b/stay_room.py -- --variant double --frames 12 --out out/m3b/stay

Every scene uses one sun (the One Sun key: upper left, in front, warm), a soft neutral
world and the Standard colour transform, so brand colours land in the image as authored.
Units: 1 unit = 1 metre. Objects sit on z = 0.
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

# Azaman vertical palette (from the plan).
EAT = "#E4572E"
SHOP = "#7B5CD6"
STAY = "#0E9AA7"
RIDE = "#2F9E5B"
FUEL = "#E0A100"


def args(extra=None):
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="out/m3b")
    p.add_argument("--size", type=int, default=320)
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--frames", type=int, default=12)
    p.add_argument("--variant", default="double")
    p.add_argument("--only", type=int, default=-1, help="render only this frame index (test)")
    if extra:
        extra(p)
    return p.parse_args(argv)


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


_mats = {}


def reset():
    _mats.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def mat(hexcol, rough=0.6, metal=0.0, emit=0.0, name=None, alpha=1.0):
    key = (hexcol, rough, metal, emit, alpha)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name or f"m_{hexcol}_{len(_mats)}")
    m.use_nodes = True
    pb = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = lin(hexcol)
    pb.inputs["Base Color"].default_value = c
    pb.inputs["Roughness"].default_value = rough
    pb.inputs["Metallic"].default_value = metal
    if emit:
        pb.inputs["Emission Color"].default_value = c
        pb.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        pb.inputs["Alpha"].default_value = alpha
    m.diffuse_color = c
    _mats[key] = m
    return m


def _fin(o, m, bevel, smooth=True):
    o.data.materials.append(m)
    bpy.context.view_layer.objects.active = o
    if bevel:
        md = o.modifiers.new("b", "BEVEL")
        md.width = bevel
        md.segments = 3
        md.limit_method = "ANGLE"
        bpy.ops.object.modifier_apply(modifier=md.name)
    if smooth:
        bpy.ops.object.shade_smooth()
    return o


def box(size, loc, m, bevel=0.02, rot=(0, 0, 0)):
    """Axis box; `loc` is the CENTRE, `size` is (x, y, z)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return _fin(o, m, min(bevel, min(size) / 2.2) if bevel else 0)


def bbox(x0, y0, z0, x1, y1, z1, m, bevel=0.02, rot=(0, 0, 0)):
    """Box from two corners."""
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bevel, rot)


def cyl(r, h, loc, m, verts=40, rot=(0, 0, 0), bevel=0.0, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.active_object
    return _fin(o, m, bevel)


def sphere(r, loc, m, scale=(1, 1, 1), seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.active_object
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return _fin(o, m, 0)


def torus(R, r, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot,
                                     major_segments=40, minor_segments=14)
    return _fin(bpy.context.active_object, m, 0)


def plane(size, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    return _fin(o, m, 0, smooth=False)


def setup(size_x, size_y, samples, transparent=True, sun_energy=4.0, sun_dir=(0.55, -0.35, -0.75),
          world_hex="#FFF6EA", world_strength=0.55, fill=True):
    """Render + colour + the One Sun and a soft world. Returns the scene."""
    sc = bpy.context.scene
    r = sc.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.resolution_percentage = size_x, size_y, 100
    r.film_transparent = transparent
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    sc.eevee.taa_render_samples = samples
    for attr in ("use_raytracing", "use_shadows"):
        if hasattr(sc.eevee, attr):
            try:
                setattr(sc.eevee, attr, True)
            except Exception:
                pass
    v = sc.view_settings
    v.view_transform = "Standard"
    v.look = "None"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = lin(world_hex)
    bg.inputs["Strength"].default_value = world_strength
    sd = bpy.data.lights.new("OneSun", "SUN")
    sd.energy = sun_energy
    sd.angle = math.radians(6)
    sd.color = (1.0, 0.95, 0.86)
    so = bpy.data.objects.new("OneSun", sd)
    sc.collection.objects.link(so)
    so.rotation_euler = Vector(sun_dir).to_track_quat("-Z", "Y").to_euler()
    if fill:
        fd = bpy.data.lights.new("Fill", "AREA")
        fd.energy = 180
        fd.size = 6
        fd.color = (0.88, 0.94, 1.0)
        fo = bpy.data.objects.new("Fill", fd)
        sc.collection.objects.link(fo)
        fo.location = (4, -6, 5)
        fo.rotation_euler = (-Vector((4, -6, 5))).to_track_quat("-Z", "Y").to_euler()
    return sc


def camera(centre, dist, az_deg, el_deg, ortho_scale=None, fov=30.0):
    """Camera on a sphere around `centre`. az 0 = from -Y looking +Y; positive az moves toward +X."""
    cd = bpy.data.cameras.new("cam")
    if ortho_scale:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    else:
        cd.angle = math.radians(fov)
    cd.clip_start, cd.clip_end = 0.1, 100
    co = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(co)
    az, el = math.radians(az_deg), math.radians(el_deg)
    c = Vector(centre)
    co.location = c + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
    co.rotation_euler = (c - co.location).normalized().to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = co
    return co


def project(co, point):
    """Normalised (0..1, origin top-left) image position of a world point for camera `co`."""
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    v = world_to_camera_view(bpy.context.scene, co, Vector(point))
    return round(v.x, 4), round(1.0 - v.y, 4)


def render(path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    bpy.context.scene.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
