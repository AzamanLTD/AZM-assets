#!/usr/bin/env python3
"""Copy selected generated assets from out/ into an app or portal checkout (dry-run by default).

  python tools/publish.py --target C:/path/to/AZM-frontend --kind app proofs/pouch
  python tools/publish.py --target C:/path/to/AZM-businessPortal --kind portal proofs/table.glb --apply

  selection  paths relative to out/ (files or folders). Folders are copied recursively.
  --kind     app    -> <target>/assets/azm-assets/<selection>
             portal -> <target>/public/assets/azm-assets/<selection>
  --dest     override the destination folder (relative to --target)
  --apply    actually copy. Without it, only prints what would happen.

Only writes inside the target's assets folder. Never touches git: review the diff in the target
checkout and open a pull request there. Files that are unchanged are skipped. A publish-log.json
listing what was copied (with sha256) is written next to the files so a reviewer can see the origin.
"""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DEST = {"app": Path("assets/azm-assets"), "portal": Path("public/assets/azm-assets")}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def collect(selection):
    files = []
    for sel in selection:
        src = (OUT / sel).resolve()
        if OUT.resolve() not in src.parents and src != OUT.resolve():
            sys.exit(f"selection outside out/: {sel}")
        if not src.exists():
            sys.exit(f"not found in out/: {sel}")
        files += [src] if src.is_file() else sorted(f for f in src.rglob("*") if f.is_file())
    return files


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("selection", nargs="+")
    ap.add_argument("--target", required=True, help="checkout of the app or portal")
    ap.add_argument("--kind", choices=DEST, required=True)
    ap.add_argument("--dest", help="destination folder relative to --target")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    target = Path(a.target).resolve()
    if not (target / ".git").exists():
        sys.exit(f"{target} is not a git checkout")
    if target == ROOT:
        sys.exit("target must be a different repo")
    dest_root = target / (Path(a.dest) if a.dest else DEST[a.kind])
    if target not in dest_root.resolve().parents:
        sys.exit("destination escapes the target checkout")

    log = []
    for f in collect(a.selection):
        rel = f.relative_to(OUT)
        dst = dest_root / rel
        same = dst.exists() and sha(dst) == sha(f)
        print(("skip (unchanged) " if same else ("copy " if a.apply else "would copy ")) + f"{rel} -> {dst}")
        log.append({"file": rel.as_posix(), "sha256": sha(f), "bytes": f.stat().st_size})
        if a.apply and not same:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dst)
    if a.apply:
        lp = dest_root / "publish-log.json"
        old = {e["file"]: e for e in json.loads(lp.read_text())["files"]} if lp.exists() else {}
        old.update({e["file"]: e for e in log})
        lp.write_text(json.dumps({"source": "AZM-assets/out", "files": sorted(old.values(), key=lambda e: e["file"])}, indent=2))
        print(f"done: {len(log)} file(s). Review `git status` in {target}, then open a pull request there.")
    else:
        print(f"dry run: {len(log)} file(s). Add --apply to copy.")


if __name__ == "__main__":
    main()
