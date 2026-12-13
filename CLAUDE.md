# AZM-assets: standing rules

These apply to any session working in this repository.

1. **No AI attribution anywhere.** No `Co-Authored-By`, no "Generated with", no mention of an AI or assistant
   in commits, pull requests, branch names, code comments, docs or file metadata. Commit as the owner
   (`git -c user.name=Pyraxxz commit`; do not print the email).
2. **`out/` is generated.** Never hand-edit anything in `out/`. Change the source (`blender/`, `rive/`) and
   regenerate. If an output is wrong, fix the script.
3. **One light rig.** Every asset is lit by `blender/common/lighting.py` and framed by
   `blender/common/scene.py`. Do not add per-asset lights or cameras.
4. **Tiers.** Each asset ships for the app's three performance tiers: Full (live relight from the passes),
   Lite (pre-lit still or fixed-angle sprite, no shader), Still (single frame, no motion). Respect reduced motion.
5. **Original motifs only.** Adinkra- and kente-inspired shapes must be our own drawings. Never copy a named
   Adinkra symbol or a real kente pattern. A Ghanaian designer reviews the finished emblems.
6. **No realistic cedi notes or coins.** Currency art is symbolic only.
7. **Provenance.** Every outside asset, model, texture, font or code snippet is recorded in `ORIGINS.md`
   (source, author, licence, date) before it is committed. Check the licence first.
8. **Design.** Two-tone, no decorative glow or shadow, doodles on the upper tone only.
9. **Real product.** Unknown values show a dash, never zero.
10. **Do not push or deploy from here.** Publishing to the app and portal goes through `tools/publish.py`
    into a pull request in that repo, reviewed like code.
11. Keep test renders tiny (256 px, 32 samples or fewer). Long renders run in the background.
12. Large binaries go through Git LFS (see `.gitattributes`).
