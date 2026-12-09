#pragma once

#include "three_pixel.h"
#include "village_calendar.h"

namespace village {
using three_pixel::Rgbw;
Rgbw todaysPixel(uint32_t elapsedMs, size_t pixel);
Rgbw housePixel(const LightingTime& time, int revealDay, int houseId,
                float position, size_t pixel);

// Light modes the test page can force on a single house.
enum class TestMode : uint8_t {
  kCalendar,  // Follow the Advent calendar, as without test mode.
  kOff,
  kWarmWhite,  // White channel only.
  kRed,
  kGreen,
  kBlue,
  kReveal,  // The reveal-day cycle.
  kEmber,   // The glow of an earlier day.
  kFinale,
  kIdentify,  // Blinks so the house can be found.
  kCount,
};
const char* testModeName(TestMode mode);
Rgbw testPixel(TestMode mode, int houseId, float position, size_t pixel, uint32_t ms);
}  // namespace village
