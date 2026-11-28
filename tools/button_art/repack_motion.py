"""Re-packs the owner's hand-drawn "Button Motion" atlas (8410x6817, 96 frames of 1024x1024) into a phone-friendly one.
The original sheet is wider than 8192 px, which many phone GPUs cannot load, and its frames are ~3.5x bigger than the
game's own Options button. This script scales every frame (default 0.28 -> 287x287, the size of Mobile Like PC's /
the stock Options button art), renames Hold/Confirm to lowercase (the prefixes the mod plays) and packs a new sheet.

Usage: python3 -I repack_motion.py <folder with "Button Motion.png/.xml"> <out folder> [scale]
Writes <out>/motionButton.png and <out>/motionButton.xml
"""
import sys, os, re
import xml.etree.ElementTree as ET
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
F = float(sys.argv[3]) if len(sys.argv) > 3 else 0.28
SHEET_W = 2400
PAD = 2

sheet = Image.open(os.path.join(src, "Button Motion.png")).convert("RGBA")
root = ET.parse(os.path.join(src, "Button Motion.xml")).getroot()
frames = []
for st in root.iter("SubTexture"):
    a = {k: st.attrib[k] for k in st.attrib}
    name = a["name"]
    m = re.match(r"([A-Za-z]+)(\d+)$", name)
    base = m.group(1).lower()
    x, y, w, h = (int(a[k]) for k in ("x", "y", "width", "height"))
    fx, fy = int(a.get("frameX", 0)), int(a.get("frameY", 0))
    fw, fh = int(a.get("frameWidth", w)), int(a.get("frameHeight", h))
    crop = sheet.crop((x, y, x + w, y + h)).convert("RGBa")
    nw, nh = max(1, round(w * F)), max(1, round(h * F))
    small = crop.resize((nw, nh), Image.LANCZOS).convert("RGBA")
    frames.append(dict(name=base + m.group(2), img=small, fx=round(fx * F), fy=round(fy * F),
                       fw=round(fw * F), fh=round(fh * F)))
frames.sort(key=lambda f: (f["name"][:-4] != "idle", f["name"]))

# shelf packing
x = y = shelf = 0
for f in sorted(frames, key=lambda f: -f["img"].height):
    w, h = f["img"].size
    if x + w + PAD > SHEET_W:
        x = 0; y += shelf + PAD; shelf = 0
    f["px"], f["py"] = x, y
    x += w + PAD; shelf = max(shelf, h)
H = y + shelf + PAD
atlas = Image.new("RGBA", (SHEET_W, H), (0, 0, 0, 0))
for f in frames: atlas.paste(f["img"], (f["px"], f["py"]))
os.makedirs(out, exist_ok=True)
atlas.save(os.path.join(out, "motionButton.png"), optimize=True)

lines = ['<?xml version="1.0" encoding="utf-8"?>', '<TextureAtlas imagePath="motionButton.png">',
         "\t<!-- Re-packed from the owner's 'Button Motion' atlas by tools/button_art/repack_motion.py (scale %.3f) -->" % F]
for f in sorted(frames, key=lambda f: f["name"].lower()):
    lines.append('\t<SubTexture name="%s" x="%d" y="%d" width="%d" height="%d" frameX="%d" frameY="%d" frameWidth="%d" frameHeight="%d"/>'
                 % (f["name"], f["px"], f["py"], f["img"].width, f["img"].height, f["fx"], f["fy"], f["fw"], f["fh"]))
lines.append("</TextureAtlas>")
open(os.path.join(out, "motionButton.xml"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
cnt = {}
for f in frames: cnt[f["name"][:-4]] = cnt.get(f["name"][:-4], 0) + 1
print("sheet", atlas.size, "frames", cnt, "frame size", frames[0]["fw"], "x", frames[0]["fh"])
