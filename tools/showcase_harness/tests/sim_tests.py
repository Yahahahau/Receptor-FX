#!/usr/bin/env python3
"""Tests for the Python port of ReceptorFX.hxc stepRig (rfxsim.py). These test the ALGORITHM, not the game."""
import sys, os, random, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import rfxsim as R
NAMES = ["OFF","PRESS DOWN","DIRECTIONAL","BOUNCE","DIRECTIONAL POP","IMPACT RECOIL","ORBIT SNAP","ECHO TRACE","SHOCKWAVE","LANE CASCADE"]
results = []
def check(name, ok, detail=""):
    results.append((name, ok, detail)); print(("PASS " if ok else "FAIL ") + name + (("  " + detail) if detail else ""))

def run_random(style, fps, seed, presses=300):
    rnd = random.Random(seed); r = R.Rig(); dt = 1 / fps
    for n in range(presses):
        lanes = [rnd.randrange(4)] if rnd.random() < 0.8 else [rnd.randrange(4), rnd.randrange(4)]
        hold = rnd.choice([0.03, 0.06, 0.1, 0.25, 0.5])
        for f in range(max(1, int(hold * fps))):
            for l in lanes: r.held[l] = True
            R.step(r, dt, style)
        for l in range(4): r.held[l] = False
        for f in range(int(rnd.choice([0.0, 0.03, 0.08, 0.2]) * fps)): R.step(r, dt, style)
    for f in range(int(2 * fps)): R.step(r, dt, style)
    return r

# 1. every style returns exactly to rest after random mashing at several frame rates (no drift, nothing left visible)
for style in range(10):
    ok = True; worst = 0.0
    for fps in (15, 20, 30, 60, 120, 144, 240):
        for seed in range(3):
            r = run_random(style, fps, seed * 7 + style)
            bad = (not all(r.resting)) or any(abs(v) > 0 for v in r.px + r.py + r.ang) or any(abs(v - 1) > 0 for v in r.sx + r.sy) \
                  or any(r.eact) or any(t >= 0 for t in r.rt) or any(abs(v - 1) > 0 for v in r.csc + r.al)
            if bad: ok = False
    check(f"rest-exact after 300 random presses x7 fps (15-240) x3 seeds: {NAMES[style]}", ok)

# 2. peak values are frame-rate independent (within 15%)
def peak(style, lane, fps):
    r = R.Rig(); dt = 1 / fps; pk = 0.0; pa = 0.0
    for f in range(int(0.8 * fps)):
        r.held[lane] = 0.02 <= f * dt < 0.27
        R.step(r, dt, style)
        pk = max(pk, abs(r.px[lane]) + abs(r.py[lane])); pa = max(pa, abs(r.ang[lane]))
    return pk, pa
for style in (R.RECOIL, R.ORBIT, R.ECHO):
    vals = [peak(style, 3, fps) for fps in (30, 60, 144, 240)]
    ref = vals[1]
    ok = all(abs(v[0] - ref[0]) <= 0.15 * max(ref[0], 1) and abs(v[1] - ref[1]) <= 0.15 * max(ref[1], 1) for v in vals)
    check(f"frame-rate independent peaks 30/60/144/240: {NAMES[style]}", ok, str([(round(a, 1), round(b, 1)) for a, b in vals]))

# 3. Impact Recoil: moves AGAINST its direction first, then PAST rest in its direction (all four lanes)
for lane in range(4):
    r = R.Rig(); dt = 1 / 60; back = 0.0; fwd = 0.0
    for f in range(60):
        r.held[lane] = 0.02 <= f * dt < 0.30
        R.step(r, dt, R.RECOIL)
        along = r.px[lane] * R.DIR_X[lane] + r.py[lane] * R.DIR_Y[lane]
        back = min(back, along); fwd = max(fwd, along)
    check(f"Impact Recoil lane {lane}: back {back:.1f}px then forward {fwd:.1f}px", back < -3 and fwd > 5 and fwd < 12)

# 4. Orbit Snap: swings one way, reverses, settles; direction-dependent sign/size; pivot stable
for lane in range(4):
    r = R.Rig(); dt = 1 / 60; a_max = 0.0; a_min = 0.0
    for f in range(90):
        r.held[lane] = 0.02 <= f * dt < 0.12
        R.step(r, dt, R.ORBIT); a_max = max(a_max, r.ang[lane]); a_min = min(a_min, r.ang[lane])
    sign_ok = (a_max > abs(a_min)) if R.ORBIT_SIGN[lane] > 0 else (abs(a_min) > a_max)
    check(f"Orbit Snap lane {lane}: swing {a_min:.1f}..{a_max:.1f} deg, reverses, back to 0", sign_ok and min(abs(a_min), a_max) > 3 and r.ang[lane] == 0.0)

# 5. Lane Cascade: pressed lane strongest; neighbours delayed and weaker; overlap guard under mashing
r = R.Rig(); dt = 1 / 60; peaks = [1.0] * 4; first = [None] * 4
for f in range(40):
    r.held[0] = 2 <= f < 20; R.step(r, dt, R.CASC)
    for j in range(4):
        s = r.out[j][2]
        peaks[j] = max(peaks[j], s)
        if first[j] is None and j > 0 and s > 1.004: first[j] = f
check("Lane Cascade: pressed lane strongest", peaks[0] > max(peaks[1:]) + 0.02, str([round(p, 3) for p in peaks]))
check("Lane Cascade: neighbours respond later the further away", first[1] < first[2] < first[3], str(first))
rr = R.Rig(); was = [False] * 4; last_start = [None] * 4; gaps = []
for f in range(600):                                  # 10 s of mashing lane 0 at 15 Hz
    rr.held[0] = (f % 4) < 2; R.step(rr, dt, R.CASC)
    for j in range(1, 4):
        active = rr.ct[j] > -900
        if active and not was[j]:
            if last_start[j] is not None: gaps.append((f - last_start[j]) * dt)
            last_start[j] = f
        was[j] = active
check("Lane Cascade: a lane that is still pulsing is never re-triggered (min gap between pulses >= pulse length)",
      len(gaps) > 5 and min(gaps) >= R.CASC_DUR - 1e-6, f"{len(gaps) + 3} pulses in 10 s, min gap {min(gaps):.3f}s")

# 6. Echo ghosts: only visible while moving, hidden at rest; Shockwave ring lifetime
r = R.Rig(); vis = 0; dt = 1 / 60
for f in range(120):
    r.held[1] = 5 <= f < 30; R.step(r, dt, R.ECHO); vis += any(r.eact[3:6])
check("Echo Trace: ghosts appear while moving and are gone at rest", 5 < vis < 80 and not any(r.eact), f"{vis} frames visible")
r = R.Rig(); ring = 0
for f in range(60):
    r.held[2] = 3 <= f < 6; R.step(r, dt, R.SHOCK); ring += r.rt[2] >= 0
check("Shockwave: ring lives ~0.34 s per press", 18 <= ring <= 24, f"{ring} frames at 60 fps")

# 7. Style switch mid-hold returns everything to rest
r = R.Rig()
for f in range(30): r.held[1] = True; R.step(r, 1 / 60, R.ORBIT)
for f in range(30): r.held[1] = True; R.step(r, 1 / 60, R.PD)
r.held[1] = False
for f in range(120): R.step(r, 1 / 60, R.PD)
check("Style switch ORBIT -> PRESS DOWN mid-hold, then release: back to rest", all(r.resting) and r.ang[1] == 0.0)

bad = [n for n, ok, _ in results if not ok]
print(f"\n{len(results) - len(bad)}/{len(results)} passed")
sys.exit(1 if bad else 0)
