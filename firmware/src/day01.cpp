#include "village_lighting.h"

namespace three_pixel {
Rgbw animationPixel(uint32_t elapsedMs, size_t pixel) {
  return village::todaysPixel(elapsedMs, pixel);
}
}  // namespace three_pixel
