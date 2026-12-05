#include "three_pixel.h"

#include <math.h>

namespace three_pixel {
namespace {
constexpr uint32_t kStateMs = 5000;
constexpr uint32_t kCycleMs = 2 * kStateMs;
constexpr float kBenchLevel = 64.0f;
constexpr float kTau = 6.2831853f;

float unit(float value) {
  return fmaxf(0.0f, fminf(value, 1.0f));
}

float pulse(float offset, float width) {
  const float normalized = offset / width;
  return expf(-normalized * normalized);
}

Rgbw warm(float level, float amber, float red = 0.0f) {
  const float intensity = unit(level) * kBenchLevel;
  return {static_cast<uint8_t>(roundf(intensity * amber)),
          static_cast<uint8_t>(roundf(intensity * amber * (.38f - .28f * red))),
          0,
          static_cast<uint8_t>(roundf(intensity * (1.0f - amber)))};
}
}  // namespace

Rgbw animationPixel(uint32_t elapsedMs, size_t pixel) {
  const uint32_t cycleMs = elapsedMs % kCycleMs;
  // The pixels are wired left, front, right. Give each ember its own timing.
  if (cycleMs < kStateMs) {
    const float t = cycleMs / 1000.0f;
    const float phase = pixel * 1.37f;
    const float flicker = .042f * sinf(t*4.1f + phase) + .025f * sinf(t*9.3f + phase*1.4f);
    return warm(.48f + flicker, .13f + flicker*.7f);
  }

  const float t = (cycleMs - kStateMs) / 1000.0f;
  const float flare = pulse(t - 2.2f - pixel*.22f, .4f);
  const float level = .64f - .23f * cosf(t * kTau / (kStateMs / 1000.0f)) + .15f*flare;
  return warm(level, flare*(pixel == 1 ? .42f : .76f), flare*(pixel == 0 ? .45f : .12f));
}
}  // namespace three_pixel
