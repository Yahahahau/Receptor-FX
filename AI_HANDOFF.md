# AI HANDOFF - Receptor FX (read this first)

Context file so another AI (e.g. ChatGPT) or developer can continue this project without the original chat.
Current version: **Prototype v0.1.12**. Last updated 2026-11-28.

## 0. The user and how to work with them
- The owner (GitHub: Yahahahau) writes **Thai**; reply in Thai, keep code/identifiers in English. Works mostly on a **phone** (mobile build of V-Slice), so UI must be touch-friendly.
- Their standing rules for this project:
  - **Do not claim compatibility before real in-game tests.** Say plainly what was only read/simulated.
  - Never hard-code menu positions; derive layout from what is on screen. Don't assume APIs are identical between game versions - inspect source first, use adapters. Don't invent APIs.
  - Fix real errors, don't hide them (the panel shows "Last error"). Don't silently ignore failures; record unresolved issues.
  - No Custom Animation Editor in the early versions. Hand-drawn/animated UI art is deferred to a later version (UI is plain shapes + text now).
  - Incremental changes: don't rewrite from scratch or regress earlier functionality. Keep the existing five styles and ids unchanged.
- Button label: v0.1.6 uses "MOTION" (my recommendation; owner has not explicitly confirmed). Regenerate with `python3 tools/button_art/make_button.py "Receptor FX/images/receptorfx" --label NAME`.

## 1. What the mod is
Two HScript modules in `Receptor FX/scripts/modules/`:
- `ReceptorFX.hxc` - class `ReceptorFXCore extends Module`, id `receptorfx.core`, priority 50. Animation engine, 10 styles, extra sprites, press sound, settings, gameplay hook.
- `ReceptorFXMenu.hxc` - class `ReceptorFXMenu extends Module`, id `receptorfx.menu`, priority 60. Main Menu button + settings panel + preview. Talks to the core only through `ModuleHandler.getModule("receptorfx.core").scriptCall(name, args)`.
- `_polymod_meta.json` (api_version "0.8.0", mod_version "0.1.4"), `shared/images/receptorfx/panelbg.png` (panel background; the mod falls back to a plain colour if missing).

### Core public API (scriptCall)
`getStyle`, `setStyle(style, save)`, `getSoundEnabled`, `getSoundVolume`, `setSound(enabled, volume, save)`, `playPressSound(force)`,
`makeRig(sprites)`, `stepRig(rig, elapsed, style)`, `releaseRig(rig)`, `attachEffects(rig, host, beforeObj, cameras)`, `destroyRig(rig)`,
`isPressAnim(receptor)`, `engineLabel`, `isPreviewEngine`, `reportError(msg)`; fields `styleNames`, `styleDescriptions`, `lastError`.

### Settings (Save.instance.getModOptions("receptor-fx"))
`{style:Int 0..9, soundEnabled:Bool, soundVolume:Float 0..1, theme:Int 0..5}`. Old saves only have `style`; the other keys default to false / 0.5 / 0. Core API also has `getTheme`, `getThemeCount`, `setTheme(theme, save)`.
Style ids: 0 OFF, 1 PRESS DOWN, 2 DIRECTIONAL, 3 BOUNCE, 4 DIRECTIONAL POP, 5 IMPACT RECOIL, 6 ORBIT SNAP, 7 ECHO TRACE, 8 SHOCKWAVE, 9 LANE CASCADE. **Never renumber.**

## 2. Animation engine (core design - keep it)
- Runs from `FlxG.signals.postUpdate` (after the whole game update) with a **watchdog fallback** on the module's `onUpdate` (engages if the signal was silent for >6 update calls). Hook is re-registered (remove+add) on every state change because modules can be built on a loading thread.
- Each receptor has damped springs for offset x/y, scale x/y and (v0.1.4) rotation. Integration is sub-stepped (1/120 s, max elapsed 0.1 s), scale clamped 0.5-1.6, no allocation per frame/press (arrays built once in `makeRig`).
- Output is applied as a **delta on top of what the game set** and removed exactly next frame (`applyToSprite`): `x/y`, `scale`, `angle`, `alpha`. Resting receptors are skipped entirely. `releaseRig` restores everything.
- "Held" = `Strumline.isKeyHeld(dir)` OR receptor animation is press/confirm/confirm-hold (covers Botplay and the player-confirm-falls-back-to-static case). Sound uses real key state only (`rig.keyMode`, `rig.kd`).
- Per-style numbers are at the top of `ReceptorFX.hxc` (`RECOIL_*`, `ORBIT_*`, `ECHO_*`, `SHOCK_*`, `RING_*`, `CASCADE_*`) and in `stepRig`. **`tools/showcase_harness/rfxsim.py` is a line-by-line Python port with the same constants; change both together** and re-run `tools/showcase_harness/tests/sim_tests.py`.
- Orbit Snap: position is derived from the angle (lever arc), so angle 0 <=> offset 0 (no drift). The game re-centres `origin` (centerOffsets/centerOrigin) on every animation change, so rotating about `origin` = rotating about the receptor centre.
- Lane Cascade is visual only (timers on the rig). Echo Trace ghosts = FlxSprites sharing the receptor's `frames`, chasing with softer springs. Shockwave ring = one 256px bitmap drawn with `FlxSpriteUtil.drawCircle`, shared by 4 sprites, tinted per lane.
- Extra sprites are inserted into the host group directly before the strumline (`attachEffects`), `zIndex = before.zIndex - 1`, same cameras. Failure only disables those two styles (`rig.fxFailed`) and reports an error.
- Press sound: `FunkinSound.load(Paths.sound("chartingSounds/ClickDown"), 1.0, false, false, false, true)` once, then `play(true)` per press; fallback ClickUp; min gap 20 ms; at most one per frame.

## 3. Settings panel (Menu module)
- Button: FlxSprite + FlxText on `camControls`/main camera, constant size, position found by obstacle detection (menu items are a column obstacle; HUD sprites too), throttled relayout, health check every 0.25 s rebuilds it if state/camera/membership is gone.
- Panel: a `MusicBeatSubState` (falls back to `FlxSubState`) with its **own overlay FlxCamera** (`bgColor=0x00000000`, added last) so mobile Options/Back buttons can't cover it. Main Menu state frozen while open (`persistentUpdate=false`).
- Open/close animation uses parallel arrays (`animObjs/animBX/animBY/animDX/animDY/animDelay/animAlpha`), ease-out cubic, closing at 3x speed. v0.1.4 adds a scrolling list (`visRows`, `scrollPos`, `barPos`, `layoutRows`) and a sound card.
- Preview: 4 real `StrumlineNote`s (default note style) that are only faded, never moved, so they never fight the rig's delta offsets; hit boxes are invisible `makeBox` sprites tested with `TouchUtil.overlaps(sprite, panelCam)`.
- Keys in the panel: UP/DOWN, wheel, ENTER/BACK; **T** sound on/off, **V** volume +10%, **P** play sound. (Not S/A/D/W: those are note keys.)

## 4. Engine facts verified from source (V-Slice 0.8.7 and Preview #4, commit f0c1d9c)
- Preview 4 has a new asset system (`funkin.assets.*`, `FunkinAssetCache`) with a compat `Paths` map so legacy-layout mods (`shared/images/...`) still load. Detect with `ReflectUtil.getClassNameOf("funkin.assets.FunkinAssetCache")`.
- Receptor atlas: P4 `gameplay/notestyles/funkin/note-strumline.png/.xml` (frames `pressLeft0001`...), 0.8.x `preload/images/StrumlineNotes.*` (frames `left press0000`). Prefixes/scale 0.7 come from the NoteStyle JSON; never hard-code frame names.
- Sounds: 0.8.x `preload/sounds/chartingSounds/ClickDown.ogg`; P4 `ui/editors/chart-editor/charting-sounds/click-down.ogg` (byte-identical).
- `Strumline.getByDirection`, `isKeyHeld`, `strumlineNotes` exist in all; Strumline zIndex 1001 in PlayState, cameras `[camHUD]`.
- `MainMenuState.canInteract` is a getter backed by `uiStateMachine`. The Options button lives on `camControls` (a FunkinCamera added after the main one). `FlxCamera` defaults to an opaque bgColor. `FunkinSprite.makeSolidColor` shares a cached 2x2 graphic, so the mod uses `FlxSprite.makeGraphic(1,1,color,true)` + scale.
- HScript: `override` required on module callbacks; no `static`/`final`/`?.`/`??`; instance fields only.
- Reference sources (not in this repo): FunkinCrew/Funkin (tag v0.8.x; preview/public-playtest commit f0c1d9c) and FunkinCrew/funkin.assets.

## 4f. v0.1.12 - ROOT CAUSE FOUND (button vanishing)
- `PlayState.performCleanup()` -> `dispatchEvent(DESTROY)` -> `ModuleHandler.callEvent` reaches EVERY module at the end of every song. Never treat `onDestroy` as "mod unloaded". Both modules now defer: `destroyPending`, then `stillRegistered()` (token via `scriptCall("getInstanceToken")`), `shutDown()` only on a real reload.

## 4e. v0.1.11 notes (button vanishes after Freeplay)
- Still not reproduced; fix is by source reading only. Facts: Freeplay (Preview) is opened with `Transition.openSubState` -> `FlxStateUtil.openSubStateAtTop`, FlxG.state stays the same MainMenuState; Freeplay has its OWN `camControls` (MusicBeatSubState) removed in its destroy; on close `MainMenuState.closeSubState` resets only the STOCK optionsButton/backButton (idle anim + resetCallbacks). Nothing else of the stock touches our button, so we do the same ourselves in `returnedToMenu()` (called from `tickSpriteButton` when `st.subState` goes non-null -> null).
- Added: health check restores `visible`/`alive`, rebuilds if `graphic.isDestroyed`; stock alpha followed only when `st.canInteract == false && st.subState == null`.
- If the owner still sees it vanish: ask for the `[ReceptorFX]` trace lines / panel "Last error".

## 4b. v0.1.5 notes (button vanishing + low-end)
- Owner reported again: the Main Menu button disappears every time they come back to the menu (after songs/Freeplay). **Root cause still unproven.** Facts established from source:
  - `FreeplayState.build()` returns `new MainMenuState(true)` with Freeplay as a substate; PlayState/Story return via `FlxG.switchState(new MainMenuState())`; `MainMenuState.create()` does `FlxG.cameras.reset(new FunkinCamera('mainMenu'))`, then `super.create()` last. `ModuleHandler.onStateSwitchComplete` fires on `FlxG.signals.postStateSwitch` (after `create`). Module cache is only cleared by `forceReloadAssets` (debug/hot reload) so `onDestroy` is not the cause. Preview 4 adds `Transition` (loading substates) and `QuickPanelState`.
  - So v0.1.5 is defensive: immediate rebuild + back-off, re-add / re-camera / bring-to-front (max 6 per screen), second `postStateSwitch` listener, stale-camera fallback. If it still happens, ask for the exact route and the panel's "Last error"; consider logging button state to a visible overlay.
- Low-end flag: smoothed frame time (`frameAvg`, alpha 0.04) -> `lowEnd` on > 32 ms, off < 22 ms, in BOTH modules independently. Effects listed in README.txt "CHANGES IN 0.1.5". `MAX_STEPS = 3` is mirrored in `rfxsim.py`.

## 4c. v0.1.6 Main Menu picture button (learned from Mobile Like PC v1.7.0)
- The owner uses **Mobile Like PC** (MLPC, Apache-2.0) and sent it as a reference. MLPC builds its "ARROWS" button with `Type.createInstance(FunkinOptionsButton, [x, y, callback, instant])`, replaces `frames` with its own Sparrow atlas (idle/hold/confirm), adds it to `FlxG.state` on `state.camControls`, places it at `optionsButton.y - height - 15`, mirrors the stock button's alpha, sets `active/enabled = canInteract || confirming`, and on return calls `resetCallbacks()` + `animation.play("idle")`. It builds on `onStateChangeEnd` (targetState isOfType MainMenuState) and removes on `onStateChangeBegin`.
- Receptor FX does the same (`tickSpriteButton`, `createSpriteButton`, `placeSpriteButton`, `dropSpriteButton` in ReceptorFXMenu.hxc) but keeps its own health checks, and stacks above MLPC's button instead of overlapping it. Class path: 0.8.x `funkin.mobile.ui.mainmenu.FunkinOptionsButton`, P4 `funkin.touch.ui.FunkinOptionsButton`. Fallback: v0.1.5 text button (`spriteMode = 0`).
- Do not copy MLPC art/code into this repo; only the technique.
- **v0.1.8:** the owner supplied their own animated button ("Button Motion.zip", 96 frames, label MOTION, 8410x6817 - too big for phone GPUs). `tools/button_art/repack_motion.py <src> "Receptor FX/images/receptorfx" 0.28` makes `motionButton.png/.xml` (2400x2578, 287x287 frames, names idle/hold/confirm). `make_button.py` is now only a generator for a placeholder. Animations: idle loops, hold loops, confirm once.
- **Position rule (owner requirement: the button must stay close to the screen edge like MLPC's):** `placeSpriteButton` = MLPC's formula (x centred on the stock Options button, y = its top - h - 15), climbs above other mods' buttons in the same column, shrinks (x0.88, <= 8 times) when the column is full, and only as a last resort goes right of the Options button. Never reintroduce 'go right first'. Mock: `docs/v0.1.8_button_layout_mock.png`. Untested in the game.

## 4d. v0.1.7 box skins, themes, drag scrolling, masked list (owner's Box ui)
- Art: the owner drew 4 rounded boxes (`shared/images/receptorfx/boxui.png/.xml`, from "Box ui.zip", made with Hat Packer). Cells are 258x258 with the picture 256x256 at +1 px; Type-A (x0,y258) dark fill/white outline, Type-B (x0,y0) fill 211, Type-C (x258,y0) white fill/dark outline, Type-D (x516,y0) fill 219. Constants `BOX_X/BOX_Y/BOX_PAD/BOX_ART/BOX_CORNER(48)` in ReceptorFXMenu.hxc. **Keep all four**; the owner wants them for future UI.
- Skins (v0.1.9): **do not read pixels from loaded pictures.** V-Slice Preview disposes the pixel data after the GPU upload (`FunkinAssetCache` / `Assets.getBitmapData(..., !needsPixelData)`; only `Paths.image(k).withPixelData()` keeps it), which made v0.1.7's baked boxes (copyPixels/draw) come out empty - the owner's screenshot showed no boxes at all. Now `loadBoxFrames` builds one `FlxAtlasFrames` over the sheet's graphic with 4 styles x 9 pieces; `makeSkin` returns a `FlxSpriteGroup` of 9 sprites (`animation.frameIndex = style*9+i`), `layoutSkin` scales/places them (also used to resize the volume fill); `setObjAlpha` sets alpha per piece (the group's own alpha is never used; `animGroup[]` marks group elements); `addSkin(role, ...)` registers it for the open animation and recolouring (`group.color`). Falls back to `makeBox` and reports under 'Last error'.
- Colour: `sprite.color` (multiply) from `roleColor(role, themeMain[themeIdx])`; `roleAlpha` gives the slightly see-through look; background = `panelbg_tint.png` (grey copy of panelbg) tinted with `mixColor(main, black, BG_DARK)`. Themes are `themeNames/themeMain`; the core only stores the index.
- Masking: `listCam` = `FlxCamera(x,y,w,h,1)` with `scroll.set(x,y)`, added after `panelCam`; list objects (selection bar, labels) have `scrollFactor(1,1)` so world == screen coordinates. Hit boxes (`rowBoxes` etc.) are still plain geometry tested against `panelCam`.
- Drag: `readPointer()` uses `TouchUtil.touch.getWorldPosition(panelCam, touchPt)` (FlxTouch on phones, FlxMouse on desktop; the game itself uses the same call). `updateDrag`: press on the list -> drag mode 1 (14 px dead zone, no jump, flick via `dragVel`), tap = release without moving -> row; press on the handle -> mode 2. `scrollGoal` replaces the old "always recentre on the cursor" (keys still recentre; taps only scroll as far as needed). Logic port + tests: `tools/showcase_harness/tests/drag_tests.py`.
- Mock: `python3 -I tools/panel_mock/render_panel_mock.py "Receptor FX" <outdir>` (PIL, same layout numbers; AtlasText/preview arrows are placeholders).
- **Untested in the game.** Things to check first: boxes visible and not seamed; tint colours; list clipped; dragging with a finger; theme persists; "Last error" text.

## 5. History of real bugs (so they are not re-introduced)
1. Panel was covered by mobile Options/ARROWS buttons -> own overlay camera, hide the Main Menu button while open.
2. Preview arrows ran off screen -> slots computed from the safe area.
3. Button size varied with the selected item -> constant size.
4. Button missing / unpressable after a song or Story return (root cause not proven) -> health checks + rebuild, hook re-registration on state change, dual drivers, panel as MusicBeatSubState. **Owner has not confirmed this is fixed.**
5. Animation lost after changing songs -> hook re-registration, press/confirm detection plus `isKeyHeld`, per-strumline error blocking, settings re-read if the first load failed. **Not confirmed.**
6. Cards overlapped (gap 4px) -> column gap 64.

## 6. Status (be honest about it)
- **Nothing has been compiled or run in the game.** No Haxe compiler was available when writing (downloads blocked). Validation so far: `tools/static_check.py` (imports resolved against engine source trees, bracket balance), the Python port + 27 tests, asset inspection.
- The showcase video `docs/ReceptorFX_v0.1.4_Animation_Showcase.mp4` is a **harness render** (real atlas + real sound + ported maths), not a game capture.
- Unresolved list: `docs/DEV_REPORT.txt` section 5 (sound path on Preview 4, ghost insertion into PlayState, ring colours fixed to default FNF lane colours, preview uses default NoteStyle, touch-drag scrolling added in v0.1.7 (untested), fadeInArrows alpha interplay).

## 7. How to work on it
0. **Owner rule: every update changes the version number everywhere** - `mod_version` + description/role in `_polymod_meta.json`, the version strings in both `.hxc` files, README/CHANGELOG - and the release is built with `python3 -I tools/package.py . <outdir>`, which names BOTH the zip (`ReceptorFX_v<ver>.zip`) and the folder inside (`Receptor FX v<ver>`). Never ship a zip whose inner folder lacks the version. The mod icon is `Receptor FX/_polymod_icon.png` (owner's art).
1. Read `Receptor FX/scripts/modules/ReceptorFX.hxc` top to bottom (about 1200 lines); then the Menu module.
2. If you change a style: edit constants in both `ReceptorFX.hxc` and `tools/showcase_harness/rfxsim.py`, run `python3 tools/showcase_harness/tests/sim_tests.py`.
3. `python3 tools/static_check.py "Receptor FX" <engine>/source [<engine2>/source ...]` should print `OK`.
4. Re-render video: set `ASSETS` in `render_showcase.py` to a checkout of funkin.assets (preview layout), `python3 render_showcase.py full` (needs Pillow, numpy, ffmpeg).
5. Update `README` checklist + `CHANGELOG.md`; say what was not tested.

## 8. Ideas not started
- Ring colours from the NoteStyle; per-style intensity slider; user-chosen sound; hand-drawn animated UI and a custom Main Menu button art (label MOTION?); testing on both engine versions and reporting the panel's "Last error" text back.
