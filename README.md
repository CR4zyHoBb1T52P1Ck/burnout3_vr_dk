# Burnout 3 VR DK — 0.2.0-beta.1 source

Windows PCVR integration based on u0rhs/burnout3-native 1.4.0. The release candidate carries the owner-tested P21 behavior plus Index native-menu A/B, portable-calibration and scoped HUD fixes. See docs/PLAYER-GUIDE.md for features, controls, setup, limits and credits.

This is a curated integration source snapshot. It includes the complete hand-written native patch against the pinned base, SDL repair, launcher source, generic defaults and dependency notices. It includes no generated retail game code, game data, private calibration, saves or recordings.

Apply patches/burnout3-native-vr.patch to the exact native commit in UPSTREAM.json. Build with the matching patched SDL/OpenXR source and upstream native build instructions; the checked build remains Windows x64. Set B3_XR_HUD_LAYOUTS to an absolute selected profile path. Its directory owns the seven supported VR settings/profile files. The development fallback remains the documented H: project path; the portable launcher sets the profile explicitly.

Build launcher/Build.ps1 with an explicit output folder. Keep all temporary/cache/output paths on your chosen project drive. The portable binary package uses userdata beside the launcher for supported project state; existing SteamVR/driver global caches keep their installation contracts.

Original gamepad controls remain supported. No timed game shutdown or watchdog is used. DLSS, live physical-wheel/G920 input, force feedback and standalone support are not active release features. Steam Frame qualification is pending.

[Project](https://github.com/CR4zyHoBb1T52P1Ck/burnout3_vr_dk) · [More work](https://github.com/CR4zyHoBb1T52P1Ck) · [Support](https://ko-fi.com/devdoesdevthings)

[YouTube - DevDoesDevThings](https://www.youtube.com/@DevDoesDevThings)
