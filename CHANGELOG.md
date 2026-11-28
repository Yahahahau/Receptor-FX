# Changelog
## 0.1.12
- ROOT CAUSE of the vanishing Main Menu button: PlayState.performCleanup() dispatches DESTROY through ModuleHandler.callEvent to ALL modules when a song ends (stable 3724, P4 4048, Preview 4187), the same event clearModuleCache() sends on a real reload. Both modules set destroyed=true and unhooked -> menu button gone and core effects dead until restart. Now onDestroy only sets destroyPending; next tick stillRegistered() compares ModuleHandler.getModule(id).scriptCall("getInstanceToken") with our token; real shutdown (shutDown()) only if not registered. Core still restores the rig/stops the sound immediately. Not run in the game.
## 0.1.11
- FIX (read from V-Slice Preview source, not run in the game): Main Menu button vanished after returning from Freeplay. New returnedToMenu(): on sub-state close -> exists/alive/visible true, resetCallbacks(), idle anim, enabled, alpha fade-in again, health + placement forced. Health check also restores visible/alive and rebuilds the button if its FlxGraphic isDestroyed. Stock optionsButton alpha is followed only while canInteract == false (entering/leaving), never while the menu is interactive.
## 0.1.10
- Mod Menu icon (_polymod_icon.png, owner's art). Release folder inside the zip is "Receptor FX v<version>" (tools/package.py), changing every release.
## 0.1.9
- FIX: boxes were invisible on V-Slice v0.9 Feature Preview because loaded pictures are GPU-only there (pixel data disposed, see Paths AssetPath.withPixelData); baking into a bitmap read nothing. Boxes are now FlxSpriteGroups of 9 frame-pieces of the sheet, scaled (no pixel reads). Alpha is set per piece (group alpha unused). Volume fill is re-laid-out, not re-baked.
- Subtitle no longer wraps. Not run in the game.
## 0.1.8
- Main Menu button position = Mobile Like PC's rule: left-edge column of the stock Options button, centred, 15 px above it; stacks above other mods' buttons in the same column; if the column is full it SHRINKS (x0.88 steps to ~40%) instead of moving right; invisible/huge sprites are no longer obstacles.
- Button art replaced by the owner's "Button Motion" animation (idle 65 / hold 3 / confirm 28 frames), re-packed from 8410x6817 to 2400x2578 (287x287 frames) by tools/button_art/repack_motion.py. idle/hold now loop.
- tools/button_art/render_button_layout_mock.py + docs/v0.1.8_button_layout_mock.png (mock, not a capture). Not run in the game.
## 0.1.7
- Settings panel uses the owner's 4 hand-drawn boxes (Box ui, shared/images/receptorfx/boxui.png/.xml) as baked 9-slices, all four kept as constants (BOX_X/BOX_Y + roles) for future screens; plain-box fallback.
- 6 colour themes (vivid, ~80% opaque cards, grey background picture tinted), swatch strip + key C, saved as `theme` in the mod options (old saves load, default 0).
- Finger/mouse drag scrolling for the list (tap vs drag threshold 14 px, flick) and for the scroll handle; page up/down on the track kept.
- Masked list via a viewport camera: no text outside the list area.
- tools/panel_mock/render_panel_mock.py (PIL mock of the layout, not a capture), tools/showcase_harness/tests/drag_tests.py (logic port, 17/17). Not run in the game.
## 0.1.6
- Main Menu button on phones: the game's FunkinOptionsButton with original "MOTION" art (idle/hold/confirm), on camControls above the stock Options button, stacking above other mods' buttons (e.g. Mobile Like PC "ARROWS"). Text button kept as fallback (desktop / failure).
- Main Menu detection via Std.isOfType (subclasses count).
- tools/button_art/make_button.py generates the atlas; docs/v0.1.6_menu_button_mock.png is a mock layout (not a capture).
## 0.1.5
- Main Menu button: rebuilt immediately when lost (back-off on failure), sprites re-attached / re-camera'd / moved to front instead of only rebuilt, extra postStateSwitch listener, stale-camera fallback. Real cause not reproduced (untested in game).
- Low-end phones: automatic low-end flag from smoothed frame time; panel animation ~2x faster, unchanged sprites skipped, fewer layout scans, no per-frame array in the preview; gameplay physics capped at 3 sub-steps, one isKeyHeld call per lane, Echo Trace single ghost when low-end.
- Sim port + tests updated (MAX_STEPS, 15/20 fps rest tests): 27/27.
## 0.1.4
- 5 new styles: Impact Recoil, Orbit Snap, Echo Trace, Shockwave, Lane Cascade (save ids 5-9).
- Optional press sound (ClickDown), on/off + volume, preview button; keys T / V / P in the panel.
- Settings panel: 10 styles, smooth scrolling list + scroll bar, sound card.
- Extra sprites (ghosts, rings) created once per song/preview, removed with the screen.
- Old saves load (sound defaults off, 50%).
## 0.1.3
- New panel look (background picture, cards, orange selection bar), smooth open/close transitions.
## 0.1.2
- Main Menu button missing after songs fixed (two independent update drivers, rebuilt on state change).
## 0.1.1
- Panel on its own top camera, safe-area layout, constant button size, per-frame health checks, hook re-registration.
## 0.1.0
- First build: styles OFF / PRESS DOWN / DIRECTIONAL / BOUNCE / DIRECTIONAL POP, Main Menu button, settings panel with preview.
