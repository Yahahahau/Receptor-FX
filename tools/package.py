"""Builds the release zip. The version is read from "Receptor FX/_polymod_meta.json" (mod_version), and BOTH the zip
and the folder inside it carry it:   ReceptorFX_v0.1.10.zip  ->  "Receptor FX v0.1.10/..."
Bump mod_version (and the version strings in the scripts) on EVERY update, then run:
    python3 -I tools/package.py <repo root> <out dir>
Note: the folder name changes every release, so the old folder must be removed from the game's mods folder."""
import sys, os, json, zipfile
repo, out = sys.argv[1], sys.argv[2]
src = os.path.join(repo, "Receptor FX")
ver = json.load(open(os.path.join(src, "_polymod_meta.json"), encoding="utf-8"))["mod_version"]
folder = "Receptor FX v%s" % ver
os.makedirs(out, exist_ok=True)
path = os.path.join(out, "ReceptorFX_v%s.zip" % ver)
if os.path.exists(path): os.remove(path)
with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(src):
        dirs.sort()
        for f in sorted(files):
            if f == ".DS_Store": continue
            full = os.path.join(root, f)
            z.write(full, folder + "/" + os.path.relpath(full, src).replace(os.sep, "/"))
print(path)
