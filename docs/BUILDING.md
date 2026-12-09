# Source and build provenance

This repository contains a clean public overlay, not the private development history or generated retail game sources. Apply `patches/burnout3-native-vr.patch` to burnout3-native at exactly `253c66565257a17f56d4b2ae57d8df56f0281635`. The patch contains renderer/port changes, shaders and foundation CPU cases. One foundation HUD test output path is made relative to its test working directory. `SOURCE-MANIFEST.json` pins normalized UTF-8/LF patched files. Native bridge/gameplay source was unchanged from that upstream version in the tested host.

SDL is `ac226f443d79aac0e02ce34d9ca3bfcf044a582a`, with `patches/SDL-OpenXR.patch` (OpenXR repair plus guarded input timestamps). Build a Windows x64 MinGW static SDL prefix with `SDL_GPU_OPENXR=ON`, Vulkan enabled, `SDL_STATIC=ON`, public SDL/OpenXR headers installed, and `lib/libSDL3.a`. Retain upstream notices and record the source/patch identity as `b3-xr-source.json` (`source_commit`, `patch_sha256`). Upstream SDL's own build instructions describe prerequisites. No dependency is fetched by our builder. Existing generated shader SPIR-V headers are included in the native patch.

Use Python 3.11+ and a compatible x64 MinGW-w64 toolchain (the owner build used the upstream-pinned GCC toolchain; its SHA manifest is in the pinned native repository). Configure TEMP/TMP/TMPDIR, Python bytecode and supported build caches on your intended development drive before any build. Inspect free disk/RAM first. On the owner's machine all such work belongs on H:.

```
git -C <native-tree> checkout 253c66565257a17f56d4b2ae57d8df56f0281635
git -C <native-tree> apply --check <this-repo>/patches/burnout3-native-vr.patch
git -C <native-tree> apply <this-repo>/patches/burnout3-native-vr.patch
python tools/build-renderer.py --native <native-tree> --sdl <patched-sdl-prefix> --mingw <mingw64> --output <new-build-folder>
```

The renderer-only script compiles the verified 93-unit translation list and static link libraries used for the fully rebuilt P44 baseline; it does not build or run the native game or copy game data. It needs 8 GiB available RAM and 20 GiB free. Version/date metadata differs for a public rebuild: bit-identical output is not promised. The release ships the exact owner-accepted P44 renderer DLL; the portable launcher is rebuilt with public labels.

Build the portable launcher with Windows PowerShell and installed .NET Framework 4.8 C# compiler:

```
powershell -NoProfile -ExecutionPolicy Bypass -File launcher/Build.ps1 -Output <new-build-folder>
```

`launcher/Tests.cs` is a separate console-only test entry point compiled with `Model.cs`, System.Core and System.Web.Extensions. Arguments: extracted package folder, existing native executable, owned USA ISO, SteamVR folder. It checks read-only disc identity, integrity, safe arguments, cancellation, schema rejection and redirected output paths without starting GUI/game/GPU/XR. Use a disposable extracted package on the development drive: tests seed and mutate only that folder's test settings.

P9's broader CPU/catalog review used owned-data fixtures and private review records; those retail fixtures and raw recordings are not published. The release profile catalog contains hashes/topology indices only. Its 67-profile coverage is separate from headset acceptance.

One development HUD fallback path remains in the exact P9 renderer source. The public launcher always supplies B3_XR_HUD_LAYOUTS and all other supported data/cache/temp paths, so that fallback is not used. Do not start the DLL outside a correctly configured host environment. System SteamVR and graphics-driver stores retain their installed paths.

The physical wheel bridge additionally links dxguid and cfgmgr32 (DirectInput and read-only Windows device diagnostics). It creates no force-feedback effects. The launcher supplies an absolute B3_WHEEL_PROFILE ending in g920.wheel under package userdata/wheel; end users are not required to use H:. The owner development checkout remains on H:.

Synthetic controller/wheel/menu checks: `python tools/check-vr-cpu.py --native <patched-native-tree> --mingw <mingw64> --output <new-test-folder>`. This statically inspects the CPU test executable before running it; only Kernel32/MSVCRT imports are accepted. It does not load SDL or enumerate hardware.

P44 first rebuilt all 93 units. The accepted results-choice revision then rebuilt live.cpp after a complete include-graph audit, reusing 92 hash-verified P44 objects. The distributed renderer is the exact accepted revision; no P43 experimental renderer is included. Public rebuilds remain renderer-only.
