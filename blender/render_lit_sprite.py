"""One object -> albedo / normal / AO pass images + packed sheet + manifest.json.

  blender -b models/pouch.blend -P blender/render_lit_sprite.py -- --size 256 --out out/proofs
  blender -b -P blender/render_lit_sprite.py -- --model blender/models/seal.blend --size 512 --samples 32

Output: <out>/<name>/<name>_{albedo,normal,ao,sheet}.png and manifest.json.
Channel layout is documented in blender/common/passes.py and blender/README.md.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402

from common import passes, scene as sc  # noqa: E402


def main():
    p = sc.parser("Render albedo/normal/AO passes of one asset for the app's relight shader.")
    p.add_argument("--ao-samples", type=int, default=32)
    p.add_argument("--ao-distance", type=float, default=0.0, help="AO distance in scene units (0 = 18%% of object size)")
    p.add_argument("--ao-engine", default="CYCLES", choices=["CYCLES", "BLENDER_EEVEE"])
    args = p.parse_args(sc.script_args())
    t0 = time.time()
    scene = sc.open_model(args.model)
    name = sc.asset_name(args)
    sc.remove_rig(scene)
    objs = sc.asset_meshes(scene)
    if not objs:
        raise SystemExit("no mesh objects to render")
    centre, radius, _, _ = sc.bounds(objs)
    sc.make_camera(scene, centre, radius, ortho=True)
    sc.setup_render(scene, args.size, args.samples)
    out_dir = os.path.abspath(os.path.join(args.out, name))
    ao_dist = args.ao_distance or radius * 0.5
    result = passes.render_passes(scene, objs, os.path.join(out_dir, "_tmp"), ao_dist,
                                  ao_engine=args.ao_engine, ao_samples=args.ao_samples, samples=args.samples)
    passes.write_pass_files(result, out_dir, name, args.size)
    tmp = os.path.join(out_dir, "_tmp")
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print(f"AZ_DONE lit_sprite {name} {time.time() - t0:.1f}s")


main()
