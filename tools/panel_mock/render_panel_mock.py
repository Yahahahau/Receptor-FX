"""MOCK of the v0.1.7 settings panel (NOT a game capture; nothing here ran in FNF).
Re-implements the same 9-slice cut + multiply tint + alpha as ReceptorFXMenu.hxc with PIL, using the same layout
numbers, so the colours / proportions can be judged. Usage: python3 -I render_panel_mock.py <mod_root> <out_dir>
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

mod, out = sys.argv[1], sys.argv[2]
IMG = os.path.join(mod, "shared", "images", "receptorfx")
FONT = "/home/claude/ref/stable-assets/fonts/vcr.ttf"
sheet = Image.open(os.path.join(IMG, "boxui.png")).convert("RGBA")
BOX_X = [0, 0, 258, 516]; BOX_Y = [258, 0, 0, 0]; PAD = 1; ART = 256; CORNER = 48
art = [sheet.crop((BOX_X[i] + PAD, BOX_Y[i] + PAD, BOX_X[i] + PAD + ART, BOX_Y[i] + PAD + ART)) for i in range(4)]

R = dict(CARD=0, BAR=1, BTN=2, BTN_ON=3, TRACK=4, THUMB=5, SWATCH=6, RING=7, FILL=8)
roleStyle = [2, 2, 1, 2, 3, 2, 2, 0, 2]
roleCorner = [26, 20, 16, 16, 6, 6, 12, 14, 14]
roleAlpha = [0.80, 0.94, 0.92, 0.95, 0.80, 0.95, 1.0, 1.0, 0.95]
themeNames = ["ORANGE", "PINK", "CYAN", "GREEN", "PURPLE", "RED"]
themeMain = [0xFFA43A, 0xFF6FA8, 0x3FD7FF, 0x7BE35A, 0xB07CFF, 0xFF5A5A]
BG_DARK = 0.30

def rgb(c): return ((c >> 16) & 255, (c >> 8) & 255, c & 255)
def mix(a, b, t):
    A, B = rgb(a), rgb(b)
    return tuple(int(round(A[i] + (B[i] - A[i]) * t)) for i in range(3))
def role_color(role, m):
    if role == R["CARD"]: return rgb(m)
    if role == R["BAR"]: return mix(m, 0xFFFFFF, .55)
    if role == R["BTN"]: return mix(m, 0, .30)
    if role == R["BTN_ON"]: return mix(m, 0xFFFFFF, .50)
    if role == R["TRACK"]: return mix(m, 0, .50)
    if role == R["THUMB"]: return mix(m, 0xFFFFFF, .70)
    if role == R["FILL"]: return mix(m, 0xFFFFFF, .45)
    return (255, 255, 255)

def bake(style, w, h, corner):
    w, h = max(4, int(round(w))), max(4, int(round(h)))
    dc = int(round(corner)); dc = max(2, min(dc, min(w, h) // 2))
    sc = CORNER; sm = ART - 2 * sc
    sizes = [sc, sm, sc]; starts = [0, sc, ART - sc]
    dxs = [0, dc, w - dc]; dws = [dc, w - 2 * dc, dc]
    dys = [0, dc, h - dc]; dhs = [dc, h - 2 * dc, dc]
    o = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for r in range(3):
        for q in range(3):
            if dws[q] < 1 or dhs[r] < 1: continue
            p = art[style].crop((starts[q], starts[r], starts[q] + sizes[q], starts[r] + sizes[r]))
            p = p.resize((dws[q], dhs[r]), Image.BILINEAR)
            o.paste(p, (dxs[q], dys[r]))
    return o

def put(canvas, img, x, y, color, alpha, clip=None):
    tint = Image.new("RGBA", img.size, color + (255,))
    px = Image.composite(Image.merge("RGBA", [Image.eval(img.getchannel(i), lambda v: v) for i in range(4)]), img, img.getchannel(3))
    r, g, b, a = img.split()
    r = r.point(lambda v, c=color[0]: v * c // 255); g = g.point(lambda v, c=color[1]: v * c // 255); b = b.point(lambda v, c=color[2]: v * c // 255)
    a = a.point(lambda v: int(v * alpha))
    t = Image.merge("RGBA", (r, g, b, a))
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); layer.paste(t, (int(x), int(y)))
    if clip is not None:
        m = Image.new("L", canvas.size, 0); ImageDraw.Draw(m).rectangle(clip, fill=255)
        la = layer.getchannel(3); la = Image.composite(la, Image.new("L", canvas.size, 0), m); layer.putalpha(la)
    canvas.alpha_composite(layer)

def skin(canvas, role, x, y, w, h, color=None, alpha=None, clip=None):
    put(canvas, bake(roleStyle[role], w, h, roleCorner[role]), x, y,
        color if color is not None else role_color(role, cur_main), roleAlpha[role] if alpha is None else alpha, clip)

def text(d, xy, s, size, col=(255, 255, 255), border=2, anchor="la"):
    f = ImageFont.truetype(FONT, size)
    x, y = xy
    for dx in range(-border, border + 1):
        for dy in range(-border, border + 1):
            if dx or dy: d.text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, 255), anchor=anchor)
    d.text((x, y), s, font=f, fill=col + (255,), anchor=anchor)

def arrow(d, cx, cy, s, direction, fill):
    pts = {"L": [(cx - s, cy), (cx + s * .1, cy - s), (cx + s * .1, cy + s)],
           "D": [(cx, cy + s), (cx - s, cy - s * .1), (cx + s, cy - s * .1)],
           "U": [(cx, cy - s), (cx - s, cy + s * .1), (cx + s, cy + s * .1)],
           "R": [(cx + s, cy), (cx - s * .1, cy - s), (cx - s * .1, cy + s)]}[direction]
    d.polygon(pts, fill=fill + (255,), outline=(0, 0, 0, 255))

def render(theme, scroll=2.4, selected=3, vol=0.5, sound_on=True):
    global cur_main
    m = themeMain[theme]; cur_main = m
    W, H = 1280, 720
    bgimg = Image.open(os.path.join(IMG, "panelbg_tint.png")).convert("RGB")
    cover = max(W / bgimg.width, H / bgimg.height)
    bgimg = bgimg.resize((int(bgimg.width * cover + .5), int(bgimg.height * cover + .5)), Image.BILINEAR)
    bgimg = bgimg.crop(((bgimg.width - W) // 2, (bgimg.height - H) // 2, (bgimg.width - W) // 2 + W, (bgimg.height - H) // 2 + H))
    tc = mix(m, 0, BG_DARK)
    bg = Image.merge("RGB", [bgimg.getchannel(i).point(lambda v, c=tc[i]: v * c // 255) for i in range(3)]).convert("RGBA")
    c = bg
    d = ImageDraw.Draw(c)
    safeL = 48; safeR = W - 48; leftW = int((safeR - safeL) * .44); rightX = safeL + leftW + 64; rightW = safeR - rightX
    text(d, (safeL, 28), "RECEPTOR FX", 54, border=3)
    text(d, (safeL, 28 + 62 + 4), "Prototype v0.1.7 - pick how your arrows react when you press them.", 16, border=1)
    rowY = 28 + 62 + 4 + 19 + 22; rowH = 58; cardX = safeL - 18; cardY = rowY - 14
    visRows = 6; styles = ["OFF", "PRESS DOWN", "DIRECTIONAL", "BOUNCE", "DIRECTIONAL POP", "IMPACT RECOIL", "ORBIT SNAP", "ECHO TRACE", "SHOCKWAVE", "LANE CASCADE"]
    barW = leftW + 12; cardH = visRows * rowH + 28 + 84
    skin(c, R["CARD"], cardX - 3, cardY - 3, leftW + 44 + 6, cardH + 6)
    skin(c, R["CARD"], rightX - 21, cardY - 3, rightW + 42, 246 + 6)
    # list (masked)
    vx, vy, vw, vh = round(safeL - 12), round(rowY - 6), round(barW + 14), round(visRows * rowH - 2)
    clip = (vx, vy, vx + vw - 1, vy + vh - 1)
    barY = rowY + (selected - scroll) * rowH - 4
    skin(c, R["BAR"], safeL - 10, barY, barW, rowH - 8, clip=clip)
    d = ImageDraw.Draw(c)
    for i, name in enumerate(styles):
        top = rowY + (i - scroll) * rowH
        if not (-1 < i - scroll < visRows): continue
        lay = Image.new("RGBA", c.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        text(ld, (safeL + 6, top + 6), name, 34, border=2)
        al = 1.0 if i == selected else 0.6
        la = lay.getchannel(3).point(lambda v: int(v * al))
        mk = Image.new("L", c.size, 0); ImageDraw.Draw(mk).rectangle(clip, fill=255)
        lay.putalpha(Image.composite(la, Image.new("L", c.size, 0), mk)); c.alpha_composite(lay)
    d = ImageDraw.Draw(c)
    # scroll bar
    trackX = safeL + leftW + 6; trackY = cardY + 14; trackH = visRows * rowH - 14
    thumbH = max(34, trackH * visRows / len(styles)); maxScroll = len(styles) - visRows
    skin(c, R["TRACK"], trackX, trackY, 12, trackH)
    skin(c, R["THUMB"], trackX, trackY + (trackH - thumbH) * (scroll / maxScroll), 12, thumbH)
    d = ImageDraw.Draw(c)
    text(d, (safeL + 6, rowY + visRows * rowH + 10), "Pulls back against its direction, snaps forward past rest, then settles.", 18, border=1)
    # preview
    text(d, (rightX, rowY - 4), "PREVIEW - press your note keys or tap an arrow", 16, border=1)
    slot = 150
    for k, dirn in enumerate("LDUR"):
        arrow(d, rightX + 40 + k * 140 + 60, rowY + 44 + 70, 46, dirn, (200, 200, 205))
    text(d, (rightX + 10, rowY + 210), "(placeholder arrows - the game draws the real receptors)", 12, border=1)
    # sound card
    soundY = cardY + 246 + 16; soundH = 168
    skin(c, R["CARD"], rightX - 21, soundY - 3, rightW + 42, soundH + 6)
    d = ImageDraw.Draw(c)
    text(d, (rightX, soundY + 8), "PRESS SOUND  (real FNF click sound)", 16, border=1)
    btnH = 34; y1 = soundY + 36; y2 = y1 + btnH + 8; y3 = y2 + btnH + 8; smallW = 44
    skin(c, R["BTN"], rightX, y1, rightW, btnH)
    if sound_on: skin(c, R["BTN_ON"], rightX, y1, rightW, btnH)
    volFillW = rightW - smallW * 2 - 16
    skin(c, R["BTN"], rightX, y2, smallW, btnH)
    skin(c, R["BTN"], rightX + smallW + 8, y2, volFillW, btnH)
    fw = round(volFillW * vol)
    if fw >= 8: skin(c, R["FILL"], rightX + smallW + 8, y2, fw, btnH)
    skin(c, R["BTN"], rightX + rightW - smallW, y2, smallW, btnH)
    skin(c, R["BTN"], rightX, y3, rightW, btnH)
    d = ImageDraw.Draw(c)
    text(d, (rightX + rightW / 2, y1 + 5), "SOUND: ON   (T)" if sound_on else "SOUND: OFF   (T)", 20, border=2, anchor="ma")
    text(d, (rightX + smallW / 2, y2 + 2), "-", 28, anchor="ma")
    text(d, (rightX + smallW + 8 + volFillW / 2, y2 + 5), "VOLUME %d%%   (V)" % round(vol * 100), 20, anchor="ma")
    text(d, (rightX + rightW - smallW / 2, y2 + 2), "+", 28, anchor="ma")
    text(d, (rightX + rightW / 2, y3 + 5), "PREVIEW SOUND  (P)", 20, anchor="ma")
    # theme strip
    themeY = soundY + soundH + 14; swW = 54; swH = 30; labelW = 100; slotW = (rightW - labelW) / 6
    text(d, (rightX, themeY + 5), "COLOR (C)", 16, border=1)
    sx = [rightX + labelW + i * slotW + (slotW - swW) / 2 for i in range(6)]
    skin(c, R["RING"], sx[theme] - 6, themeY - 6, swW + 12, swH + 12, color=(255, 255, 255))
    for i in range(6): skin(c, R["SWATCH"], sx[i], themeY, swW, swH, color=rgb(themeMain[i]))
    d = ImageDraw.Draw(c)
    # back + info
    bw = 34 * 4 * 0.6 + 40
    text(d, (safeL + 14, H - 24 - 50), "BACK", 34, border=2)
    skin(c, R["BTN"], safeL, H - 24 - 50 - 8, 34 * 4 * 0.6 + 28, 34 + 16 + 12)
    d = ImageDraw.Draw(c)
    text(d, (safeL + 14, H - 24 - 50), "BACK", 34, border=2)
    info = "UP/DOWN, tap or drag the list: choose / scroll\nT: sound   V: volume   P: test sound   C: colour\nENTER/BACK or tap BACK: save & close\nEngine: (shown in game)"
    for k, ln in enumerate(info.split("\n")): text(d, (rightX, H - 24 - 68 + k * 17), ln, 14, border=1)
    # mock label
    d.rectangle((0, 0, 330, 16), fill=(0, 0, 0, 200))
    d.text((4, 2), "MOCK (PIL) - not a game capture", font=ImageFont.truetype(FONT, 12), fill=(255, 255, 255, 255))
    return c.convert("RGB")

os.makedirs(out, exist_ok=True)
render(0).save(os.path.join(out, "v0.1.7_panel_mock_orange.png"))
tiles = [render(t, scroll=0.0 if t % 2 else 3.6, selected=1 if t % 2 else 5, vol=0.7 if t % 2 else 0.4, sound_on=bool(t % 2)).resize((640, 360), Image.LANCZOS) for t in (1, 2, 3, 4)]
g = Image.new("RGB", (1280, 720))
for i, t in enumerate(tiles): g.paste(t, ((i % 2) * 640, (i // 2) * 360))
g.save(os.path.join(out, "v0.1.7_panel_mock_themes.png"))
print("ok")
