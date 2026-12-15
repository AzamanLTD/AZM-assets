#!/usr/bin/env python3
"""Convert the M3b PNG renders in out/m3b/<vertical>/ to lossy WebP with alpha (needs ffmpeg with libwebp).

  python tools/m3b_to_webp.py out/m3b/stay [--quality 72]
Writes the .webp next to each .png (the PNGs are not published).
"""
import argparse
import pathlib
import subprocess

p = argparse.ArgumentParser()
p.add_argument("folder")
p.add_argument("--quality", type=int, default=72)
a = p.parse_args()
for png in sorted(pathlib.Path(a.folder).glob("*.png")):
    out = png.with_suffix(".webp")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(png), "-c:v", "libwebp", "-quality", str(a.quality),
                    "-compression_level", "6", "-pix_fmt", "yuva420p", str(out)], check=True)
    print(out.name, out.stat().st_size)
