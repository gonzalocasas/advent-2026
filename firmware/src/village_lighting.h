#pragma once

#include "three_pixel.h"
#include "village_calendar.h"

namespace village {
using three_pixel::Rgbw;
Rgbw todaysPixel(uint32_t elapsedMs, size_t pixel);
Rgbw housePixel(const LightingTime& time, int revealDay, int houseId,
                float position, size_t pixel);
}  // namespace village
