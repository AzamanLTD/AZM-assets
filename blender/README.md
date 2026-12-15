# blender/

Headless Blender pipeline (tested with Blender 5.3.1). Everything runs as
`blender -b [model.blend] -P script.py -- <args>`; nothing needs a window or a GPU
(EEVEE works on the laptop's integrated graphics, Cycles runs on the CPU).

| File | What it does |
|---|---|
| `common/scene.py` | argument parsing, model loading, the fixed camera (azimuth 30 deg, elevation 24 deg), render and colour setup |
| `common/lighting.py` | the one studio light rig (key, fill, rim, neutral world), parented to the camera |
| `common/passes.py` | albedo / normal / AO passes, PNG writing, packed sheet, `manifest.json` |
| `render_lit_sprite.py` | one object to pass images + sheet + manifest |
| `render_turntable.py` | numbered frames + manifest, optional `--livery` / `--logo` |
| `render_seat_turntable.py` | cutaway turntable of a passenger vehicle for the Ride seat picker: body cut at belt height and hollowed, orthographic camera at 46 deg, 36 frames, `manifest.json` with the projection and the cabin floor so the app can draw seats into it exactly |
| `export_glb.py` | lean GLB for the portal, optional baked AO |
| `make_proof_models.py` | generates `models/pouch.blend`, `seal.blend`, `table.blend` |

## Lit sprite channel layout (for `az_lit.frag` and `AzLitImage`)

`render_lit_sprite.py` writes into `out/<dir>/<name>/`:

| File | Content | Colour space |
|---|---|---|
| `<name>_albedo.png` | RGB = diffuse colour with no lighting. A = coverage (straight, not premultiplied) | sRGB |
| `<name>_normal.png` | RGB = camera-space normal `* 0.5 + 0.5`. x right, y up, **z toward the viewer**. A = coverage | linear data |
| `<name>_ao.png` | R = G = B = ambient occlusion, **1 = open, 0 = occluded**. A = coverage | linear data |
| `<name>_sheet.png` | the three images side by side, `3*size x size`: tile 0 albedo, tile 1 normal, tile 2 AO. Alpha is identical in all tiles | as above, per tile |
| `manifest.json` | size, file names, tile order, channel notes, light convention | - |

Rules the shader must follow:

* Decode the normal with `n = normalize(rgb * 2.0 - 1.0)`. A surface facing the camera is
  `rgb(128, 128, 255)`.
* Do **not** sRGB-decode the normal or AO tiles; load them as linear data. Only the albedo tile is sRGB.
* Light vector `L` points from the surface toward the light, in the same camera space.
  The baseline key direction (`KEY_DIR_CAMERA`, also in the manifest) is about `(-0.45, 0.62, 0.64)`
  normalised, i.e. upper left, in front. `AzLight` rotates it by time of day and tilt.
* Suggested relight: `lit = albedo * (ambient + key * max(dot(n, L), 0.0)) * mix(1.0, ao, aoStrength)`.
* The camera is orthographic, so no perspective correction is needed. Image origin is top-left.
* Lite tier: use `<name>_albedo.png` alone, or a pre-lit still, with no shader.
* Alpha is straight. Normals on antialiased edge pixels are blended with the empty background; mask
  with alpha before using them.

PNG is written by default; the app/portal publish step may convert to WebP (Blender can also write WebP).

## Turntable

`out/<dir>/<name>_turntable/<name>_0000.png ...` and `manifest.json` (`frames`, `size`, `pattern`,
`degrees_per_frame`). Frames rotate counter-clockwise seen from above. Frame 0 is the model as built.
Livery: materials named `*livery*` (or with custom property `livery`) get the colour. Logo: materials
named `*logo*` get the image as base colour and alpha.

## GLB

`export_glb.py` keeps materials as plain PBR factors, no textures. `--bake-ao` bakes AO into a vertex
colour attribute (`COLOR_0`) which the portal multiplies in. Meshopt and KTX2 compression are a later
publish step, not done here: `gltf-transform optimize in.glb out.glb --compress meshopt --texture-compress ktx2`.

## Rig and engines

* Passes use unlit emission, so they do not depend on the rig. AO is rendered with Cycles (CPU, denoised).
* Turntables use the rig, EEVEE by default (`--engine CYCLES` for hero assets).
* Test renders: 256 px and at most 32 samples.

## Ride seat turntables (`render_seat_turntable.py`, `tools/run_seat3d.sh`)

`tools/run_seat3d.sh` renders sedan_corolla, mpv_voxy, van_hiace, van_h1 and van_sprinter into
`out/seat3d/<name>/<name>_NNNN.webp` plus `manifest.json` (about 1.3 MB for all five). The app does not bake seats into
the pictures: it draws them from the trip's seat data over the frame. That works because the camera is orthographic and
the manifest states the projection:

* car frame: origin on the ground under the body centre, +x forward, +y to the vehicle's left, +z up;
* frame `i` is the vehicle turned `i * degrees_per_frame` degrees counter-clockwise seen from above; frame 0 faces
  screen right and the camera sees its right side;
* screen right = world X; screen up = world Y * sin(elevation) + (z - `image_centre_height_m`) * cos(elevation);
  `world_units_across_width` metres span the frame width;
* `cabin_x_m` / `cabin_y_m` / `cabin_floor_z_m` give the open cabin floor, `belt_z_m` the rim height.

The shell is one neutral blue-grey (`--paint`) so the app's own colours sit around it. Glass, pillars, mirrors and
stripes above the cut are removed on purpose.
