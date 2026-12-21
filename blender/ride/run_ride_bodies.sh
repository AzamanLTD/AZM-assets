#!/usr/bin/env bash
# Builds the Urvan and renders the Urvan and coach bodies as WebP: <out>/<name>/<name>_NNNN.webp, manifest.json, shell.json.
#   blender/ride/run_ride_bodies.sh <out folder, e.g. the app's assets/visual/seat3d>
# Needs Blender 5.3 (BLENDER or on PATH), ffmpeg with libwebp, and the real coach model: run `git lfs pull` first, or
# set COACH to a checked-out coach_intercity.blend. The coach door is moved to the kerb side (right) for Ghana.
set -euo pipefail
OUT="$(cd "$1" && pwd)"
cd "$(dirname "$0")/../.."
BLENDER="${BLENDER:-blender}"
COACH="${COACH:-blender/models/coach_intercity.blend}"
if head -c 40 "$COACH" | grep -q git-lfs; then echo "$COACH is an LFS pointer: run git lfs pull" >&2; exit 1; fi
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
render() { # model name, then extra arguments
  local model="$1" name="$2"; shift 2
  "$BLENDER" -b --python-exit-code 1 -P blender/ride/render_ride_body.py -- \
    --model "$model" --samples 24 --out "$TMP" "$@" >"$TMP/$name.log" 2>&1 || { tail -20 "$TMP/$name.log" >&2; return 1; }
  mkdir -p "$OUT/$name"
  (cd "$TMP/$name" && printf '%s\n' *.png | xargs -P 4 -I{} sh -c \
    'ffmpeg -nostdin -y -loglevel error -i "$1" -c:v libwebp -quality 72 -compression_level 6 -pix_fmt yuva420p "$2/${1%.png}.webp"' \
    _ {} "$OUT/$name")
  cp "$TMP/$name/manifest.json" "$TMP/$name/shell.json" "$OUT/$name/"
  grep AZ_DONE "$TMP/$name.log"
}
"$BLENDER" -b --python-exit-code 1 -P blender/ride/build_urvan.py >/dev/null
render blender/ride/van_urvan.blend van_urvan --width 384 & A=$!
render "$COACH" coach_intercity --width 528 --cut 1.54 --deck 1.45 --door-side right & B=$!
wait $A; wait $B
