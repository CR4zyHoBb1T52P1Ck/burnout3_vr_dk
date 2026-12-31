// Runtime-neutral XR frame data. Including this header never loads a runtime.
#ifndef B3GFX_XR_FRAME_H
#define B3GFX_XR_FRAME_H
#include "b3gfx/stereo_projection.h"
#include <array>
#include <atomic>
#include <cstdint>
#include <cmath>
namespace b3gfx::xr {
struct Pose {
    float orientation[4] = {0, 0, 0, 1};
    float position[3] = {};
    bool orientation_valid = true, position_valid = true;
};
struct EyeSample {
    Pose pose;
    stereo::Fov fov;
};
// Metres in the yaw-recentered LOCAL frame. Does not alter tracking, camera or gamepad input.
struct PanelLayout {
    bool visible = true;
    float x = 0, height = -.65f, distance = 1.8f, width = 1.0f;
    bool valid() const {
        return std::isfinite(x) && std::abs(x) <= 3 && std::isfinite(height) && std::abs(height) <= 3 &&
               std::isfinite(distance) && distance >= .5f && distance <= 5 &&
               std::isfinite(width) && width >= .25f && width <= 4;
    }
};
struct Hand {
    Pose pose;
    bool active=false, grip=false, select=false, anchor=false, menu=false;
    float stick_x=0,stick_y=0;
};
struct Frame {
    std::uint64_t id = 0;
    std::int64_t display_time = 0;
    bool should_render = false, focused = false;
    bool mirror_desktop = true, mirror_panel = false;
    int upscale = 0, sharpness = 30;
    Pose origin, head;
    PanelLayout panel;
    std::array<Hand,2> hands;
    std::array<EyeSample, 2> eyes;
};
enum class Begin { kIdle, kFrame, kError };
enum class Content { kEmpty, kPanel, kStereo, kStereoOnly };
inline bool has_eyes(Content c) { return c == Content::kStereo || c == Content::kStereoOnly; }
inline bool has_panel(Content c) { return c == Content::kPanel || c == Content::kStereo; }
inline bool uses_chain(Content c, unsigned i) { return i < 2 ? has_eyes(c) : i == 2 && has_panel(c); }
// -1: ordinary desktop focus; 0/1: XR session focus. Does not remap controller input.
inline std::atomic<int>& focus_override() {
    static std::atomic<int> f{-1};
    return f;
}
inline bool effective_focus(bool desktop, bool hold_unfocused) {
    const int f = focus_override().load(std::memory_order_relaxed);
    return !hold_unfocused || (f < 0 ? desktop : f != 0);
}
}  // namespace b3gfx::xr
#endif
