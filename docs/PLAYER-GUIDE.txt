# Burnout 3 VR DK — 0.3.2-beta.1 player guide

Public Beta Update — guarded asynchronous input, G920 acceptance and presentation improvements. Full campaign calibration remains in progress.

Thank you to everyone who supports this project: playing, testing, reporting issues, sharing feedback, watching the work, all helps keep it going and gives me the opportunity to share more fun new passion projects with you. This has quickly become something I can lose an evening playing around with and so I feel it's worth sharing. If you feel it's worth sharing. Please do. Your support makes continuing to build and rework the project all the more worthwhile.

This update brings forward the much-improved Index steering and gameplay work, more useful cockpit calibration and HUD placement, and a distribution launcher that gives those settings a proper home. The original gamepad experience remains supported throughout. Settings between cars, races and levels should remain more persistent. I will be updating the game as I test with more cars and profiles already set up for their events. But you are more than welcome to set your own stuff up now with the tools provided if you're impatient for my updates and fixes and would rather tune at least that yourself.

## What's in this beta

- Tracked stereo racing with the game's normal camera cycle plus adjustable Hood and Driver views.
- Improved Index thumbstick/virtual-wheel steering handoff, grip behavior and response controls. One- and two-handed virtual steering are optional; a gamepad is still a complete way to play.
- Core OpenXR interaction profiles for Index, Touch-style controllers, Vive wands, Microsoft motion controllers and a limited simple-controller fallback. These are compatibility bindings; Index is the owner-tested headset/controller combination. Other hardware needs qualification.
- Optional Logitech G920 wheel/pedals, SDL and DirectInput discovery, in-game calibration/live-axis review, full hardware range capture and separate driving range, response/pedal tuning and editable Xbox-style buttons.
- Guarded SDL asynchronous acquisition and an input owner thread move device scan/open/close/read work out of the native input mutex. Cached readers do not wait for driver reads; stale samples neutralize and fresh analog can recover.
- Held fresh accelerator input can be accepted at the race start or after a camera/crash transition. Stale input, focus loss and actual menu/pause boundaries remain guarded; digital buttons require release across contexts.
- Gas, brake, Boost/Impact Time, Crashbreaker and menu controls through the supported Index mapping. This beta retains native-menu Back fixes and makes A confirm / B back on either Index controller. Gameplay face-button bindings retain their separate roles.
- Per-car hood/seat positions and virtual-wheel mounts, with automatic saving when enabled and estimates for cars you have not adjusted yet.
- Individual HUD elements: identify/select, show/hide, lock, position, scale and head/car anchoring. Layouts save by car, race, camera and HUD element. Choose Shared, This car, This race or This car + this race; existing edits remain the inherited fallback. Car/head anchors and seat fit are retained.
- Rear-view dragging in the paused HUD editor, and car/head anchoring, placement, distance and optional frame-bar controls for supported race panels.
- Driver/window visibility options, rear-view placement, course-sign/token visibility controls, large-panel distance and stereo presentation for supported scenes.
- Desktop mirroring and optional per-eye FSR1 with a native-rendering fallback.
- A portable launcher with common VR settings, named calibration profiles, import into a new profile, calibration backups, clearer preflight progress/cancellation, local diagnostics and project/support links, a sidebar, original racing artwork, local JPG/PNG backgrounds and saved dimming/text size.

This release ships the owner-accepted P44 renderer: mirror world-placement fixes, headset/car result choices and the movable paused VR menu, retaining the accepted guarded input and Index/G920/gamepad work. Existing calibration/gain remain preserved. The portable launcher is rebuilt with public-version labels; its backend checks complement owner acceptance. No all-device or measured GPU-performance claim is made.

## Download and setup

1. Extract the complete Windows x64 ZIP to a writable folder, separate from your native installation. Keep the executable, `bin`, `data`, `defaults`, `docs` and license files together.
2. Open **Burnout3VR.exe**. Select your existing **[Burnout3 Native 1.4.0](https://github.com/u0rhs/burnout3-native/releases/tag/v1.4.0)** `native_play.exe` and your own compatible **USA / SLUS_210.50 ISO**. The launcher reads the ISO in place.
3. Start SteamVR yourself. Use **Check Setup**, then **Play in VR**. SteamVR can be detected or selected manually.
4. Choose gamepad or optional controller/virtual steering. For a G920, pause and open **VR menu > Physical Wheel / Pedals**. Scan/select the device, run **Calibration / Live Axes**, save, then enable **Physical Driving**. No external calibration app is needed.

Target: Windows 10/11 x64, installed .NET Framework 4.8, SteamVR/OpenXR, at least 20 GiB free on the package drive and 4 GiB available RAM. Start with a gamepad nearby. The launcher is unsigned. No native host, retail game data, game assets or personal saves are included. No installation files are replaced, and there is no automatic updater or log upload.

### Updating and keeping your progress

Close the game yourself before moving data. Back up the previous beta's **entire `userdata` folder** if you want to retain both career progress and VR calibration, then carry it into the new extracted folder. Existing settings are kept; defaults only fill missing files.

The launcher's **calibration import** is useful for a different build's VR settings folder. It copies supported camera/HUD/wheel files into a **new named VR profile**, leaving the original intact. It does **not** import career progress. Switching VR profiles does not start a different career: the package's `userdata/native` remains the shared native game data directory.

## Controls

| Context | Gamepad | Default Index controls |
| --- | --- | --- |
| Driving and ordinary menus | Original game controls remain available | Right trigger gas; left trigger brake; left stick steering/navigation |
| Native menus | A confirm, B back | A on either hand confirms; B on either hand goes back; right trigger also confirms |
| Boost / Impact Time | Original boost control | A while driving; editable gameplay binding |
| Crashbreaker | Original Crashbreaker control | Right B while driving/crashing; editable gameplay binding |
| Camera cycle | Y while driving | Left stick click by default; editable gameplay binding |
| Pause / Start | Start/Menu | Right stick click by default |
| VR settings | Pause, then Y | While paused, left stick click opens the VR menu; A chooses, B returns |
| Virtual steering | Optional | Hold grip and steer; use the in-game response/placement controls |
| HUD editor | Catalog/numeric controls in VR menu | Point and hold select/grab to move; left A cycles tools; right A saves after releasing select; either B cancels |

Gameplay mappings can be customized in the VR menu. Menu A/B remain fixed so remapping gameplay cannot remove navigation. Release held inputs after entering a new input context. HUD editor save/cancel controls are distinct from ordinary menu controls.

For wheel alignment, use **Wheel Setup (Paused)** and the per-car wheel-position controls. Adjust your cockpit seat first, then align the virtual wheel. Use the HUD element catalog to select individual pieces; choose Head or Car anchoring and save the layout. Autosave status and errors are shown in the VR menu.

### G920 setup and controls

Use the current Logitech driver, connect the powered wheel and pedals, and launch with a gamepad or Index controls nearby. In the in-game physical-wheel page, capture centre, full left/right hardware stops and each pedal released/fully pressed. Do not restrict hardware capture to your intended driving angle: **900° hardware / 270° total driving range** is the starting point. **Steering gain defaults to 1.5**, with adjustable centre curve, deadzone, smoothing, limit and slew. Review live axes, save, then enable driving. Existing calibration and gains are never silently overwritten.

Default G920 preset: wheel steering; right pedal gas; brake pedal brake; A Boost/Impact Time or menu Confirm; B Crashbreaker or menu Back; X look back; Y camera/VR menu; Menu pause; View music/select; D-pad navigation; **left paddle brake/drift**, **right paddle Boost/Impact Time**. Menu/View alternate preset and individual button learning are available. Buttons can differ by driver/backend, so verify them in the in-game page. Force feedback stays off. No shifter is required.

The wheel shares driving with gamepad and Index: deliberate native/Index steering can take priority; move the physical wheel to reclaim it. Fresh analog input may resume while already held; this is intentional for race starts. Actual pause/focus loss or invalid/disconnected samples suppress physical driving. Guarded input is on by default in the launcher's Physical Wheel page. **Guarded asynchronous input (next launch)** can be disabled for legacy comparison after closing the game yourself. In guarded mode both SDL device management and independent DirectInput reads use the background owner; **Game-loop cached input** only consumes snapshots. Backend faults or samples older than 100 ms neutralize input; returning fresh analog does not require releasing pedals. Recovered discrete buttons require release. A completed driver API read does not guarantee a new USB packet. Existing gamepad feedback remains on the window path, so not every possible window/backend stall is removed. Do not switch input sources in a hazardous situation while checking an unfamiliar mapping.

Physical calibration is package-local in `userdata/wheel/g920.wheel` and `g920-control.txt`, shared across named VR profiles. Back up the **entire userdata folder** to keep career, camera/HUD/wheel placements, and physical calibration together. No personal calibration is shipped.

## FAQ

**Do I need motion controllers or a physical wheel?**

No. A gamepad remains a full gameplay option. Tracked-controller steering and G920 wheel/pedals are optional. Force feedback is OFF; clutch and shifter are optional and are not required for driving. Other physical wheel models need testing and manual axis/button calibration.

**Are all cars and races already calibrated?**

No. Your seat and virtual-wheel mounts remain per car. HUD layouts now support four save scopes under **VR menu > HUD > Save scope**, defaulting to **This car + this race**. Each scope keeps camera and element-specific visibility, locking, position, scale and Head/Car anchors. Existing placements are inherited in this order: shared -> race -> car -> car + race. Unseen elements use defaults.

Your previous `hud-layouts.txt` is retained. New scoped changes are stored in `hud-layouts-scoped.txt`, with verified backups before replacement. Leaving an edited car/race/camera context flushes changes first; a failed save keeps the draft and reports an error. Use Save explicitly before leaving when confirming important calibration. Cancel discards only the current draft.

Race identity uses the loaded route, persistent stage-directory ID, stage-logic kind, time/weather and mirror mode. It is a race/stage layout key, not a promise of a unique campaign-event number. Same-route events and crash junctions need owner acceptance. When identity is unavailable, scoped saving is blocked; it does not reuse a guessed previous event. If you want one cockpit layout across a car's entire campaign, select **This car / all races**.

**Will restarting the campaign erase my VR calibration?**

The career and VR profile files are separate. An in-game campaign restart does not require deleting VR calibration. Deleting or replacing the whole `userdata` folder removes both, so back it up first.

**Where are my edits saved?**

Default VR profile: `userdata/vr`. Named profiles: `userdata/profiles/<name>/vr`. The files are `camera-settings.json`, `spatial-hud-settings.json`, `vr-settings.ini`, `car-camera-profiles.txt`, `wheel-profiles.txt`, `hud-layouts.txt` and optional `hud-layouts-scoped.txt`. Use the profile summary and Backup button to review what is present. A save-error message means the edit should not be treated as safely stored.

**Why is a scene sometimes flat?**

Supported racing/cinematic scenes use stereo where the renderer has the necessary scene data. Some menus, movies, transitions or special scenes retain panel/fallback presentation. This is not a promise that every scene is fully 3D.

**Which upscaler is included?**

FSR1: Native, Ultra Quality, Quality, Balanced and Performance. The HUD is composed at output resolution. DLSS, temporal jitter and frame generation are not active release features.

**Does Steam Frame or standalone work?**

Index is the current owner-tested headset. Steam Frame PCVR qualification remains pending; a standalone version is not part of this release.

**Can I close the launcher during a race?**

Yes. The independent session keeps running. There is no session time limit, watchdog shutdown or automatic game termination. Close the game yourself when finished.

**What should I include in a bug report?**

Build version, headset/refresh rate, car, track/event, camera, input method, relevant settings, reproduction steps and a recording timestamp. Use Diagnostics for a bounded recent-log view, Open Logs and the reviewable support summary. Appearance supports local JPG/PNG images; art selection stays in package userdata. Save appearance to keep it. Raw logs can contain local paths; inspect them before sharing. Nothing uploads automatically.

## Testing and limitations

The accepted P36 renderer passed 222 CPU cases / 1,822,605 checks, with 81 exports unchanged. The public launcher passed 180 console backend checks, including guarded/legacy process plans and path relocation. The exported native and SDL patches were applied and checked against their exact pinned revisions. These checks complement the owner's Index/G920 gameplay report; they do not establish all-device, all-event or GPU performance acceptance.

Not every vehicle, event, camera or headset has acceptance. Cockpit visibility, HUD defaults, rear-view cost and occasional hitches still need fine tuning. Defaults are starting points. Save your own placement and comfort settings, and keep a working backup when experimenting.

## Work completed and what's next

This phase focused on consistent steering ownership, useful cockpit/wheel calibration, recoverable HUD editing, less unnecessary renderer work, and making setup/saves easier to understand. We will keep refining visual coverage, controls, performance and the starting experience based on real campaign play.

There are more immersion experiments waiting in the garage. I'll share more when they are ready to put in your hands.

## Thanks, source and support

Thank you to **u0rhs and the burnout3-native contributors**, the **SDL**, **Khronos/OpenXR** and **AMD FidelityFX FSR** contributors, the VR modding community, and everyone testing and supporting this work. Dependency notices remain included.

- [Burnout 3 VR DK — source, updates and issues](https://github.com/CR4zyHoBb1T52P1Ck/burnout3_vr_dk)
- [CTR VR](https://github.com/CR4zyHoBb1T52P1Ck/CTR-VR)
- [PORTAL VR](https://github.com/CR4zyHoBb1T52P1Ck/PORTAL_STEAM_FRAME_STANDALONE_VR)
- [Bulletstorm VR](https://github.com/CR4zyHoBb1T52P1Ck/BULLETSTORM_VR_DKMOD)
- [More of my projects](https://github.com/CR4zyHoBb1T52P1Ck)
- [Support on Ko-fi](https://ko-fi.com/devdoesdevthings)

<!-- Optional: add Devon's confirmed YouTube/channel link before publication. -->

- [YouTube — DevDoesDevThings](https://www.youtube.com/@DevDoesDevThings)

Unofficial fan project; no affiliation or endorsement by the original game owners, Valve or upstream maintainers is implied. Game assets remain their owners' property. Read the bundled license and third-party notices.


## 0.3.2 menu, mirrors and results

Pause normally, then Y / Index left-stick click opens the movable VR menu. A/trigger selects, grip moves/rotates, corners resize, B cancels/backs out. The menu-placement page controls save/reset, lock, laser/hover feedback and optional haptic feedback. The portable launcher offers a legacy-menu next-launch switch. `menu-panel-layout.txt` joins profile backup/import.

Mirrors use world-space placement checks independently of saved local HUD limits. Rear View > Recover Mirror in Front of Head restores a visible/unlocked mirror while retaining other HUD edits. Place / Drag Mirror in HUD Editor exposes position, scale, visibility, lock and Head/Car anchors.

Race Visibility > Pre-Race / Stage Screens > Results offers Headset anchor (default) or Car anchor + near-car seat view, with saved distance and width. Car mode uses your calibrated seat and overrides the renderer camera before stereo preparation/culling; unsupported car/stereo cases use a readable headset fallback. Completed score state is independent of optional replay support. Settings schema 15 retains older profiles; no old file is rewritten by extraction. Keep the old folder/backup for rollback.

The release retains native/per-eye FSR1, accepted gamepad/Index/G920 controls and disabled physical force feedback. Experimental DLSS/depth/composition work is separate.
