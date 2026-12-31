# Burnout 3 VR DK

## Download

Choose the package for **where the game runs**. If you stream from Windows to a headset, use the Windows version.

- **Windows PCVR** — [Download v0.3.2-beta.1](https://github.com/CR4zyHoBb1T52P1Ck/burnout3_vr_dk/releases/download/v0.3.2-beta.1/Burnout3VR-DK-0.3.2-beta.1-win64.zip) · [Windows player guide](docs/PLAYER-GUIDE.md). You need the Native 1.4.0 host and your own compatible USA disc image.
- **Steam Frame standalone** — [Open the v0.4.0 technical beta and build guide](https://github.com/CR4zyHoBb1T52P1Ck/burnout3_vr_dk/releases/tag/v0.4.0-standalone.beta.1). This version runs locally on the headset and requires a Linux build machine.

## Steam Frame standalone

Under **Assets**, download `Burnout3VR-Frame-0.4.0-beta.1-linux-arm64.tar.gz` and `SHA256SUMS.txt`. GitHub’s automatic source archives omit the compiled libraries. Use your own USA disc image (`SLUS_210.50`) and build the ARM64 host from the Native checkout pinned in the guide. The Windows `native_play.exe` cannot be used here.

Follow the release instructions in order, starting with checksum verification. Keep your existing setup separate for rollback. For support, include the build, track, car and controls. Review logs for private paths and never attach a disc image, host binary or save.

## Windows PCVR — 0.3.2-beta.1

Mirror and end-of-race results fixes, with the movable paused VR menu. Devon accepted the P44 mirror/results build on Index/G920 and authorized this public beta. Original gamepad controls, optional Index steering, G920 controls and existing calibration remain supported. Full campaign/per-car setup continues.

Download the complete [Windows x64 release](https://github.com/CR4zyHoBb1T52P1Ck/burnout3_vr_dk/releases/tag/v0.3.2-beta.1), extract it to a writable folder and open **Burnout3VR.exe**. Supply your existing Native 1.4.0 host and compatible owned USA ISO; neither is included. Close the game yourself and back up/carry over your **entire `userdata` folder** when upgrading. No personal saves or calibration are shipped.

- Rear-view placement now remains valid as the car travels through world coordinates. **Rear View > Recover Mirror in Front of Head** restores a visible/unlocked mirror. Use the HUD editor for placement, visibility, lock, head/car anchors and dragging.
- **Race Visibility > Pre-Race / Stage Screens > Results** offers headset anchoring (default), or a car-anchored screen with the VR camera at your calibrated per-car seat. Screen distance and width save independently. Unavailable car/stereo views fall back to the headset panel.
- Pause normally, then Y / Index left-stick click opens the VR menu. Point and use A/trigger; grip to move/rotate, grip a corner to scale, B to cancel/back. The menu offers placement, lock, reset, laser and optional haptic settings. Menu placement is included in profile backups/import. The launcher can select the legacy menu for the next launch.

See the [Player guide](docs/PLAYER-GUIDE.md) for setup, controls, calibration, profiles, diagnostics, FAQ and support. G920 steering gain for new calibration is 1.5; the shifter is optional and physical force feedback remains off. Guarded/legacy acquisition remains selectable for the next launch.

Native/per-eye FSR1 remains the upscaler. DLSS, temporal jitter, frame generation, experimental composition/depth capture and physical-wheel force feedback are not enabled in this release. Index/G920 owner acceptance does not establish every car/event/headset/controller. There is no automatic updater, upload or timed shutdown.

This curated public source overlay contains no generated retail code, game assets, personal data or private development history. [Build provenance](docs/BUILDING.md), `UPSTREAM.json` and bundled notices pin native/SDL changes. Thank you to everyone playing, testing, reporting, sharing and supporting the work.

[Source/issues](https://github.com/CR4zyHoBb1T52P1Ck/burnout3_vr_dk) · [YouTube](https://www.youtube.com/@DevDoesDevThings) · [Ko-fi](https://ko-fi.com/devdoesdevthings) · [CTR VR](https://github.com/CR4zyHoBb1T52P1Ck/CTR-VR) · [Bulletstorm VR](https://github.com/CR4zyHoBb1T52P1Ck/BULLETSTORM_VR_DKMOD_RELEASES#download) · [Portal VR](https://github.com/CR4zyHoBb1T52P1Ck/PORTAL_STEAM_FRAME_STANDALONE_VR)
