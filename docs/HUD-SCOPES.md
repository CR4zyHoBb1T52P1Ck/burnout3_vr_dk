# Scoped HUD save contract

The original B3VRHUD versions 1–3 file remains the shared camera/element baseline. The sidecar uses B3VRHUDSCOPES 1, quoted stock car and race keys, camera and element ID, anchor/visibility/lock/label and the same finite bounded transform. Wildcard * selects the unused car/race dimension. Exact car+race overlays car-only, race-only and legacy in that order. No legacy placements are retroactively assigned to guessed races.

The capture stage is a persistent GAMEDATA directory ID, not a runtime pointer. The route/stage/logic/weather/mirror key separates known race contexts without incorporating transient counters. Same-route career events require hardware acceptance; no claim of an extracted career-event ID is made. Missing identity refuses scoped saves.

Writes validate the full candidate, verify a pending file, preserve and verify the previous sidecar, then verify the replacement. A changed external file or future/malformed schema blocks saving. Transition failures retain the draft under its old context. The launcher imports/backups all seven files byte-for-byte and never changes calibration when applying common options.

CPU acceptance source: tests/scoped_hud_acceptance.cpp. Build using C++20 with include paths src/b3replay, include and src/b3gfx; the focused HUD harness is header-only and needs no game/native link units. Use static linking and section garbage collection as in upstream CPU checks. Run from an isolated writable project-drive checks folder; filesystem fixtures and backups are retained there. This console harness calls no game, GUI, SDL/OpenXR, GPU or hardware entry point.
