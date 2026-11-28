# Changelog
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
