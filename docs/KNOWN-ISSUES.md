# Known issues / acceptance still needed

- Windows x64, Native 1.4.0, compatible owned USA ISO and SteamVR only in this first launcher. No bundled native executable, disc image or automatic dependency download.
- Index is the tested headset. Steam Frame and other headsets/runtimes need acceptance.
- Some movies, menus, photo/weather/split-screen and special scenes retain flat or fallback rendering. Stereo scene coverage is not universal.
- 67 stock-car driver profiles have CPU/source coverage, including one explicit no-separate-driver case. Not every vehicle has a headset-approved seat preset. Per-car camera adjustment remains useful, especially for newly unlocked vehicles.
- Signage, tokens, large score panels and rear view have improved, but broader event/car/view parity and rear-pass performance need more owner testing.
- FSR1 is available but defaults to native rendering; alpha/buffer-retention follow-up work is not silently substituted into the accepted P9 binary. Compare in both eyes before relying on it.
- Virtual wheel remains experimental and OFF. Physical steering wheels and haptic/motor support are later work.
- New portable launcher: CPU/static preflight tested. Headset acceptance applies to the renderer through the earlier owner launcher, not a new public-package headset session.
- Native host version cannot be proven from its filename/PE header alone. Select the explicitly supported upstream 1.4.0 host; unknown versions are unsupported.
- SteamVR/display-driver global caches retain their installed locations; supported game/mod outputs are redirected into the extracted beta folder. Do not extract this package to a read-only folder.
- If the renderer falls back to desktop after XR initialization fails, close the game yourself and review logs. The launcher does not force-stop it.
