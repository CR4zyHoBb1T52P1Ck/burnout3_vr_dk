# Burnout 3 VR DK | Steam Frame Standalone Beta Test

**Early release · Pre-1.0 · v0.4.0-standalone.beta.1 · P210**

Thank you to everyone who asked for standalone, tested a build or shared a clip. This is our first public Steam Frame test. The racing runs locally on the headset once installed. Please start with a short race and tell us how the road looks at speed.

**Technical beta for Linux users.** Download the ARM64 tar.gz release asset and SHA256SUMS.txt. GitHub's automatic source archives omit the compiled libraries. The mod includes the P210 renderer and SDL. You need your own compatible USA disc image (SLUS_210.50), the separate Native source checkout and a local ARM64 host build. No ISO, generated game executable, saves or runtime are distributed. The Windows native_play.exe cannot be used. PCVR users should keep their existing Windows release.

## Setup

1. On a Linux build machine, use Python 3.9+, Git, Clang 18 with LLD, AArch64 glibc development files, C++20 libstdc++ headers (GCC 12 or later) and ARM64 zlib development files. For cross-building on x86 Linux use the aarch64-linux-gnu GCC/G++ cross toolchain and ARM64 zlib for that target. Use a compatible glibc baseline for your Frame. Allow substantial time and disk for 5,020 objects. Use an ordinary account. Do not change the headset OS to install build tools.
2. Verify the download, then build the host from a clean [Native 1.4.0 checkout](https://github.com/u0rhs/burnout3-native/tree/253c66565257a17f56d4b2ae57d8df56f0281635). Keep all build outputs private. Run from a new folder.

```bash
sha256sum -c SHA256SUMS.txt
tar -xzf Burnout3VR-Frame-0.4.0-beta.1-linux-arm64.tar.gz
git clone https://github.com/u0rhs/burnout3-native.git native-src
git -C native-src checkout --detach 253c66565257a17f56d4b2ae57d8df56f0281635
cd Burnout3VR-Frame-0.4.0-beta.1
python3 -I -B build_host.py ../native-src --check
python3 -I -B build_host.py ../native-src --jobs 2
```

3. Transfer only the extracted mod folder including the locally built native_play and host.sha256 to a new writable, executable directory on Frame. Leave the sibling host-build-* folder on the build machine. Use native ARM64 Python 3.9+, Bash, flock, X11/XWayland, SteamVR/OpenXR, Vulkan and the ARM64 OpenXR loader. If the loader is missing, supply a compatible trusted ARM64 libopenxr_loader.so.1 in a loader subdirectory. Use the local Frame VR session and disconnect PC streaming. From inside the mod folder on Frame run

```bash
chmod 700 . native_play play.sh
./play.sh "/absolute/path/to/your/game.iso" --report
```

4. Replace the example path with your actual absolute path. Resolve any reported blockers. The report checks the package, platform and disc without starting the game. For a Steam shortcut, add play.sh as a non-Steam VR game, set its working directory to the package folder, leave Proton off and pass your quoted absolute ISO path as the launch option. Alternatively link an existing disc with `ln -s "/absolute/path/to/your/game.iso" Burnout-USA.iso` inside the package and leave options blank. Start from Frame, or run `./play.sh "/absolute/path/to/your/game.iso"` in the same graphical session. Quit normally when finished.

## What to try

- Use motion controllers from the start. Try the left stick for steering or hold grip and steer the virtual wheel. Right trigger accelerates and left trigger brakes. Try A to confirm and B to return. A compatible gamepad is another option.
- Cycle cameras with left stick click or gamepad Y. Pause with right stick click or Start, then use the camera button to open VR settings. Adjust the seat before the wheel, HUD and rear view. Check that placement survives a second launch.
- Try a crash, a camera change and the results screen. Check distant signs, mirror, input recovery, bobblehead and comfort. Stop if stereo or tracking feels wrong.

## Limits and feedback

The P210 renderer ran on the developer's Frame. One cockpit sample averaged about 36 application FPS at 72 Hz. Display refresh and game FPS differ. Adaptive shading and gaze features depend on runtime support. Gameplay uses stereo. Multiview work is experimental. This is a Steam Frame Linux build only. Quest standalone, DLSS and physical wheel support are outside this test.

The new clean-profile launcher and Linux host recipe still need a fresh-device test. Toolchain and runtime differences may prevent startup. The first profile starts from defaults. Camera placement can need adjustment per car. Back up the whole userdata folder with the game closed before updating. Retain your old folder for rollback. No automatic migration, uploads or time limit.

Check reports/ for startup output and private-*/logs/native.log for game logs. Session folders can grow. Review logs for private paths. [Report a problem](https://github.com/CR4zyHoBb1T52P1Ck/burnout3_vr_dk/issues) with version, runtime, track, car, controls and steps. Never attach a disc, host binary or save.

Thanks to u0rhs and the Native contributors, SDL, Khronos, AMD FidelityFX and the VR community. See LICENSES for terms and Native licensing boundaries. Unofficial fan project. All game rights belong to their respective owners.

[Dev Does Dev Things](https://www.youtube.com/@DevDoesDevThings) · [Projects](https://github.com/CR4zyHoBb1T52P1Ck) · [Support](https://ko-fi.com/devdoesdevthings)
