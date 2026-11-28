# Receptor FX  (Prototype v0.1.4, experimental)

A Friday Night Funkin' **V-Slice** mod (HScript `.hxc` modules) that animates the player's receptor arrows when you press them.
Targets V-Slice **0.8.x** and **0.9 Feature Preview #4**. Purely visual: it never touches input, hit windows, judgement or score.

> **Status:** written by reading the engine source; **never compiled or run in the real game yet.** Please test before calling it compatible.
> See `docs/DEV_REPORT.txt` for what was and was not tested.

## Install
Copy the `Receptor FX` folder into the game's `mods` folder and enable it in the Mod Menu.
Main Menu -> **RECEPTOR FX** button (left side; or press `M`) opens the settings panel.

## Styles
| # | Name | Idea |
|---|------|------|
| 1 | OFF | vanilla |
| 2 | PRESS DOWN | sinks and shrinks while held |
| 3 | DIRECTIONAL | slides toward its direction |
| 4 | BOUNCE | squash & stretch |
| 5 | DIRECTIONAL POP | slide + size pop |
| 6 | IMPACT RECOIL | pull back, snap forward past rest, settle |
| 7 | ORBIT SNAP | quick rotational flick on a short arc |
| 8 | ECHO TRACE | faint ghost copies trail behind |
| 9 | SHOCKWAVE | thin ring + scale pulse |
| 10 | LANE CASCADE | ripple across neighbouring lanes |

Optional press sound (the game's own `ClickDown.ogg`), on/off + volume, off by default.

## Repo layout
- `Receptor FX/` - the mod (copy this into `mods/`)
- `AI_HANDOFF.md` - full context for another AI/developer continuing the work (**start here if you are an AI**)
- `CHANGELOG.md`
- `docs/` - development & compatibility report, showcase video (harness render, not a game capture)
- `tools/static_check.py` - checks `.hxc` imports/brackets against engine source trees
- `tools/showcase_harness/` - Python port of the animation maths, 27 tests, and the video renderer

License: Apache-2.0
