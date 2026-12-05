#pragma once

#include <sys/time.h>

namespace village {
constexpr const char* kZurichTime = "CET-1CEST,M3.5.0,M10.5.0/3";

struct LightingTime {
  int day;
  bool finale;
  float seconds;
};

// The process timezone must already be set to kZurichTime.
LightingTime scheduledLighting(const timeval& now);
}  // namespace village
