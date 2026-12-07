Current 0.2.0-beta.1 controls, Index driving, menu mapping and HUD editing: see [PLAYER-GUIDE.md](PLAYER-GUIDE.md#controls).

Earlier gamepad reference:

# Beta controls

Original gamepad controls remain the first gameplay reference. Y cycles normal native cameras and our Hood/Driver views. The added menu uses the normal pause screen: pause, then Y. Up/Down selects, Left/Right adjusts, A chooses, B backs out, X defaults a supported selected value. Resume through the native pause controls.

Use Camera pages for mount, right/height/forward offsets, per-car saved positions, car visibility, verified driver hiding and cockpit glass. Driver filtering is hash-pinned to compatible stock car geometry; a mismatch leaves geometry intact and logs a diagnostic. It does not blindly hide the entire car. Some cars lack full native interior artwork.

HUD placement: HUD > Place HUD with Index controllers. Point at an element and hold grip/trigger to move/rotate. Stick Up/Down changes size, Left/Right depth. A changes Camera/Car anchor. Right Index B saves; left B cancels. Gamepad B cancels. Layouts are retained for native/hood/driver views separately. Reset remains a draft until saved.

Rear View offers ON/OFF and AUTO/CAR/CAMERA anchoring. HUD offers marker/label groups and large score-panel minimum distance. Settings preview while paused and save on changes. Unknown schemas and save failures are preserved/reported rather than silently discarded.

Experimental virtual steering is OFF by default. Index wheel calibration/grip and controller throttle/brake need a dedicated acceptance pass. Physical wheel enumeration, force feedback and haptic steering are not released features.

End a session by closing the game window yourself. Closing the launcher does not stop it. Cancel Check only cancels pending preflight before handoff.
