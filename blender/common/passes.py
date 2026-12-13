"""Albedo / normal / ambient-occlusion passes for the app's relight shader (az_lit.frag).

Passes are rendered one at a time with unlit emission materials (no light rig needed), through the
view layer, then written as separate PNGs and as one packed sheet.

Files written for asset <name> into <out>/<name>/ :

  <name>_albedo.png   RGBA 8-bit. RGB = diffuse colour, sRGB encoded, no lighting. A = coverage.
  <name>_normal.png   RGBA 8-bit, LINEAR (data). RGB = camera-space normal * 0.5 + 0.5.
                      x = right, y = up, z = toward the viewer. A = coverage.
                      A surface facing the camera is (0.5, 0.5, 1.0) = rgb(128,128,255).
                      Decode: n = rgb * 2 - 1 (then normalise).
  <name>_ao.png       RGBA 8-bit, LINEAR. R = G = B = ambient occlusion, 1 = open, 0 = fully occluded.
                      A = coverage.
  <name>_sheet.png    The three above side by side in one image, (3 * size) x size:
                      tile 0 (x 0..size)        albedo
                      tile 1 (x size..2*size)   normal
                      tile 2 (x 2*size..3*size) ao
                      Tile rows are top-to-bottom like any PNG. Alpha is identical in each tile.
  manifest.json       size, file names, tile order, encodings, light convention.

Relight in the shader, with L = direction from surface toward the light in camera space:
  lit = albedo.rgb * (ambient + key * max(dot(n, L), 0.0)) * mix(1.0, ao, aoStrength)
Colours are premultiplied-free (straight alpha). Pass-through of alpha is what masks the sprite.
"""
import contextlib
import json
import os

import bpy
import numpy as np

from . import scene as sc
from .lighting import KEY_DIR_CAMERA

PASS_ORDER = ("albedo", "normal", "ao")


# ---------------------------------------------------------------- material swaps

def _emission_material(name, build):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    build(nt, em)
    return mat


def _normal_material():
    def build(nt, em):
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        vt = nt.nodes.new("ShaderNodeVectorTransform")
        vt.vector_type = "NORMAL"
        vt.convert_from = "WORLD"
        vt.convert_to = "CAMERA"
        # Blender's camera space has the view looking down -z and (as measured) hands back a surface
        # facing the camera as -z; flip z so the sprite convention is +z toward the viewer.
        flip = nt.nodes.new("ShaderNodeVectorMath")
        flip.operation = "MULTIPLY"
        flip.inputs[1].default_value = (1.0, 1.0, -1.0)
        madd = nt.nodes.new("ShaderNodeVectorMath")
        madd.operation = "MULTIPLY_ADD"
        madd.inputs[1].default_value = (0.5, 0.5, 0.5)
        madd.inputs[2].default_value = (0.5, 0.5, 0.5)
        nt.links.new(geo.outputs["Normal"], vt.inputs["Vector"])
        nt.links.new(vt.outputs["Vector"], flip.inputs[0])
        nt.links.new(flip.outputs["Vector"], madd.inputs[0])
        nt.links.new(madd.outputs["Vector"], em.inputs["Color"])
    return _emission_material("AzPassNormal", build)


def _ao_material(distance):
    def build(nt, em):
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.inputs["Distance"].default_value = distance
        ao.samples = 16
        ao.only_local = False
        nt.links.new(ao.outputs["AO"], em.inputs["Color"])
    return _emission_material("AzPassAO", build)


def _albedo_copy(src):
    """Copy of a surface material that emits its own base colour (no lighting)."""
    mat = bpy.data.materials.new("AzAlbedo_" + src.name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    colour = (0.8, 0.8, 0.8, 1.0)
    if src.use_nodes:
        pb = next((n for n in src.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if pb is not None:
            sock = pb.inputs["Base Color"]
            if sock.is_linked:
                # rebuild the upstream node chain is out of scope: copy the source tree and re-wire
                return _albedo_from_linked(src)
            colour = tuple(sock.default_value)
    else:
        colour = tuple(src.diffuse_color)
    em.inputs["Color"].default_value = colour
    return mat


def _albedo_from_linked(src):
    mat = src.copy()
    mat.name = "AzAlbedo_" + src.name
    nt = mat.node_tree
    pb = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(pb.inputs["Base Color"].links[0].from_socket, em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


@contextlib.contextmanager
def swapped_materials(objs, mode, ao_distance=0.5):
    """Temporarily replace every material slot on `objs` with the pass material for `mode`."""
    saved = []
    created = []
    shared = None
    if mode == "normal":
        shared = _normal_material()
        created.append(shared)
    elif mode == "ao":
        shared = _ao_material(ao_distance)
        created.append(shared)
    albedo_cache = {}
    try:
        for o in objs:
            if not o.material_slots:
                o.data.materials.append(None)
            for slot in o.material_slots:
                saved.append((slot, slot.material))
                if mode == "albedo":
                    src = slot.material
                    if src is None:
                        src = bpy.data.materials.new("AzDefault")
                        created.append(src)
                    if src not in albedo_cache:
                        albedo_cache[src] = _albedo_copy(src)
                        created.append(albedo_cache[src])
                    slot.material = albedo_cache[src]
                else:
                    slot.material = shared
        yield
    finally:
        for slot, mat in saved:
            slot.material = mat
        for m in created:
            bpy.data.materials.remove(m)


# ---------------------------------------------------------------- rendering

def _render_to_array(scene, path):
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = "Non-Color"  # read the PNG bytes as they are
    w, h = img.size
    arr = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(arr)
    bpy.data.images.remove(img)
    return arr.reshape(h, w, 4)  # row 0 = bottom (Blender convention)


def render_passes(scene, objs, tmp_dir, ao_distance, ao_engine="CYCLES", ao_samples=32, samples=16):
    """Return dict name -> float32 array (h, w, 4), bottom-up rows, values 0..1 as stored in the PNG."""
    os.makedirs(tmp_dir, exist_ok=True)
    result = {}
    base_engine = scene.render.engine
    for mode in PASS_ORDER:
        if mode == "albedo":
            sc.color_standard(scene)
            sc.set_engine(scene, base_engine, samples)
        elif mode == "normal":
            sc.color_raw(scene)
            sc.set_engine(scene, base_engine, samples)
        else:
            sc.color_raw(scene)
            sc.set_engine(scene, ao_engine, ao_samples)
        with swapped_materials(objs, mode, ao_distance):
            result[mode] = _render_to_array(scene, os.path.join(tmp_dir, f"_{mode}.png"))
    sc.set_engine(scene, base_engine, samples)
    return result


# ---------------------------------------------------------------- writing

def _save_array(arr, path):
    h, w, _ = arr.shape
    img = bpy.data.images.new("az_out", w, h, alpha=True, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    img.alpha_mode = "STRAIGHT"
    img.pixels.foreach_set(np.clip(arr, 0, 1).ravel())
    img.file_format = "PNG"
    img.filepath_raw = path
    img.save()
    bpy.data.images.remove(img)


def write_pass_files(passes, out_dir, name, size, extra_manifest=None):
    """Write the separate PNGs, the packed sheet and manifest.json; return the manifest dict."""
    os.makedirs(out_dir, exist_ok=True)
    alpha = passes["albedo"][..., 3]
    arrays = {}
    for mode in PASS_ORDER:
        a = passes[mode].copy()
        a[..., 3] = alpha
        if mode == "ao":
            g = a[..., 0:1]
            a[..., 0:3] = np.repeat(g, 3, axis=2)
        arrays[mode] = a
        _save_array(a, os.path.join(out_dir, f"{name}_{mode}.png"))
    sheet = np.concatenate([arrays[m] for m in PASS_ORDER], axis=1)
    _save_array(sheet, os.path.join(out_dir, f"{name}_sheet.png"))
    manifest = {
        "name": name,
        "kind": "lit_sprite",
        "size": size,
        "files": {m: f"{name}_{m}.png" for m in PASS_ORDER} | {"sheet": f"{name}_sheet.png"},
        "sheet": {"width": size * 3, "height": size, "tiles": list(PASS_ORDER),
                  "tile_width": size, "tile_height": size, "layout": "horizontal, left to right"},
        "channels": {
            "albedo": "RGB diffuse colour, sRGB encoded, unlit; A coverage (straight alpha)",
            "normal": "RGB = camera-space normal * 0.5 + 0.5, linear data; x right, y up, z toward viewer",
            "ao": "R=G=B ambient occlusion, linear, 1 = open 0 = occluded; A coverage",
        },
        "colour_space": {"albedo": "sRGB", "normal": "linear data", "ao": "linear data"},
        "light_convention": {
            "space": "camera (x right, y up, z toward viewer)",
            "baseline_key_dir_to_light": [round(c, 4) for c in KEY_DIR_CAMERA],
            "camera": "orthographic, azimuth 30 deg, elevation 24 deg (see common/scene.py)",
            "relight": "lit = albedo * (ambient + key * max(dot(n, L), 0)) * mix(1, ao, aoStrength)",
        },
        "image_origin": "top-left (standard PNG)",
    }
    if extra_manifest:
        manifest.update(extra_manifest)
    with open(os.path.join(out_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    return manifest
