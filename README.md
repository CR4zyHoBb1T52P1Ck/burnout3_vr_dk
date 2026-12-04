# Burnout 3 VR DK — early public beta

An unofficial native VR add-on for **Burnout 3: Takedown**. Original gamepad driving, tracked stereo racing, native camera cycling plus Hood and Driver views, an in-game VR menu, spatial HUD placement, verified stock-car driver hiding and a live rear view.

**[Download the Windows x64 beta](https://github.com/CR4zyHoBb1T52P1Ck/burnout3_vr_dk/releases/tag/v0.1.0-beta.1)** · [All releases](https://github.com/CR4zyHoBb1T52P1Ck/burnout3_vr_dk/releases) · [Report a problem](https://github.com/CR4zyHoBb1T52P1Ck/burnout3_vr_dk/issues)

This is **0.1.0-beta.1**, based on the owner-tested P9 renderer. Valve Index with SteamVR is the tested setup. Steam Frame PCVR is the primary later target; other headsets and runtimes are not yet accepted. A gamepad is the recommended way to play this beta.

## Setup

1. Have an existing Windows x64 **[Burnout3 Native 1.4.0](https://github.com/u0rhs/burnout3-native/releases/tag/v1.4.0)** installation and your own compatible **USA / SLUS_210.50 ISO**. This add-on contains no native game executable, disc image, game assets or saves. CHD/PAL images are not supported by this beta launcher.
2. Extract `Burnout3VR-DK-0.1.0-beta.1-win64.zip` to a writable folder with 20 GiB free. Keep it separate from the native installation. Double-click **Burnout3VR.exe** and browse to your existing `native_play.exe` and owned ISO. If automatic discovery fails, select the SteamVR folder containing `steamxr_win64.json`.
3. Start SteamVR yourself, connect your gamepad, choose **Check Setup**, then **Play in VR**. Allow at least 4 GiB available RAM. Windows 10/11 x64 with .NET Framework 4.8 and a VR-capable GPU is the initial target. The launcher is unsigned.

The launcher selects the add-on renderer by absolute path. It does not replace files in the native installation or change your global OpenXR runtime. Progress, settings, caches and logs go under this beta's `userdata/` folder. It starts with a fresh career: it does not silently import or overwrite an existing save. Close the game before manually backing up or moving your own saves.

**You control session length.** Closing the launcher leaves its independent game session running. To stop, close the game window yourself. No automatic session deadline or watchdog termination is installed. Cancel Check cancels preflight before handoff; it is not a game-stop button. If XR initialization falls back to a desktop game, close that game yourself before retrying.

## Controls and customization

- **Y while driving:** cycle the game's cameras, including our Hood and Driver additions.
- **Pause normally, then Y:** open VR settings. **D-pad:** select/adjust; **A:** choose; **B:** back; **X:** default a supported setting.
- **Camera:** seat/hood offsets, per-car position profiles, player-car visibility, verified driver hiding and cockpit glass.
- **HUD:** visibility, marker groups, large-panel minimum distance and layouts saved per camera. In **Place HUD with Index controllers**, point and hold grip/trigger to move; stick adjusts size/depth, A changes Camera/Car anchor, right B saves, left B cancels.
- **Rear View:** enable, AUTO/CAR/CAMERA anchor, panel placement. Comfort and display pages expose world scale, near clip, horizon lock, recenter, mirror and upscaling options.

See [controls](docs/CONTROLS.md) and [known issues](docs/KNOWN-ISSUES.md). Virtual steering remains experimental and **off by default**; physical wheel and haptics are future work. Keep the gamepad available.

## Evidence and limits

The owner accepted Index gamepad gameplay with this exact P9 renderer on December 4, 2026. The reviewed session ended normally with zero dropped scene records; these logs are not compositor timing or proof of all-scene visual correctness. Prior CPU coverage passed **116 cases / 17,447 assertions**, including 67 stock vehicle driver profiles and presentation parity. That does not mean every car or event has had headset acceptance.

This release preserves the tested renderer SHA-256, `b39d0f35fdb00621398c8c590aa0a55e6cb8b28d12a765e0165e6839c1ae1ec8`. The new portable launcher has compile, CPU, read-only disc/preflight and relocation checks; its packaging path has not had a separate headset run. The original owner test used a locally built 1.4.0 native host. The native host bridge source is unchanged from upstream 1.4.0; compatibility with that release is based on source/ABI checks, not an additional headset run of the upstream download.

Movies and some front-end, weather and special scenes use flat/fallback presentation. Seats may need per-car adjustment. FSR, mirror performance and virtual steering need broader acceptance. This beta is a starting point for careful iteration, not a complete remaster.

## Diagnostics

Use **Open Logs** after a problem. Keep `userdata/logs/<session>/` including `preflight.json`, `native.log`, `stdout.log`, `stderr.log` and `exit.json` when present. Also inspect `userdata/last-session.json` for startup/observer errors. A nonzero exit is flagged for review rather than automatically labeled a crash. Include car, event, Y camera, one/both eyes, relevant settings, and a recording timestamp in your report. Logs contain local paths: review them before uploading. Nothing is uploaded automatically.

## Source, credits and licensing

Built on **[u0rhs/burnout3-native](https://github.com/u0rhs/burnout3-native)** v1.4.0, pinned at `253c66565257a17f56d4b2ae57d8df56f0281635`, with a pinned SDL OpenXR integration and AMD FidelityFX FSR1. Thank you to the native port and dependency maintainers. See [build instructions](docs/BUILDING.md), `UPSTREAM.json`, `patches/` and `LICENSES/` for source, revisions and notices.

Our launcher and original VR additions are MIT licensed. Upstream and third-party files retain their own notices. Upstream explicitly excludes generated game code from its MIT grant; we do not republish those sources or the native executable. Driver profile metadata contains hashes and triangle selections, not game meshes or textures. No affiliation with or endorsement by EA, Criterion, Valve or upstream maintainers is implied.
