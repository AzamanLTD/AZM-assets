#!/usr/bin/env bash
# Regenerates the Ride seat-picker turntables: out/seat3d/<vehicle>/<vehicle>_NNNN.webp + manifest.json.
# Needs Blender 5.3 (BLENDER env var or on PATH) and ffmpeg with libwebp. PNG frames are temporary.
set -euo pipefail
cd "$(dirname "$0")/.."
BLENDER="${BLENDER:-blender}"
FRAMES="${FRAMES:-36}"
WIDTH="${WIDTH:-320}"
QUALITY="${QUALITY:-72}"
VEHICLES=(sedan_corolla mpv_voxy van_hiace van_h1 van_sprinter)
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
for v in "${VEHICLES[@]}"; do
  "$BLENDER" -b "blender/models/$v.blend" -P blender/render_seat_turntable.py -- \
    --frames "$FRAMES" --width "$WIDTH" --samples 24 --out "$TMP" >/dev/null
  mkdir -p "out/seat3d/$v"
  for f in "$TMP/$v/${v}_"*.png; do
    ffmpeg -y -loglevel error -i "$f" -c:v libwebp -quality "$QUALITY" -compression_level 6 -pix_fmt yuva420p \
      "out/seat3d/$v/$(basename "${f%.png}").webp"
  done
  cp "$TMP/$v/manifest.json" "out/seat3d/$v/manifest.json"
  echo "done $v"
done
du -sh out/seat3d
