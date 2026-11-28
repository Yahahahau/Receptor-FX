"""
Receptor FX - Main Menu button art generator (original art, no assets from other mods).

Makes a Sparrow atlas (PNG + XML) in the same shape the game's FunkinOptionsButton expects
from a replacement atlas: animations "idle", "hold", "confirm" (prefix names, 24 fps).

    python3 make_button.py OUT_DIR [--label MOTION]

Frame size is close to the stock Options button (268 x 265), so at the game's 0.7 scale it
sits next to it at the same size.
"""
import math, sys, os, argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FW, FH = 280, 270          # frame size
SS = 4                     # supersampling for smooth edges

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]

INK = (16, 14, 24, 255)
ARROW = (150, 160, 172, 255)
ARROW_HI = (196, 204, 214, 255)
ACCENT = (255, 150, 40, 255)
ACCENT_HI = (255, 214, 90, 255)
BADGE = (34, 30, 52, 255)
BADGE_HI = (58, 52, 86, 255)


def font(size):
    for f in FONT_CANDIDATES:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def arrow_poly(cx, cy, s, tilt_deg):
    """An upward receptor-style arrow (head + shaft), rotated by tilt, centred at cx, cy, size s."""
    pts = [(0, -1.0), (0.78, -0.12), (0.34, -0.12), (0.34, 0.86), (-0.34, 0.86), (-0.34, -0.12), (-0.78, -0.12)]
    a = math.radians(tilt_deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x * ca - y * sa) * s, cy + (x * sa + y * ca) * s) for x, y in pts]


def stroke_poly(d, pts, fill, width):
    d.polygon(pts, fill=INK)
    d.line(pts + [pts[0]], fill=INK, width=width, joint="curve")
    for p in pts:
        r = width / 2
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=INK)
    # inner fill: shrink toward centroid
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    d.polygon(pts, fill=fill)


def draw_frame(label, press=0.0, bump=0.0, ring=-1.0, flash=0.0, glow=0.0):
    """press: 0..1 pushed-in look; bump: extra arrow scale; ring: 0..1 burst progress (-1 none);
    flash: 0..1 white flash on the label; glow: 0..1 accent glow behind the badge."""
    W, H = FW * SS, FH * SS
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = 1.0 - 0.06 * press
    cx, cy = W / 2, H * 0.43

    def S(v):
        return v * SS * k

    # glow
    if glow > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        r = S(112)
        gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(ACCENT[0], ACCENT[1], ACCENT[2], int(150 * glow)))
        g = g.filter(ImageFilter.GaussianBlur(18 * SS))
        im.alpha_composite(g)
        d = ImageDraw.Draw(im)

    # badge: rounded square, slightly tilted feel via offset shadow
    bw, bh = S(176), S(150)
    sh = S(9)
    d.rounded_rectangle([cx - bw / 2 + sh, cy - bh / 2 + sh, cx + bw / 2 + sh, cy + bh / 2 + sh], radius=S(34), fill=INK)
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=S(34), fill=INK)
    inset = S(9)
    top = BADGE_HI if press < 0.5 else BADGE
    d.rounded_rectangle([cx - bw / 2 + inset, cy - bh / 2 + inset, cx + bw / 2 - inset, cy + bh / 2 - inset], radius=S(26), fill=BADGE)
    d.rounded_rectangle([cx - bw / 2 + inset, cy - bh / 2 + inset, cx + bw / 2 - inset, cy - S(6)], radius=S(26), fill=top)
    d.rectangle([cx - bw / 2 + inset, cy - S(30), cx + bw / 2 - inset, cy - S(6)], fill=top)

    # shockwave ring (confirm only)
    if ring >= 0:
        e = 1 - (1 - ring) ** 3
        rr = S(40 + 62 * e)
        a = int(255 * (1 - ring))
        wdt = max(2, int(S(10) * (1 - ring) + SS * 2))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(ACCENT_HI[0], ACCENT_HI[1], ACCENT_HI[2], a), width=wdt)

    # motion streaks (left of the arrow)
    ax, ay = cx + S(14), cy + S(4)
    for i, (dy, ln) in enumerate([(-30, 44), (0, 62), (30, 40)]):
        x1 = ax - S(48) - S(ln)
        x2 = ax - S(44)
        y = ay + S(dy) + S(10)
        d.line([(x1, y), (x2, y)], fill=INK, width=int(S(15)))
        d.line([(x1 + S(3), y), (x2 - S(2), y)], fill=ACCENT if i != 1 else ACCENT_HI, width=int(S(7)))

    # the arrow, tilted right like it's moving
    s = S(54) * (1 + bump)
    pts = arrow_poly(ax, ay, s, 18)
    d.polygon(pts, fill=INK)
    d.line(pts + [pts[0]], fill=INK, width=int(S(14)), joint="curve")
    for p in pts:
        r = S(7)
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=INK)
    d.polygon(pts, fill=ARROW)
    hi = arrow_poly(ax - S(4), ay - S(4), s * 0.72, 18)
    d.polygon(hi[:3] + [hi[-1]], fill=ARROW_HI)

    # label
    f = font(int(S(46)))
    tw = d.textlength(label, font=f)
    if tw > S(250):  # long labels shrink to fit
        f = font(int(S(46) * S(250) / tw))
        tw = d.textlength(label, font=f)
    tx, ty = cx - tw / 2, cy + bh / 2 - S(6)
    fill = ACCENT_HI if press < 0.5 else ACCENT
    if flash > 0:
        fill = tuple(int(c + (255 - c) * flash) for c in fill[:3]) + (255,)
    d.text((tx + S(4), ty + S(5)), label, font=f, fill=INK, stroke_width=int(S(9)), stroke_fill=INK)
    d.text((tx, ty), label, font=f, fill=fill, stroke_width=int(S(8)), stroke_fill=INK)

    return im.resize((FW, FH), Image.LANCZOS)


def build(out_dir, label, name="motionButton"):
    frames = []  # (anim name, index, image)
    frames.append(("idle", 0, draw_frame(label)))
    frames.append(("hold", 0, draw_frame(label, press=1.0)))
    n = 8
    for i in range(n):
        t = i / (n - 1)
        bump = 0.14 * math.sin(min(1, t * 1.6) * math.pi) * (1 - t * 0.5)
        flash = 1.0 if i in (0, 2, 4) else 0.0
        frames.append(("confirm", i, draw_frame(label, bump=bump, ring=t, flash=flash, glow=1 - t)))

    # trim each frame, pack in rows
    packed = []
    for anim, idx, im in frames:
        bb = im.getbbox() or (0, 0, 1, 1)
        packed.append((anim, idx, im.crop(bb), bb))
    pad, maxw = 2, 1024
    x = y = rowh = 0
    pos = []
    for _, _, c, _ in packed:
        if x + c.width > maxw:
            x, y, rowh = 0, y + rowh + pad, 0
        pos.append((x, y))
        x += c.width + pad
        rowh = max(rowh, c.height)
    sheet = Image.new("RGBA", (maxw, y + rowh), (0, 0, 0, 0))
    lines = ['<?xml version="1.0" encoding="utf-8"?>', f'<TextureAtlas imagePath="{name}.png">',
             '\t<!-- Receptor FX: original art, made by tools/button_art/make_button.py -->']
    for (anim, idx, c, bb), (px, py) in zip(packed, pos):
        sheet.alpha_composite(c, (px, py))
        lines.append(f'\t<SubTexture name="{anim}{idx:04d}" x="{px}" y="{py}" width="{c.width}" height="{c.height}" '
                     f'frameX="{-bb[0]}" frameY="{-bb[1]}" frameWidth="{FW}" frameHeight="{FH}"/>')
    lines.append("</TextureAtlas>")
    os.makedirs(out_dir, exist_ok=True)
    sheet.save(os.path.join(out_dir, name + ".png"), optimize=True)
    with open(os.path.join(out_dir, name + ".xml"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return [f[2] for f in frames]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--label", default="MOTION")
    a = ap.parse_args()
    imgs = build(a.out_dir, a.label)
    print("frames:", len(imgs))
