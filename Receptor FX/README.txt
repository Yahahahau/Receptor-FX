RECEPTOR FX - Prototype v0.1.12 (experimental)
=============================================
Adds animations to your receptor arrows (the grey arrows you press) in Friday Night Funkin' V-Slice.

INSTALL
  Copy the "Receptor FX v<version>" folder into the game's "mods" folder, then enable it in the Mod Menu.
  The folder name carries the version and changes with every release: DELETE the old "Receptor FX ..." folder first
  (two copies would load twice) and enable the new one in the Mod Menu again. Your settings are kept (they are stored
  in the game's save file, not in the folder).
  No game files are replaced.

HOW TO USE
  Main Menu -> "RECEPTOR FX" button on the left (tap / click, or press M on a keyboard).
  - UP/DOWN, mouse wheel or tap a row : choose a style (it applies immediately; you can watch the preview)
    The list has 10 styles and scrolls when they don't all fit: DRAG THE LIST with your finger (or the mouse), or
    drag the scroll bar's handle; tapping the bar above / below the handle pages up / down. A tap that doesn't move
    selects the row when you lift your finger. Text is masked to the list, it never spills outside the card.
  - COLOR strip (under the sound card), or key C : six colour themes (orange, pink, cyan, green, purple, red).
    The whole panel is re-coloured at once; the choice is saved.
  - Press your note keys or tap the preview arrows : try it out
  - PRESS SOUND card (under the preview): ON/OFF toggle, volume - / +, PREVIEW SOUND.
    Keyboard: T = sound on/off, V = volume +10% (wraps to 10%), P = play the sound once.
  - ENTER / ESC / tap BACK : save and close
  The settings are saved in the game's save file (mod options "receptor-fx": style, soundEnabled, soundVolume, theme).
  Saves from v0.1.0 - v0.1.6 load fine: sound defaults to OFF at 50%, theme to ORANGE.

STYLES
  OFF              - vanilla behaviour, receptors aren't touched
  PRESS DOWN       - the arrow sinks a little and shrinks while held
  DIRECTIONAL      - the arrow slides in the direction it points
  BOUNCE           - squash & stretch on every press, springy settle
  DIRECTIONAL POP  - slides toward its direction with a small pop in size
  IMPACT RECOIL    - (6) pulls back against its direction, snaps forward past rest (~8 px), settles with a damped spring
  ORBIT SNAP       - (7) quick flick: turns about its own centre (~20 degrees, direction-dependent sign/size) while
                     travelling a short arc, reverses and settles; position is derived from the angle, so it cannot drift
  ECHO TRACE       - (8) 3 faint ghost copies of the arrow (its own atlas frames) chase it with softer springs and are
                     only visible while it moves
  SHOCKWAVE        - (9) thin lane-coloured ring expands from the arrow centre and fades (0.34 s) with a synchronized
                     ~7% scale pulse
  LANE CASCADE     - (10) pressing a lane pulses it (~8%); the other lanes answer later the further away they are
                     (50 ms per lane, max ~5%), with smooth scale + slight opacity dip. Visual only.
  Styles 1-5 (OFF ... DIRECTIONAL POP) are unchanged from v0.1.3, same numbers, same saved ids 0-4.

CHANGES IN 0.1.12  (THE REAL CAUSE: the button vanished after playing a song)
  - Found in the game's source (stable, Preview 4 and v0.9 Preview all do it): when a song ends, the game sends a
    "DESTROY" message to EVERY mod module - the same message it sends when mods are really reloaded. Receptor FX took it
    as "the mod is being shut down", removed its Main Menu button and stopped for good, until the game was restarted.
    The same message also stopped the arrow animations from the second song on.
  - Now the message only makes Receptor FX check, one frame later, whether it is really unloaded. When it is still
    loaded (a song just ended) it keeps running: the button comes back on the Main Menu, the animations keep working.
  - NOT TESTED IN THE GAME (only read from the source and checked by the static tools).

CHANGES IN 0.1.11  (Main Menu button vanished after coming back from Freeplay)
  - The game gives its own Options / Back buttons a reset (idle pose, fresh input handlers) when the Main Menu comes back
    on top after Freeplay. Our button never got that reset. Now, the moment the menu is on top again, our button is
    shown again, set to its idle pose, its input handlers are renewed and it is moved back into its place; it fades in again.
  - Its health check now also puts it back if it was hidden / not "alive", and builds it again (loading the art again) if
    the game unloaded the button picture from its cache.
  - Our button follows the stock Options button's fade only while the menu is entering or leaving. While the menu accepts
    input a stale stock alpha can no longer keep our button invisible.
  - NOT TESTED IN THE GAME. The exact cause could not be proven from the game's source, so this is a fix for every cause
    that source reading found. If it still vanishes, "Last error" in the panel / the log line "[ReceptorFX]" says why.

CHANGES IN 0.1.10  (mod icon, versioned folder)
  - _polymod_icon.png: the mod's icon in the Mod Menu (256 x 256, supplied by the owner).
  - The folder inside the zip is now named "Receptor FX v<version>" as well as the zip itself (built by tools/package.py
    from mod_version in _polymod_meta.json).

CHANGES IN 0.1.9  (FIX: the hand-drawn boxes were missing in v0.1.7 / v0.1.8)
  - Cause (seen in a screenshot from V-Slice v0.9 Feature Preview): that engine throws away the pixel data of every
    loaded picture after uploading it to the GPU, so the boxes could not be copied out of boxui.png and came out empty.
    Only the text, the background and the preview arrows were visible.
  - Now each box is made of 9 small sprites (a 9-slice cut with frames of the picture, scaled), so nothing has to be read
    back from the picture. Same look, same roles, colours and drag scrolling as described under 0.1.7.
  - The subtitle line no longer wraps onto a second line.
  - If the pieces cannot be built, plain white tinted boxes are used and the reason is shown under "Last error".

CHANGES IN 0.1.8  (Main Menu button: your own art, and it stays at the screen edge)
  - Position: now worked out exactly like Mobile Like PC's ARROWS button - in the column of the game's Options button, at
    the LEFT EDGE, centred on it, 15 px above it. Another mod's button already there (MLPC uses the very same spot) ->
    ours goes above it, still in the same edge column. If the column has no room left, the button is made smaller (x0.88
    per step, down to about 40%) instead of jumping to the right of the Options button as before. Only if even that
    fails does it go right of the Options button. Things that can't be seen (alpha < 5%) or are bigger than 35% of the
    screen width / 50% of its height are no longer treated as obstacles.
  - Art: your "Button Motion" animation (65-frame looping idle, 3-frame looping hold, 28-frame confirm). The original sheet
    is 8410 x 6817 px, wider than the 8192 px many phone GPUs can load (and ~230 MB in memory), so it is re-packed by
    tools/button_art/repack_motion.py into 2400 x 2578 px with 287 x 287 frames (the same size as the game's Options
    button art at the same 0.7 scale). Re-run it with another scale if you want a different size.
  - Mock of the layout (not a game capture): docs/v0.1.8_button_layout_mock.png.

CHANGES IN 0.1.7  (hand-drawn boxes, colour themes, finger-drag scrolling, masked list)
  - The settings panel is drawn with your four hand-drawn boxes (images/receptorfx/boxui.png + .xml, "Box ui").
    Each box is cut as a 9-slice (corners stay as drawn, edges stretch). (v0.1.7 baked them into a bitmap; that does not
    work on V-Slice Preview, see 0.1.9.) All four stay described in ReceptorFXMenu.hxc (BOX_X / BOX_Y, roles R_CARD ... R_FILL):
      Type-A dark fill + white outline  -> "selected" look (ring around the chosen colour)
      Type-B light grey fill            -> buttons
      Type-C white fill + dark outline  -> cards, selected row, scroll handle, volume fill, colour swatches
      Type-D light grey fill            -> scroll track
    If the picture is missing the panel falls back to plain boxes (and says so in "Last error").
  - Colour: the boxes are tinted by multiplying with the theme colour (so a white fill gives exactly that colour), the
    background is a grey copy of the old picture (panelbg_tint.png) tinted with a darker shade of the same colour. Cards
    are ~80% opaque, so the picture shows through a little. Six themes, the strip under the sound card or key C changes
    them live; the choice is saved as "theme".
  - Scrolling by finger: drag the list up/down (with a short flick), or drag the scroll handle. A tap selects the row.
    Taps on the sound buttons, the preview arrows, BACK and the colour swatches are unchanged.
  - Masked list: the rows and the selection bar are drawn by their own camera whose viewport is exactly the list area, so
    half-scrolled rows and the slide-in are cut off at the edge instead of drawing over the card. If that camera can't be
    created the old fade-out at the edges is used.
  - Still not run in the game: everything here is written from reading the engine/Flixel sources; the mock images in docs/
    are PIL renders of the same geometry, not captures.

CHANGES IN 0.1.6  (Main Menu button = picture button, like the game's Options button)
  - On phones the button is now the game's own FunkinOptionsButton class (the same class as the stock Options
    button) with new original art: images/receptorfx/motionButton.png/.xml, label "MOTION", animations idle / hold /
    confirm. So it presses, vibrates and plays the confirm sound exactly like the Options button, then opens the panel.
    Class name is looked up per version: funkin.mobile.ui.mainmenu.FunkinOptionsButton (0.8.x) and
    funkin.touch.ui.FunkinOptionsButton (Preview 4).
  - It sits on the state's camControls camera, centred above the stock Options button. If another mod already has a
    button there (e.g. Mobile Like PC's ARROWS button) it goes above that one; if the column is full, to the right of
    the Options button. It fades out with the Options button when you leave the menu and only takes taps while the
    menu accepts input.
  - Main Menu is now recognised with Std.isOfType (subclasses from other mods count too), not only by class name.
  - Desktop builds (no FunkinOptionsButton compiled), missing art, or 3 failures -> the old text button, as before.
    Key M still opens the panel.
  - Idea taken from studying Mobile Like PC v1.7.0 (Apache-2.0): how it builds its ARROWS button. No code or images
    were copied; the art is generated by tools/button_art/make_button.py (change the label with --label).

CHANGES IN 0.1.5  (Main Menu button + low-end phones)
  Main Menu button:
  - Rebuilt at once (next frame) when it is lost, with a short back-off (0.15 s, 0.3 s ... max 1.5 s) if building fails,
    instead of waiting a fixed second. Errors are reported on the 1st failure and every 10th.
  - If only the sprites were removed from the screen, they are put back (no rebuild); if their camera was reset they are
    pointed at the right camera again; if something was added after them and may cover them, they move to the front
    (at most 6 times per screen, so two mods can't fight over it).
  - A second, independent listener on FlxG.signals.postStateSwitch notices a new screen even if the module event is missed.
  - Uses the first live camera when FlxG.camera is stale.
  Low-end phones (all automatic, nothing to configure):
  - A smoothed frame-time average switches a "low-end" flag on below ~31 fps and off above ~45 fps.
  - Settings panel: opens/closes about 2x faster when low-end; sprites that finished animating and did not change are
    skipped each frame; the preview no longer allocates an array per frame; Main Menu layout scans run every 1.5 s
    (3 s low-end) instead of every 0.5 s.
  - Gameplay: at most 3 physics sub-steps per receptor per frame (a 50 ms frame still uses steps <= 1/60 s), one
    isKeyHeld() call per lane instead of two, Echo Trace shows only its first ghost while low-end.
  - Mod version 0.1.5. No change to input, hit windows, judgements, scoring or the saved settings.
  NOT TESTED IN GAME: the real cause of the vanishing button was never reproduced (the code was read, not run), so the
  changes above are defensive. If the button still disappears, tell me the exact route (Freeplay / Story / Options /
  song end) and the version, and whether the "Last error" line in the panel shows anything.

CHANGES IN 0.1.4
  - 5 new styles (above), all four directions, built on the existing spring rig. Rotation, a per-lane "time since press"
    clock and the extra sprites were added to the rig; styles 1-5 use none of it.
  - Echo Trace ghosts and Shockwave rings are created ONCE when a song (or the preview) starts, inserted right behind
    the strumline on the same camera, then only shown / hidden / moved. Ghosts reuse the receptor's own atlas frames
    (so any NoteStyle's art, frame sizes and offsets); the ring is one 256x256 bitmap shared by 4 sprites.
    They are removed with the screen; mods reloaded mid-song remove them explicitly.
  - Optional press sound: the game's own chart-editor sound "ClickDown" (chartingSounds/ClickDown.ogg on 0.8.x,
    ui/editors/chart-editor/charting-sounds/click-down.ogg on Preview 4 - byte-identical files). Loaded once through
    FunkinSound and re-played, so it never loads per press and can never stack channels. One click per genuine key-down
    (real input, not Botplay confirms, not while held), at most one per frame, never twice within 20 ms.
    Independent of judgement. Fallback: ClickUp. OFF by default.
  - Settings panel: 10 styles, scrolling list that keeps the selection in view, sound card, preview for all styles.
  - Mod version 0.1.4. No change to input, hit windows, judgements or scoring.

CHANGES IN 0.1.3
  - New settings panel look: your background picture (shared/images/receptorfx/panelbg.png), soft dark cards,
    an orange selection bar. If the picture can't be loaded the panel uses a plain colour and says so under "Last error".
  - Smooth transitions: the background fades in with a slow zoom-out, cards and rows slide in one after the other,
    closing plays the same animation backwards. The selection bar glides between rows, the description fades in,
    and the Main Menu button fades in. All of it is time-based (same speed at any frame rate) and allocates nothing per frame.
  - The hand-drawn / animated UI art is left for a later version; this one only uses plain shapes and text.

CHANGES IN 0.1.2
  - Fixes the Main Menu button missing after coming back from Story Mode / a song.
  - Both modules now have two independent drivers (the FlxG post-update signal and the module's own
    update event). If the signal ever stops calling the mod, the module event takes over, and the settings
    panel notes it under "Last error". The panel itself is now a MusicBeatSubState so it keeps running either way.
  - The button is built again right when the state changes, not only on the next frame.

CHANGES IN 0.1.1
  - The settings panel now has its own camera on top of every other camera, so the mobile Options/Back
    buttons and other mods' buttons can no longer draw over it. The Main Menu button is hidden while it is open.
  - The panel layout is computed from the safe area; the 4 preview arrows always fit inside the right column.
  - The Main Menu button has one constant size (it used to change with the width of the selected menu item).
  - The button is re-checked every frame and rebuilt if it, or its camera, is gone (e.g. after a song).
    A failed layout now falls back to a safe spot and reports the error instead of silently killing the button.
  - Receptor animation: the module re-registers its update hook on every state change, "held" also follows the
    receptor's press/confirm animation, and a lingering substate no longer switches the effect off.

FILES
  scripts/modules/ReceptorFX.hxc      Core: animation engine, 10 styles, extra sprites, press sound, gameplay hook, settings
  scripts/modules/ReceptorFXMenu.hxc  Main Menu button + settings panel + preview
  shared/images/receptorfx/panelbg.png  Panel background picture (replace it to change the look)

HOW IT WORKS (short)
  - Runs after the game's own update each frame (FlxG.signals.postUpdate), so it never changes input timing,
    hit windows, judgements or score. Notes are placed from the strumline, not from each receptor,
    so moving a receptor doesn't move the notes.
  - Each receptor has a small damped spring (offset + scale). Only the change it added last frame is removed
    and re-applied, so the game's own position/scale changes are kept.
  - Nothing is created per press or per frame. Receptors that finished animating are skipped entirely.
  - "Held" comes from Strumline.isKeyHeld() (keyboard, controller, mobile hitbox) plus the receptor's own
    press / confirm animation (which also covers Botplay).
  - Choosing OFF, restarting a song, or disabling/reloading the mod puts every receptor back exactly.

COMPATIBILITY
  Checked line by line against the source code of V-Slice v0.8.7 and v0.9 Feature Preview #4
  (FunkinCrew/Funkin preview/public-playtest, commit f0c1d9c). It has NOT been run in the real game yet
  (no Haxe compiler / game build was available while writing it) - please test before calling it compatible.
  v0.1.4 specifics worth watching:
  - FunkinSound.load(Paths.sound("chartingSounds/ClickDown"), ...) is the call used on both versions; on Preview 4 the
    legacy path goes through the compat map. If the sound can't be loaded, the panel shows "Press sound could not be loaded".
  - Echo / Shockwave need FlxSprite.frames, .frame, loadGraphicFromSprite and FlxSpriteUtil.drawCircle; if any of them
    fails the other 8 styles keep working and "Last error" says which part failed.
  - Ghost / ring colours: ghosts use the receptor's own frames; the ring uses the default FNF lane colours
    (purple, cyan, green, red) and does not read them from a custom NoteStyle.

TEST CHECKLIST
  v0.1.4 additions
  [ ] Panel shows all 10 styles (scroll with UP/DOWN, wheel, tap rows, tap the scroll bar); selection stays in view
  [ ] 6 IMPACT RECOIL: all 4 lanes pull back, snap forward, settle; no lingering offset after releasing
  [ ] 7 ORBIT SNAP: arrows turn about their own centre, reverse, settle at exactly 0 degrees; mash 50+ presses, no drift
  [ ] 8 ECHO TRACE: ghosts trail only while moving, original stays dominant, ghosts gone at rest, behind the receptors
  [ ] 9 SHOCKWAVE: ring around the arrow centre, fades, no ring left behind; mashing doesn't strobe
  [ ] 10 LANE CASCADE: neighbours pulse later and weaker than the pressed lane; no judgement/input change
  [ ] Pixel / custom NoteStyle songs: ghosts use the right art; nothing placed with the wrong scale
  [ ] Sound ON: one click per key press, none while held, none on Botplay; OFF: silent; volume - / + audible; PREVIEW SOUND works
  [ ] Sound still works after playing a song and coming back (and in the next song)
  [ ] Old save (v0.1.3) loads: style kept, sound OFF at 50%
  [ ] Restart a song / pause / change song with each new style: receptors back at exactly their normal pose
  [ ] Disable the mod mid-session: receptors, ghosts and rings are gone
  [ ] Frame rate stays steady with Echo Trace and Shockwave while mashing all 4 lanes
  earlier checks
  [ ] Game starts, Main Menu shows the RECEPTOR FX button on the left, overlapping nothing
  [ ] Button still lands in a free spot with other mods that add menu buttons
  [ ] Panel opens/closes; menu behind doesn't react while it is open
  [ ] All 5 styles switch live; preview arrows animate (auto demo after ~1 s idle)
  [ ] In a song: all 4 directions, holds, mashing, chords (several arrows at once)
  [ ] Score/accuracy unchanged compared to OFF
  [ ] Pause / resume, retry, change song, back to menu
  [ ] Play several different songs in a row (incl. Tricky songs): the chosen style keeps working in every one
  [ ] Come back to the Main Menu after songs: button is there, always the same size, and opens the panel
  [ ] With the panel open nothing (Options/Back/other mods' buttons) draws over it; arrows fit on screen
  [ ] Disable the mod in the Mod Menu -> receptors behave normally
  [ ] Repeat on v0.8.x and on v0.9 Preview #4
  If something fails, the panel shows "Last error: ..." at the bottom right.
