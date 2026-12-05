#pragma once

#include "three_pixel.h"

namespace village {
bool startStrip();
bool showStrip(const three_pixel::Rgbw* pixels, size_t count);
}  // namespace village
