"""Logic port of updateDrag / rowAt / thumbHit from ReceptorFXMenu.hxc (v0.1.7), to catch maths mistakes.
It is a Python re-statement of the same formulas, NOT the real HScript, and it does not run inside the game."""
import math

class Panel:
    def __init__(s, n=10, vis=6, rowH=58, listRowY=135.0):
        s.n, s.vis, s.rowH, s.listRowY = n, vis, rowH, listRowY
        s.scrollPos = s.scrollGoal = 0.0
        s.maxScroll = n - vis
        s.trackY = 100.0; s.trackH = vis * rowH - 14; s.thumbH = max(34, s.trackH * vis / n)
        s.trackX = 600.0; s.trackW = 12
        s.listVX, s.listVY, s.listVW, s.listVH = 36, listRowY - 6, 546, vis * rowH - 2
        s.mode = 0; s.moved = False; s.row = -1; s.vel = 0; s.last = 0; s.grab = 0; s.startY = 0; s.startScroll = 0
    def clamp(s, v): return max(0, min(v, s.maxScroll))
    def rowAt(s, y):
        i = int(math.floor((y - s.listRowY + 4) / s.rowH + s.scrollPos))
        return -1 if i < 0 or i >= s.n else i
    def thumbTop(s): return s.trackY + (s.trackH - s.thumbH) * (s.scrollPos / s.maxScroll)
    def thumbHit(s, x, y):
        t = s.thumbTop()
        return s.trackX - 24 <= x <= s.trackX + s.trackW + 24 and t - 14 <= y <= t + s.thumbH + 14
    def step(s, down, just, x, y, dt=1/60):
        tapped = -1
        if s.mode == 0:
            if just:
                if s.maxScroll > 0 and s.thumbHit(x, y): s.mode = 2; s.grab = y - s.thumbTop()
                elif s.listVX <= x <= s.listVX + s.listVW and s.listVY <= y <= s.listVY + s.listVH:
                    s.mode = 1; s.startY = y; s.startScroll = s.scrollPos; s.moved = False; s.row = s.rowAt(y); s.vel = 0; s.last = s.scrollPos
            return -1
        if down:
            if s.mode == 1:
                if not s.moved and s.maxScroll > 0 and abs(y - s.startY) > 14:
                    s.moved = True; s.startY = y; s.startScroll = s.scrollPos
                if s.moved:
                    s.scrollPos = s.clamp(s.startScroll - (y - s.startY) / s.rowH); s.scrollGoal = s.scrollPos
                    v = (s.scrollPos - s.last) / max(dt, 0.001); s.vel += (v - s.vel) * 0.4; s.last = s.scrollPos
            else:
                span = s.trackH - s.thumbH
                if span > 1 and s.maxScroll > 0:
                    s.scrollPos = s.clamp((y - s.grab - s.trackY) / span * s.maxScroll); s.scrollGoal = s.scrollPos
        else:
            if s.mode == 1:
                if not s.moved: tapped = s.row
                else: s.scrollGoal = s.clamp(s.scrollPos + s.vel * 0.15)
            s.mode = 0; s.moved = False
        return tapped

fails = 0
def check(name, cond):
    global fails
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: fails += 1

# 1. rows map to the band they are drawn in (row i spans listRowY + (i-scroll)*rowH - 4 ...)
p = Panel(); p.scrollPos = 2.0
check("rowAt centre of row 4 (slot 2)", p.rowAt(p.listRowY + 2 * 58 + 20) == 4)
check("rowAt above list is -1 or row>=0", p.rowAt(p.listRowY - 4 - 1) == 1)
p.scrollPos = 0.0
check("rowAt past the last row = -1", p.rowAt(p.listRowY + 10 * 58 + 5) == -1)

# 2. tap without moving selects the pressed row on release
p = Panel(); y = p.listRowY + 3 * 58 + 20; x = 200
p.step(True, True, x, y); r1 = p.step(True, False, x, y + 5); r2 = p.step(False, False, x, y + 5)
check("tap (5 px jitter) returns the row", r1 == -1 and r2 == 3)

# 3. drag up by 2 rows scrolls by 2 rows (after the 14 px dead zone, no jump) and selects nothing
p = Panel(); x = 200; y0 = 400.0
p.step(True, True, x, y0)
p.step(True, False, x, y0 - 20)       # crosses the dead zone: anchor moves here
s0 = p.scrollPos
p.step(True, False, x, y0 - 20 - 116)
check("no jump when the drag starts", abs(s0) < 1e-9)
check("2 rows of finger travel = 2 rows of scroll", abs(p.scrollPos - 2.0) < 1e-9)
check("drag release does not tap", p.step(False, False, x, y0) == -1)

# 4. clamped at both ends
p = Panel(); p.step(True, True, 200, 300); p.step(True, False, 200, 250); p.step(True, False, 200, -2000)
check("clamped at max", p.scrollPos == p.maxScroll)
p.step(True, False, 200, 5000)
check("clamped at 0", p.scrollPos == 0)

# 5. thumb: grabbing in the middle keeps the offset, extremes reach 0 and max
p = Panel(); p.scrollPos = 2.0; ty = p.thumbTop(); gy = ty + 10
p.step(True, True, p.trackX + 5, gy)
check("thumb grabbed", p.mode == 2)
p.step(True, False, p.trackX + 5, gy)
check("thumb does not jump when grabbed", abs(p.scrollPos - 2.0) < 1e-9)
p.step(True, False, p.trackX + 5, 9999); check("thumb to bottom = maxScroll", p.scrollPos == p.maxScroll)
p.step(True, False, p.trackX + 5, -9999); check("thumb to top = 0", p.scrollPos == 0)
p.step(False, False, 0, 0); check("thumb released", p.mode == 0)

# 6. a press outside the list and thumb does nothing
p = Panel(); p.step(True, True, 900, 300); check("press elsewhere ignored", p.mode == 0)

# 7. nothing to scroll (list fits): drag never scrolls, tap still selects
p = Panel(n=5, vis=5); p.step(True, True, 200, 300); p.step(True, False, 200, 200)
t = p.step(False, False, 200, 200)
check("short list: no scroll, release after movement is a tap", p.scrollPos == 0 and t == p.row)

# 8. flick leaves a goal beyond the release position, within bounds
p = Panel(); p.step(True, True, 200, 400)
for k in range(1, 8): p.step(True, False, 200, 400 - 22 * k)
at = p.scrollPos; p.step(False, False, 200, 0)
check("flick glides on (goal > position) and stays in range", p.scrollGoal >= at and p.scrollGoal <= p.maxScroll)

print("\n%d failure(s)" % fails)
raise SystemExit(1 if fails else 0)
