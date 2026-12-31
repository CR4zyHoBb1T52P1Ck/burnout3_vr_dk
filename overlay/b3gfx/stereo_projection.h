// CPU-only optics. Column-major, right-handed view space (-Z forward), infinite reverse-Z.
// FOV angles match OpenXR; no runtime/SDL dependency. SDL's existing renderer uses +Y-up clip matrices.
#ifndef B3GFX_STEREO_PROJECTION_H
#define B3GFX_STEREO_PROJECTION_H
#include <array>
#include <cmath>
#include <limits>
namespace b3gfx::stereo {
using Matrix = std::array<float, 16>;
struct Fov {
    float left = 0, right = 0, up = 0, down = 0;
};
enum class ClipY { kUp, kDown };
// Invalid input leaves out unchanged. A finite positive near plane is in world units.
inline bool projection(const Fov& f, float near_plane, Matrix& out, ClipY y = ClipY::kUp) {
    constexpr double half_pi = 1.57079632679489661923;
    for (float a : {f.left, f.right, f.up, f.down})
        if (!std::isfinite(a) || !(a > -half_pi && a < half_pi)) return false;
    if (!std::isfinite(near_plane) || near_plane <= 0 || !(f.left < f.right && f.down < f.up)) return false;
    const double l = std::tan(double(f.left)), r = std::tan(double(f.right));
    const double b = std::tan(double(f.down)), t = std::tan(double(f.up));
    Matrix p{};
    const double values[] = {2 / (r - l), 2 / (t - b), (r + l) / (r - l), (t + b) / (t - b)};
    for (double v : values)
        if (!std::isfinite(v) || std::abs(v) > std::numeric_limits<float>::max()) return false;
    p[0] = float(values[0]);
    p[5] = float(values[1]);
    p[8] = float(values[2]);
    p[9] = float(values[3]);
    if (y == ClipY::kDown) {
        p[5] = -p[5];
        p[9] = -p[9];
    }
    p[11] = -1;
    p[14] = near_plane;
    out = p;
    return true;
}
}  // namespace b3gfx::stereo
#endif
