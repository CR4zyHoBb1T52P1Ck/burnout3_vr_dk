# Burnout 3 VR DK — 0.3.1-beta.1

Thank you to everyone playing, testing, reporting issues, sharing the project and supporting the work. This update brings the accepted steering-wheel input fixes into the public beta.

- Guarded asynchronous SDL input and background device ownership reduce synchronous driver work under the native input mutex. Expired input is neutralized; fresh held pedals can resume without repeated presses.
- Owner-accepted Logitech G920 steering, held accelerator at race start, camera/crash transitions and handoff. Full-range calibration with a separate driving range, gain 1.5 for new calibrations, response/pedal tuning and editable buttons remain in game. Left paddle brake/drift; right paddle boost by default. Shifter optional; physical force feedback off.
- Original gamepad controls and optional Index thumbstick/virtual steering remain supported. Guarded/legacy acquisition is selectable in the launcher's Physical Wheel page for the next launch.
- Rear-view dragging, supported pre-race panel anchoring/placement and frame-bar controls join the existing per-car camera and scoped HUD layouts.

## Setup and updating

Extract the complete Windows x64 ZIP to a writable folder; open **Burnout3VR.exe**. Select your existing [Native 1.4.0 host](https://github.com/u0rhs/burnout3-native/releases/tag/v1.4.0) and compatible owned USA / SLUS_210.50 ISO. Start your SteamVR/OpenXR runtime yourself, Check Setup, then Play in VR. No game data or native host is bundled.

Close the game yourself before upgrading. Back up the old **entire `userdata` folder**, then carry it into the newly extracted package to retain career progress, profiles and physical-wheel calibration. No owner settings or saves are distributed. The game remains owner-controlled with no timed shutdown or automatic updater/upload.

See the bundled Player guide for detailed controls, G920 setup, per-car/race HUD saving, launcher profiles, FAQ and troubleshooting. Collect build/headset/controller, car/event/camera, reproduction steps, timestamp and reviewable local logs for reports.

## Evidence and limits

The owner reported excellent results from P36 held-pedal, camera/crash-transition and input-handoff acceptance on Index/G920. The renderer is unchanged from that tested candidate. The portable launcher was rebuilt for the public version and checked through 180 console backend tests. Renderer CPU validation: 222 cases / 1,822,605 checks; 81 exports unchanged. Public native/SDL patches and ZIP contents/checksums were verified. This is not a measured FPS gain or qualification of every event, driver and headset.

Full campaign/per-car calibration remains in progress. Other OpenXR controller profiles need acceptance. Native/per-eye FSR1 remains the upscaler; DLSS, frame generation and the next grabbable spatial-menu experiments are not included. There are more immersion experiments waiting in the garage.

Thanks to u0rhs/burnout3-native, SDL, Khronos/OpenXR, AMD FidelityFX contributors, the VR modding community and everyone supporting this work. Keep the bundled licenses/notices. Unofficial fan project, with no affiliation or endorsement implied.

[Source/issues](https://github.com/CR4zyHoBb1T52P1Ck/burnout3_vr_dk) · [YouTube](https://www.youtube.com/@DevDoesDevThings) · [Ko-fi](https://ko-fi.com/devdoesdevthings) · [CTR VR](https://github.com/CR4zyHoBb1T52P1Ck/CTR-VR) · [Bulletstorm VR](https://github.com/CR4zyHoBb1T52P1Ck/BULLETSTORM_VR_DKMOD) · [Portal VR](https://github.com/CR4zyHoBb1T52P1Ck/PORTAL_STEAM_FRAME_STANDALONE_VR)
