#!/usr/bin/env python3
"""
Receptor FX v0.1.4 - Animation Showcase renderer (STANDALONE HARNESS, not a capture of the running game).

What is real:
  * the receptor atlas (PNG + XML) and animation prefixes, resolved through the game's own NoteStyle JSON
    (gameplay/notestyles/funkin/funkin.json -> noteStrumline), incl. scale 0.7, frame sizes, trim offsets
  * the press sound: the game's own chart-editor ClickDown.ogg, unmodified
  * the lane spacing (Strumline.NOTE_SPACING = 112) and press/confirm animation timing (24 fps, non-looped)
What is simulated:
  * the motion itself: rfxsim.py is a line-by-line port of ReceptorFX.hxc's stepRig() (same constants).
"""
import json, math, os, sys, subprocess, wave, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
import rfxsim as R

ASSETS = "/home/claude/ref/p4-assets"
FONT_REG = ASSETS + "/ui/fonts/VCR OSD Mono.ttf"
FONT_BOLD = ASSETS + "/ui/fonts/VCR OSD Mono Bold.ttf"
SOUND = ASSETS + "/ui/editors/chart-editor/charting-sounds/click-down.ogg"   # == stable chartingSounds/ClickDown.ogg (byte-identical)
W, H, FPS = 1920, 1080, 60
Z = 2.4                       # game px -> video px
SPACING = 112                 # Strumline.NOTE_SPACING
LANE_Y = 560
LANE_X = [W / 2 + (i - 1.5) * SPACING * Z for i in range(4)]
DIRS = ["Left", "Down", "Up", "Right"]
LANE_NAMES = ["LEFT", "DOWN", "UP", "RIGHT"]
LANE_COLORS = [(0xC2, 0x4B, 0x99), (0x00, 0xFF, 0xFF), (0x12, 0xFA, 0x05), (0xF9, 0x39, 0x3F)]
BG_TOP = (23, 18, 36); BG_BOT = (10, 8, 18)

# ---------------------------------------------------------------- NoteStyle -> atlas
style = json.load(open(ASSETS + "/gameplay/notestyles/funkin/funkin.json"))
ns = style["assets"]["noteStrumline"]
ATLAS_PATH = ASSETS + "/" + ns["assetPath"]
SCALE = ns["scale"]
atlas_img = Image.open(ATLAS_PATH + ".png").convert("RGBA")
root = ET.parse(ATLAS_PATH + ".xml").getroot()
sub = {}
for t in root.iter("SubTexture"):
    a = t.attrib
    sub[a["name"]] = dict(x=int(a["x"]), y=int(a["y"]), w=int(a["width"]), h=int(a["height"]),
                          fx=int(a.get("frameX", 0)), fy=int(a.get("frameY", 0)),
                          fw=int(a.get("frameWidth", a["width"])), fh=int(a.get("frameHeight", a["height"])))
def frames_for(prefix):
    names = sorted(n for n in sub if n.startswith(prefix))
    out = []
    for n in names:
        s = sub[n]
        canvas = Image.new("RGBA", (s["fw"], s["fh"]), (0, 0, 0, 0))
        crop = atlas_img.crop((s["x"], s["y"], s["x"] + s["w"], s["y"] + s["h"]))
        canvas.paste(crop, (-s["fx"], -s["fy"]))       # frameX/frameY are negative trim offsets
        out.append(canvas.convert("RGBa"))              # premultiplied: clean edges when resampled
    return out
ANIMS = {}  # (lane, name) -> list of frames
for lane, d in enumerate(DIRS):
    key = d.lower()
    for anim, jkey in (("static", key + "Static"), ("press", key + "Press"), ("confirm", key + "Confirm")):
        prefix = ns["data"][jkey]["prefix"]
        fr = frames_for(prefix)
        assert fr, (prefix, "no frames")
        ANIMS[(lane, anim)] = fr
# hitbox width after StrumlineNote.setup(): first XML frame's frameWidth * scale (see report)
first = root.find("SubTexture").attrib
HIT_W = int(first["frameWidth"]) * SCALE
HIT_H = int(first["frameHeight"]) * SCALE

# ---------------------------------------------------------------- sprite drawing
def draw_sprite(canvas, src_rgba_premult, cx, cy, sx, sy, angle_deg, alpha, tint=None, box=None):
    """Draws a premultiplied RGBa image centred on (cx,cy), scaled (sx,sy) about its centre, rotated clockwise."""
    if alpha <= 0.002:
        return
    w, h = src_rgba_premult.size
    half = int(max(w * sx, h * sy) * 0.75) + 8     # >= half diagonal for any rotation
    bx, by = int(round(cx)) - half, int(round(cy)) - half
    D = half * 2
    th = math.radians(angle_deg)
    c, s = math.cos(th), math.sin(th)
    # output pixel (x,y) -> world (bx+x+.5, by+y+.5); r = world - centre
    ox = bx + 0.5 - cx; oy = by + 0.5 - cy
    # src = (R(-th) r) / s + (w/2,h/2)
    a = c / sx; b = s / sx
    d = -s / sy; e = c / sy
    cc = (c * ox + s * oy) / sx + w / 2
    ff = (-s * ox + c * oy) / sy + h / 2
    tile = src_rgba_premult.transform((D, D), Image.AFFINE, (a, b, cc, d, e, ff), resample=Image.BICUBIC)
    tile = tile.convert("RGBA")
    if tint is not None:
        r_, g_, b_, a_ = tile.split()
        r_ = r_.point(lambda p: p * tint[0] // 255); g_ = g_.point(lambda p: p * tint[1] // 255); b_ = b_.point(lambda p: p * tint[2] // 255)
        tile = Image.merge("RGBA", (r_, g_, b_, a_))
    if alpha < 0.999:
        a_ = tile.getchannel("A").point(lambda p: int(p * alpha))
        tile.putalpha(a_)
    canvas.alpha_composite(tile, dest=(bx, by)) if (bx >= 0 and by >= 0 and bx + D <= canvas.width and by + D <= canvas.height) else _safe_composite(canvas, tile, bx, by)

def _safe_composite(canvas, tile, bx, by):
    x0, y0 = max(bx, 0), max(by, 0)
    x1, y1 = min(bx + tile.width, canvas.width), min(by + tile.height, canvas.height)
    if x1 <= x0 or y1 <= y0:
        return
    canvas.alpha_composite(tile.crop((x0 - bx, y0 - by, x1 - bx, y1 - by)), dest=(x0, y0))

# ring bitmap: same recipe as the mod (256px, radius 122, thickness 5), antialiased
def make_ring():
    ss = 4
    im = Image.new("RGBA", (256 * ss, 256 * ss), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    r = 122 * ss; t = 5 * ss
    dr.ellipse((128 * ss - r - t / 2, 128 * ss - r - t / 2, 128 * ss + r + t / 2, 128 * ss + r + t / 2), outline=(255, 255, 255, 255), width=int(t))
    return im.resize((256, 256), Image.LANCZOS).convert("RGBa")
RING = make_ring()

# ---------------------------------------------------------------- fonts / text
def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)
def text_layer(size_wh, items):
    """items: (text, (x,y), size, bold, color, anchor)"""
    im = Image.new("RGBA", size_wh, (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for text, xy, size, bold, color, anchor in items:
        f = font(size, bold)
        dr.text((xy[0] + 2, xy[1] + 2), text, font=f, fill=(0, 0, 0, 200), anchor=anchor)
        dr.text(xy, text, font=f, fill=color, anchor=anchor)
    return im

def make_background():
    arr = np.zeros((H, W, 3), np.uint8)
    for c in range(3):
        col = np.linspace(BG_TOP[c], BG_BOT[c], H)
        arr[:, :, c] = col[:, None]
    return Image.fromarray(arr).convert("RGBA")
BG = make_background()

# ---------------------------------------------------------------- scenario
NEW_STYLES = [(R.RECOIL, "6", "IMPACT RECOIL", "Pulls back against its direction, snaps forward past rest, then settles."),
              (R.ORBIT, "7", "ORBIT SNAP", "A quick mechanical flick: swings about its centre on a short arc and returns."),
              (R.ECHO, "8", "ECHO TRACE", "Faint ghost copies of the arrow trail behind it as it moves."),
              (R.SHOCK, "9", "SHOCKWAVE", "A thin ring bursts out of the arrow while it pulses."),
              (R.CASC, "10", "LANE CASCADE", "Pressing one lane sends a soft ripple across the others.")]
PRESS_FPS = 24.0
CONFIRM_DUR = 4 / PRESS_FPS
CONFIRM_STATIC_AFTER = 0.15

def build_segment_events():
    """list of (t, lane, hold, mode, phase) in segment-local *game* seconds per phase; phases handled separately."""
    singles = [(0.3, 0, 0.22, "press"), (1.6, 1, 0.22, "press"), (2.9, 2, 0.22, "press"), (4.2, 3, 0.22, "press")]
    slow = [(0.1, 0, 0.25, "press"), (0.1, 1, 0.25, "press"), (0.1, 2, 0.25, "press"), (0.1, 3, 0.25, "press")]
    # 150 BPM sixteenths (0.1 s): a stream, a jack (same lane repeated), a chord, then a long hold
    g = 0.1
    seq = [0, 1, 2, 3, 2, 1, 0, 1, 2, 3]
    rep = [(0.2 + i * g, ln, 0.06, "confirm") for i, ln in enumerate(seq)]
    t = 0.2 + len(seq) * g + 0.12
    rep += [(t + i * 0.11, 3, 0.05, "confirm") for i in range(4)]                 # jack on RIGHT
    t += 4 * 0.11 + 0.15
    rep += [(t, 0, 0.09, "confirm"), (t, 3, 0.09, "confirm")]                      # chord L+R
    t += 0.3
    rep += [(t, 1, 0.55, "confirm"), (t + 0.04, 2, 0.55, "confirm")]               # long hold D+U
    return singles, slow, rep, t + 0.55 + 0.9

class Lane:
    def __init__(s):
        s.anim = "static"; s.t = 0.0; s.timer = -1.0
    def play(s, name):
        s.anim = name; s.t = 0.0; s.timer = -1.0

PHASES = []   # (name, caption, timescale, events, length_game_seconds)
def phases_for_segment():
    singles, slow, rep, rep_len = build_segment_events()
    return [("singles", "SINGLE PRESSES  -  real time", 1.0, singles, 5.4),
            ("slow", "SLOW MOTION  0.25x  -  all four lanes at once", 0.25, slow, 1.1),
            ("repeat", "REPEATED INPUTS  -  stream, jack, chord, hold  (hit / confirm frames)", 1.0, rep, rep_len)]

def run_all():
    """Returns list of per-video-frame dicts and the audio events. Everything is deterministic."""
    frames = []       # each: dict(kind, ...)
    sounds = []       # video-time seconds
    vt = 0.0
    dt_v = 1.0 / FPS
    last_sound = -10.0

    def add_card(seconds, card):
        nonlocal vt
        n = int(round(seconds * FPS))
        for i in range(n):
            frames.append(dict(card=card, ci=i, cn=n))
        vt += seconds

    add_card(4.0, "intro")
    for sid, (style_id, num, name, desc) in enumerate(NEW_STYLES):
        # segment: 1.3 s title + three phases + 0.6 s tail
        rig = R.Rig()
        lanes = [Lane() for _ in range(4)]
        keydown = [False] * 4
        def play_phase(pname, caption, tscale, events, length, lead):
            nonlocal vt, last_sound
            game_dt = dt_v * tscale
            n = int(round((lead + length) / tscale * FPS))
            # build per-game-time schedule
            sched = []
            for (t0, ln, hold, mode) in events:
                sched.append((lead + t0, lead + t0 + hold, ln, mode))
            gt = 0.0
            for f in range(n):
                # key state at this game time
                for ln in range(4): keydown[ln] = False
                for (ts, te, ln, mode) in sched:
                    if ts - 1e-9 <= gt < te - 1e-9: keydown[ln] = True
                # animation state machine (StrumlineNote / PlayState logic)
                for ln in range(4):
                    L = lanes[ln]
                    pressed_edge = keydown[ln] and not rig.prev[ln]
                    if pressed_edge:
                        mode = "press"
                        for (ts, te, l2, m) in sched:
                            if l2 == ln and ts - 1e-9 <= gt < te - 1e-9: mode = m
                        L.play(mode)
                    elif (not keydown[ln]) and rig.prev[ln]:
                        L.play("static")
                    # confirm -> static after finish + 0.15 s (player), even if the key is still down
                    L.t += game_dt
                    if L.anim == "confirm":
                        if L.t >= CONFIRM_DUR and L.timer < 0: L.timer = 0.0
                        if L.timer >= 0:
                            L.timer += game_dt
                            if L.timer >= CONFIRM_STATIC_AFTER: L.play("static")
                    rig.held[ln] = keydown[ln]
                # sound: one per frame max, >= 20 ms apart (same gating as ReceptorFX.hxc)
                edge_any = any(keydown[ln] and not rig.prev[ln] for ln in range(4))
                R.step(rig, game_dt, style_id)
                if edge_any and (vt + f * dt_v) - last_sound >= 0.02:
                    sounds.append(vt + f * dt_v); last_sound = vt + f * dt_v
                frames.append(dict(card=None, seg=sid, phase=pname, caption=caption, ts=tscale, held=list(keydown),
                                   lanes=[(L.anim, L.t) for L in lanes], out=list(rig.out), style=style_id,
                                   ex=list(rig.ex), ey=list(rig.ey), esx=list(rig.esx), eact=list(rig.eact),
                                   px=list(rig.px), py=list(rig.py), sx=list(rig.sx),
                                   rt=list(rig.rt), rstr=list(rig.rstr), fi=f, fn=n))
                gt += game_dt
            vt += n * dt_v
        # title lead-in with receptors at rest
        lead_frames = int(1.3 * FPS)
        for f in range(lead_frames):
            frames.append(dict(card=None, seg=sid, phase="title", caption="", ts=1.0, held=[False] * 4,
                               lanes=[("static", 0.0)] * 4, out=[(0, 0, 1, 1, 0, 1)] * 4, style=style_id,
                               ex=[0] * 12, ey=[0] * 12, esx=[1] * 12, eact=[False] * 12, px=[0] * 4, py=[0] * 4, sx=[1] * 4,
                               rt=[-1] * 4, rstr=[1] * 4, fi=f, fn=lead_frames))
        vt += 1.3
        for (pname, caption, tscale, events, length) in phases_for_segment():
            play_phase(pname, caption, tscale, events, length, 0.15)
        # settle tail (rest, receptors must be exactly back)
        for f in range(int(0.7 * FPS)):
            R.step(rig, dt_v, style_id)
            frames.append(dict(card=None, seg=sid, phase="tail", caption="back at rest", ts=1.0, held=[False] * 4,
                               lanes=[(L.anim, L.t) for L in lanes], out=list(rig.out), style=style_id,
                               ex=list(rig.ex), ey=list(rig.ey), esx=list(rig.esx), eact=list(rig.eact),
                               px=list(rig.px), py=list(rig.py), sx=list(rig.sx), rt=list(rig.rt), rstr=list(rig.rstr), fi=f, fn=int(0.7 * FPS)))
        vt += 0.7
        # sanity: everything is back to rest exactly
        assert all(rig.resting), ("not at rest after segment", name, rig.resting)
        assert all(abs(v) < 1e-9 for v in rig.px + rig.py), "offset drift"
    add_card(5.0, "outro")
    return frames, sounds

# ---------------------------------------------------------------- per-frame drawing
def lane_frame(lane, anim, t):
    fr = ANIMS[(lane, anim)]
    idx = int(t * PRESS_FPS)
    if anim == "static": idx = 0
    return fr[min(idx, len(fr) - 1)]

def draw_receptors(canvas, F):
    style_id = F["style"]
    # 1) extras first (rings, ghosts) - in the mod they are inserted in front of nothing but behind the strumline
    for ln in range(4):
        cx, cy = LANE_X[ln], LANE_Y
        px, py, osx, osy, ang, alp = F["out"][ln]
        anim, t = F["lanes"][ln]
        img = lane_frame(ln, anim, t)
        if style_id == R.SHOCK and F["rt"][ln] >= 0:
            u = min(1.0, F["rt"][ln] / R.RING_DUR)
            ease = 1 - (1 - u) ** 3
            radius = HIT_W * 0.38 + HIT_W * 0.24 * ease
            sc = radius / 122.0 * Z
            fade = 1 - u
            draw_sprite(canvas, RING, cx, cy, sc, sc, 0, 0.95 * F["rstr"][ln] * fade * math.sqrt(fade), tint=LANE_COLORS[ln])
        if style_id == R.ECHO:
            for g in range(3):
                n = ln * 3 + g
                if not F["eact"][n]: continue
                sep = abs(F["ex"][n] - F["px"][ln]) + abs(F["ey"][n] - F["py"][ln]) + 60 * abs(F["esx"][n] - F["sx"][ln])
                strength = min(1.0, sep / 3)
                draw_sprite(canvas, img, cx + F["ex"][n] * Z, cy + F["ey"][n] * Z, SCALE * Z * F["esx"][n], SCALE * Z * F["esx"][n],
                            ang, R.ECHO_A[g] * strength)
    # 2) the receptors themselves
    for ln in range(4):
        cx, cy = LANE_X[ln], LANE_Y
        px, py, osx, osy, ang, alp = F["out"][ln]
        anim, t = F["lanes"][ln]
        draw_sprite(canvas, lane_frame(ln, anim, t), cx + px * Z, cy + py * Z, SCALE * Z * osx, SCALE * Z * osy, ang, alp)

# static per-segment text layers
def seg_layers():
    layers = []
    for (sid_, num, name, desc) in NEW_STYLES:
        items = [(f"STYLE {num} / 10", (96, 70), 30, False, (255, 154, 46, 255), "la"),
                 (name, (96, 108), 84, True, (255, 255, 255, 255), "la"),
                 (desc, (96, 214), 28, False, (225, 225, 235, 255), "la")]
        layers.append(text_layer((W, H), items))
    return layers
LANE_LABELS = text_layer((W, H), [(LANE_NAMES[i], (LANE_X[i], 830), 30, True, (255, 255, 255, 235), "ma") for i in range(4)])
FOOTER = text_layer((W, H), [
    ("Receptor FX v0.1.4 (experimental)   |   real atlas: gameplay/notestyles/funkin/note-strumline   |   real sound: ClickDown.ogg   |   PRESS SOUND on, volume 100%",
     (W / 2, H - 70), 19, False, (200, 200, 215, 255), "ma"),
    ("Harness render: motion = port of ReceptorFX.hxc stepRig(). Not a capture of the running game.",
     (W / 2, H - 42), 19, False, (255, 190, 120, 255), "ma")])
PHASE_CAPS = {}
def phase_cap(caption):
    if caption not in PHASE_CAPS:
        PHASE_CAPS[caption] = text_layer((W, 60), [(caption, (W / 2, 8), 30, True, (255, 154, 46, 255), "ma")])
    return PHASE_CAPS[caption]

INTRO = text_layer((W, H), [
    ("RECEPTOR FX", (W / 2, 250), 120, True, (255, 255, 255, 255), "ma"),
    ("v0.1.4  -  Animation Showcase", (W / 2, 390), 54, True, (255, 154, 46, 255), "ma"),
    ("Five new receptor press styles for V-Slice 0.8.x / 0.9 Preview #4", (W / 2, 500), 32, False, (225, 225, 235, 255), "ma"),
    ("6 IMPACT RECOIL    7 ORBIT SNAP    8 ECHO TRACE    9 SHOCKWAVE    10 LANE CASCADE", (W / 2, 590), 34, True, (255, 255, 255, 255), "ma"),
    ("Real FNF receptor atlas + real FNF click sound, resolved through the game's NoteStyle data.", (W / 2, 720), 26, False, (200, 200, 215, 255), "ma"),
    ("The motion is rendered by a standalone harness that uses the same spring equations and constants as the mod.", (W / 2, 762), 26, False, (255, 190, 120, 255), "ma"),
    ("This is NOT a capture of the running game (the game could not be launched in the build environment).", (W / 2, 804), 26, False, (255, 190, 120, 255), "ma")])
OUTRO = text_layer((W, H), [
    ("Settings > RECEPTOR FX button on the Main Menu", (W / 2, 300), 46, True, (255, 255, 255, 255), "ma"),
    ("10 styles, scrollable list, live preview", (W / 2, 380), 34, False, (225, 225, 235, 255), "ma"),
    ("PRESS SOUND: on/off + volume + PREVIEW SOUND   (keys: T / V / P)", (W / 2, 440), 34, False, (225, 225, 235, 255), "ma"),
    ("Styles 1-5 and all v0.1.3 settings are unchanged.", (W / 2, 520), 30, False, (200, 200, 215, 255), "ma"),
    ("Harness render - see README.txt / DEV_REPORT.txt for what was and was not tested.", (W / 2, 640), 28, False, (255, 190, 120, 255), "ma")])

def compose(F, seg_text):
    canvas = BG.copy()
    if F["card"] == "intro":
        a = min(1.0, F["ci"] / 20.0)
        layer = INTRO.copy(); layer.putalpha(layer.getchannel("A").point(lambda p: int(p * a)))
        canvas.alpha_composite(layer)
        # four resting receptors under the text
        for ln in range(4):
            draw_sprite(canvas, lane_frame(ln, "static", 0), LANE_X[ln], 930, SCALE * Z * 0.6, SCALE * Z * 0.6, 0, a)
        return canvas
    if F["card"] == "outro":
        a = min(1.0, F["ci"] / 20.0)
        layer = OUTRO.copy(); layer.putalpha(layer.getchannel("A").point(lambda p: int(p * a)))
        canvas.alpha_composite(layer)
        return canvas
    sid = F["seg"]
    a = 1.0
    if F["phase"] == "title": a = min(1.0, F["fi"] / 18.0)
    lay = seg_text[sid]
    if a < 1.0:
        lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda p: int(p * a)))
    canvas.alpha_composite(lay)
    canvas.alpha_composite(LANE_LABELS)
    draw_receptors(canvas, F)
    # key indicators (shows the real press timing)
    dr = ImageDraw.Draw(canvas)
    for ln in range(4):
        x0 = LANE_X[ln] - 70; y0 = 880
        col = LANE_COLORS[ln]
        if F["held"][ln]:
            dr.rounded_rectangle((x0, y0, x0 + 140, y0 + 26), 8, fill=col + (255,))
        else:
            dr.rounded_rectangle((x0, y0, x0 + 140, y0 + 26), 8, fill=(255, 255, 255, 28), outline=(255, 255, 255, 70))
    if F["caption"]:
        canvas.alpha_composite(phase_cap(F["caption"]), dest=(0, 292))
    canvas.alpha_composite(FOOTER)
    return canvas

def build_audio(sound_times, total_seconds):
    # decode the real game sound
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", SOUND, "-f", "f32le", "-ac", "2", "-ar", "48000", "-"],
                         capture_output=True, check=True).stdout
    snd = np.frombuffer(raw, np.float32).reshape(-1, 2)
    sr = 48000
    n = int(total_seconds * sr) + sr
    mix = np.zeros((n, 2), np.float32)
    for t in sound_times:
        i = int(round(t * sr))
        seg = snd[: max(0, n - i)]
        mix[i:i + len(seg)] += seg          # a new press restarts the sound in-game; clicks are 60 ms so they never overlap here
    mix = np.clip(mix, -1, 1)
    pcm = (mix * 32767).astype("<i2")
    with wave.open("/home/claude/work/out/showcase_audio.wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    frames, sounds = run_all()
    total = len(frames) / FPS
    print("frames", len(frames), "seconds", round(total, 2), "sounds", len(sounds))
    seg_text = seg_layers()
    if mode == "sheet":
        # contact sheet of chosen frames for visual checks
        picks = [int(x) for x in sys.argv[2:]]
        for p in picks:
            compose(frames[p], seg_text).convert("RGB").save(f"/home/claude/work/out/frame_{p:05d}.png")
        sys.exit(0)
    build_audio(sounds, total)
    out = "/home/claude/work/out/ReceptorFX_v0.1.4_Animation_Showcase.mp4"
    cmd = ["ffmpeg", "-y", "-nostdin", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", "/home/claude/work/out/showcase_audio.wav",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i, F in enumerate(frames):
        p.stdin.write(compose(F, seg_text).convert("RGB").tobytes())
        if i % 300 == 0: print("frame", i, "/", len(frames), flush=True)
    p.stdin.close(); p.wait()
    json.dump({"frames": len(frames), "seconds": total, "sound_events": len(sounds)}, open("/home/claude/work/out/showcase_stats.json", "w"))
    print("done", out)
