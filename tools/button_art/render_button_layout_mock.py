"""MOCK of where the Main Menu button goes (NOT a game capture). Same numbers as placeSpriteButton in ReceptorFXMenu.hxc:
stock Options button at (35, H-210) size 268x265 * 0.7; our button 287x287 * 0.7, centred on it, 15 px above;
a button of another mod (Mobile Like PC, drawn as a grey placeholder) is passed by going further up the same column.
Usage: python3 -I render_button_layout_mock.py <mod images/receptorfx folder> <out.png>"""
import sys, re
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont
folder, out = sys.argv[1], sys.argv[2]
atlas = Image.open(folder + "/motionButton.png").convert("RGBA")
fr = {}
for st in ET.parse(folder + "/motionButton.xml").getroot().iter("SubTexture"):
    a = st.attrib; fr[a["name"]] = a
def frame(name):
    a = fr[name]; x, y, w, h = (int(a[k]) for k in ("x", "y", "width", "height"))
    f = Image.new("RGBA", (int(a["frameWidth"]), int(a["frameHeight"])), (0, 0, 0, 0))
    f.paste(atlas.crop((x, y, x + w, y + h)), (-int(a["frameX"]), -int(a["frameY"])))
    return f
W, H = 1280, 720; G = 15; S = 0.7
def scene(with_other):
    c = Image.new("RGBA", (W, H), (233, 165, 61, 255)); d = ImageDraw.Draw(c)
    fnt = ImageFont.truetype("/home/claude/ref/stable-assets/fonts/vcr.ttf", 18)
    for i, t in enumerate(["STORY MODE", "FREEPLAY", "CREDITS"]):
        d.rounded_rectangle((420, 150 + i * 130, 860, 250 + i * 130), 24, fill=(255, 220, 120, 255)); d.text((640, 200 + i * 130), t, font=fnt, fill=(60, 30, 0, 255), anchor="mm")
    sw, sh = 268 * S, 265 * S; sx, sy = 35, H - 210
    d.rounded_rectangle((sx, sy, sx + sw, sy + sh), 24, fill=(120, 120, 120, 255)); d.text((sx + sw / 2, sy + sh / 2), "game's\nOptions", font=fnt, fill="white", anchor="mm", align="center")
    obst = []
    if with_other:
        ow, oh = 290 * S, 267 * S; ox, oy = sx + (sw - ow) / 2, sy - oh - G
        d.rounded_rectangle((ox, oy, ox + ow, oy + oh), 24, fill=(90, 140, 200, 255)); d.text((ox + ow / 2, oy + oh / 2), "other mod\n(e.g. MLPC)", font=fnt, fill="white", anchor="mm", align="center")
        obst.append((ox, oy, ow, oh))
    img = frame("idle0000"); w, h = int(img.width * S), int(img.height * S)
    x = sx + sw / 2 - w / 2; y = sy - h - G
    for ox, oy, ow, oh in obst:
        if x < ox + ow and x + w > ox and y < oy + oh and y + h > oy: y = oy - h - G
    c.alpha_composite(img.resize((w, h), Image.LANCZOS), (int(x), int(y)))
    d.line((0, 0, 0, H), fill=(255, 255, 255, 255), width=2)
    d.text((x + w + 12, y + h / 2), "Receptor FX button\nx=%d  (edge: %d px)" % (x, x), font=fnt, fill=(255, 255, 255, 255), anchor="lm")
    return c.convert("RGB")
a, b = scene(False), scene(True)
g = Image.new("RGB", (1280, 360 + 16), (0, 0, 0))
g.paste(a.resize((640, 360), Image.LANCZOS), (0, 16)); g.paste(b.resize((640, 360), Image.LANCZOS), (640, 16))
d = ImageDraw.Draw(g); f = ImageFont.truetype("/home/claude/ref/stable-assets/fonts/vcr.ttf", 12)
d.text((4, 2), "MOCK (PIL) - not a game capture.  Left: only the game's Options button.  Right: another mod's button already above it.", font=f, fill="white")
g.save(out); print("ok")
