#!/usr/bin/env bash
# Regenerate everything in out/proofs and print wall-clock time per asset. Run from the repo root.
# BLENDER can be overridden:  BLENDER=/path/to/blender tools/run_proofs.sh
set -e
B="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
OUT=out/proofs
rm -rf "$OUT"; mkdir -p "$OUT"
t() { local s=$(date +%s); "$@" >/dev/null 2>"$OUT/.err" || { cat "$OUT/.err"; exit 1; }; echo "$(( $(date +%s) - s ))s  $LABEL"; }
LABEL="models (3 .blend files)"; t "$B" -b --factory-startup -P blender/make_proof_models.py
for m in pouch seal table; do
  LABEL="lit sprite $m 256px"; t "$B" -b blender/models/$m.blend -P blender/render_lit_sprite.py -- --size 256 --samples 16 --out $OUT
done
LABEL="turntable pouch 12f 256px livery"; t "$B" -b blender/models/pouch.blend -P blender/render_turntable.py -- --frames 12 --size 256 --samples 16 --livery "#1E5AA8" --out $OUT
LABEL="glb table baked AO"; t "$B" -b blender/models/table.blend -P blender/export_glb.py -- --out $OUT --bake-ao --samples 16
rm -f "$OUT/.err"
