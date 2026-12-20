#pragma once

#include <stddef.h>
#include <stdint.h>

namespace village {
// Each house board carries three SKC6812 RGBW pixels: left, front, right.
constexpr size_t kPixelsPerHouse = 3;

struct Rgbw {
  uint8_t red, green, blue, white;
};
}  // namespace village
