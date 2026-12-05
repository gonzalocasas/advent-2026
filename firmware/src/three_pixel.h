#pragma once

#include <stddef.h>
#include <stdint.h>

namespace three_pixel {
constexpr size_t kPixelCount = 3;

struct Rgbw {
  uint8_t red, green, blue, white;
};

Rgbw animationPixel(uint32_t elapsedMs, size_t pixel);
}  // namespace three_pixel
