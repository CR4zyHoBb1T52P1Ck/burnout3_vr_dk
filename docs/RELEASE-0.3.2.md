# Burnout 3 VR DK — 0.3.2-beta.1

Thank you to everyone playing, testing, reporting issues, sharing the project and supporting the work. The mirror and end-of-race results fixes are owner accepted, and this update brings them into the public beta alongside the movable VR menu.

- **Mirrors stay available around the track.** World placement no longer trips local HUD bounds. Recover a hidden/misplaced mirror in front of your head, then position, scale, lock or anchor it with the individual HUD controls.
- **Readable end-of-race results.** Headset anchoring is the default. Alternatively, choose car anchoring plus a near-car calibrated seat view. Distance and width save independently; unavailable car/stereo views fall back to the headset panel. The complete native results page bypasses saved gameplay HUD offsets.
- **Movable paused VR menu.** Laser/reticle selection, A/trigger access, grip movement/rotation, corner scaling, locking, placement save/reset, profile import/backup and optional bounded haptic feedback. The legacy-menu next-launch switch remains available.
- **Accepted controls retained.** Original gamepad, optional Index steering and G920 held-pedal/transition/handoff work remain. G920's shifter is optional; physical force feedback is off. Your existing settings/calibration are preserved when you carry over userdata.

## Setup and updating

Extract the complete Windows x64 ZIP to a writable folder and open **Burnout3VR.exe**. Select your existing [Burnout3 Native 1.4.0 host](https://github.com/u0rhs/burnout3-native/releases/tag/v1.4.0) and compatible owned **USA / SLUS_210.50 ISO**. Start SteamVR/OpenXR yourself, Check Setup, then Play in VR. No native host or retail game data is bundled.

Close the game yourself before upgrading. Back up the old **entire `userdata` folder** and carry it into the new extracted folder to keep career progress, VR profiles, HUD/seat/wheel calibration and appearance. Keep your old folder as rollback. New settings use schema 15; older settings load with headset results by default. Reverting to an older beta should use its old backup, not overwrite it with a newer profile. Nothing updates or uploads automatically, and sessions have no automatic shutdown.

## Controls and new options

Pause normally, then Y / Index left-stick click opens VR settings. Point with either controller and use A/trigger to select; grip to move/rotate, grip a corner to resize, B to cancel/back. Menu-placement controls expose lock, save/reset, laser and optional haptics.

**Rear View > Recover Mirror in Front of Head** shows/unlocks only the mirror and saves it; other HUD placements are preserved. **Place / Drag Mirror in HUD Editor** opens its individual controls.

**Race Visibility > Pre-Race / Stage Screens > Results** selects **Headset anchor / native end view** or **Car anchor + near-car seat view**. Both expose saved screen distance and width.

The bundled Player guide covers the full controls, G920 setup, calibration, HUD save scopes, launcher profiles, FAQ and diagnostics. For reports include build, headset/controller, car/event/camera, result style, reproduction steps, recording timestamp and reviewable local logs.

## Evidence and limits

The release renderer is byte-identical to accepted P44 (SHA-256 in VALIDATION.json). The portable launcher is rebuilt with public-version labels; its backend/relocation checks and package checks are reported separately. P44 passed 3,377 visibility/results/projection/profile CPU checks, 4,145 menu/input checks, 12 results profile compatibility checks and 191 launcher backend checks. CPU/build evidence is not headset or measured GPU-performance evidence.

Full campaign/per-car calibration and other headset/controller qualification continue. Native/per-eye FSR1 is included. DLSS, temporal jitter/frame generation, P43 composition/depth experiments and physical-wheel force feedback are not included. There are more immersion experiments waiting in the garage.

Thanks to u0rhs/burnout3-native, SDL, Khronos/OpenXR, AMD FidelityFX contributors, the VR modding community and everyone supporting the work. Keep the bundled licenses/notices. Unofficial fan project; no affiliation or endorsement implied.

[Source/issues](https://github.com/CR4zyHoBb1T52P1Ck/burnout3_vr_dk) · [YouTube](https://www.youtube.com/@DevDoesDevThings) · [Ko-fi](https://ko-fi.com/devdoesdevthings) · [CTR VR](https://github.com/CR4zyHoBb1T52P1Ck/CTR-VR) · [Bulletstorm VR](https://github.com/CR4zyHoBb1T52P1Ck/BULLETSTORM_VR_DKMOD) · [Portal VR](https://github.com/CR4zyHoBb1T52P1Ck/PORTAL_STEAM_FRAME_STANDALONE_VR)
