"""The one studio light rig. Every Azaman asset is lit with this, so assets match.

Rig is defined in CAMERA space and parented to the camera, so it never changes
relative to the view no matter the model or turntable angle.

  Key   : soft area light, upper left, in front          (warm white)
  Fill  : large dim area light, right, low               (cool white)
  Rim   : narrow area light, behind and above            (white)
  World : flat neutral grey ambient

Light convention shared with the app (az_lit.frag): the baseline "key" direction,
pointing FROM the surface TOWARD the light, in camera space
(x right, y up, z toward the viewer) is KEY_DIR_CAMERA. The app rotates this
vector with AzLight (time of day + tilt) and relights the albedo/normal/AO passes.
"""
import bpy
from mathutils import Vector

KEY_DIR_CAMERA = Vector((-0.45, 0.62, 0.64)).normalized()


def _area(scene, cam, name, dir_cam, dist_from_centre, centre_cam, size, energy, color):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "DISK"
    data.size = size
    data.energy = energy
    data.color = color
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.parent = cam
    # camera space: x right, y up, camera looks down -z. Aim every light at the asset centre.
    obj.location = centre_cam + Vector(dir_cam).normalized() * dist_from_centre
    aim = (centre_cam - obj.location).normalized()
    obj.rotation_euler = aim.to_track_quat("-Z", "Y").to_euler()
    return obj


def add_studio_rig(scene, cam, centre, radius):
    """Add key/fill/rim + world for an asset framed by `cam` (bounding sphere `centre`, `radius`)."""
    centre_cam = Vector((0, 0, -(cam.location - centre).length))
    r = max(radius, 0.01)
    k = (r * 3.0) ** 2  # watts scale with distance squared: brightness is size independent
    lights = [
        _area(scene, cam, "Key", KEY_DIR_CAMERA, r * 3.0, centre_cam, r * 2.6, 60 * k, (1.0, 0.96, 0.9)),
        _area(scene, cam, "Fill", (0.75, 0.15, 0.65), r * 3.5, centre_cam, r * 4.0, 20 * k, (0.9, 0.95, 1.0)),
        _area(scene, cam, "Rim", (0.2, 0.55, -0.8), r * 3.0, centre_cam, r * 1.4, 50 * k, (1.0, 1.0, 1.0)),
    ]
    world = scene.world or bpy.data.worlds.new("AzWorld")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.55, 0.56, 0.58, 1.0)
    bg.inputs["Strength"].default_value = 0.35
    return lights
