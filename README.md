# AZM-assets

Source and generated art for Azaman: Blender models and render scripts, Rive sources, and the generated images
and GLBs the app and the business/admin portals use. Designers work here without touching app code.

## Layout

```
blender/
  common/lighting.py   one fixed studio light rig, so every asset matches
  common/passes.py     albedo + normal + AO passes, packed sheet, manifest
  common/scene.py      args, camera, render and colour setup
  render_lit_sprite.py single object -> pass images + sheet + manifest.json
  render_turntable.py  --model --frames N --size --livery "#hex" --logo path
  render_seat_turntable.py  cutaway turntable for the Ride seat picker (tools/run_seat3d.sh renders all five)
  export_glb.py        lean GLB for the portal, optional baked AO
  make_proof_models.py generates blender/models/*.blend (pouch, seal, table)
  models/*.blend       source models (Git LFS)
  README.md            channel layout and light convention for the app shader
rive/                  source .riv files and view-model notes (ONBOARDING_RIVE.md, LOADERS_RIVE.md)
out/                   generated. Never edit by hand
  proofs/              pipeline proofs with a README listing commands and timings
tools/publish.py       copy selected out/ files into an app or portal checkout (dry-run by default)
tools/run_proofs.sh    regenerate out/proofs and print timings
ORIGINS.md             where every outside asset or code came from
CLAUDE.md              standing rules for sessions in this repo
```

## Run

Blender 5.3 (tested 5.3.1). Headless, no GPU needed:

```
blender -b blender/models/pouch.blend -P blender/render_lit_sprite.py -- --size 256 --out out/proofs
blender -b blender/models/pouch.blend -P blender/render_turntable.py -- --frames 36 --size 512 --livery "#E31B23" --out out/hero
blender -b blender/models/table.blend -P blender/export_glb.py -- --out out/proofs --bake-ao
blender -b --factory-startup -P blender/make_proof_models.py
```

Use EEVEE for stylised assets and Cycles (CPU, denoised, 32 to 64 samples) for hero assets. Keep test
renders at 256 px. `tools/run_proofs.sh` regenerates all proofs.

## How assets reach the app and portal

1. Generate into `out/`, review the images, commit (LFS).
2. `python tools/publish.py --target <checkout> --kind app|portal <path under out/>` (dry-run), then add
   `--apply`. The app gets `assets/azm-assets/`, the portal `public/assets/azm-assets/`.
3. In that repo, review `git status`, open a pull request. Asset changes are reviewed like code.
4. The app's `az_lit.frag` relights the sprite passes (layout in `blender/README.md`); the portal loads the GLB
   in AzStage. Compression (meshopt, KTX2, WebP) is a later step at publish time.

Git LFS: run `git lfs install` once per clone. Committing works without it, but large binaries are then
stored as ordinary blobs.

## Brand rule
Every branded asset is built from the real three-tier Azaman mark (`AZM-frontend/assets/brand/azaman_mark.svg`). Never draw a substitute emblem. The Seal's default colour is Azaman blue `#0A499E`; the app passes a store's own colour when the store has set a theme.
