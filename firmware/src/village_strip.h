#pragma once

#include "three_pixel.h"

namespace village {
constexpr size_t kChainCount = 4;

// Holds every chain output low, then prepares one RMT transmitter.
bool startStrip();
// Sends one frame to chain 0-3 (A-D on D0-D3). Other outputs stay low.
bool showStrip(size_t chain, const three_pixel::Rgbw* pixels, size_t count);
}  // namespace village
