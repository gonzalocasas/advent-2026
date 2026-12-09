#include "village_lighting.h"

#include <math.h>

namespace village {
namespace {
constexpr uint32_t kCycleMs = 12000;
constexpr uint32_t kWindowDelayMs = 950;
constexpr float kPeakLevel = 2.20f;
constexpr float kOutputLimit = 64.0f;

constexpr float kPi = 3.14159265358979323846f;
constexpr float kTau = 2 * kPi;
constexpr float kFinalePeriod = 36.0f;

struct Color {
  float red, green, blue, white;
};

constexpr Color kWarmWhite{0, 0, 0, 1};
constexpr Color kEmber{1, .64f, .25f, 0};
constexpr Color kGold{1, .53f, .12f, 0};
constexpr Color kCranberry{1, .045f, .15f, 0};
constexpr Color kPine{.02f, .92f, .21f, 0};

struct Cue {
  uint32_t timeMs;
  float level;
  float red, green, blue, white;
};

// Match CHRISTMAS_CYCLE in study/lighting.py. Use the physical strip's
// warm-white channel for the warm-white cue.
constexpr Cue kCues[] = {
    {0,        1.10f, 0,      0,     0,      1},
    {1300,     1.55f, 1,      .06f,  .12f,   0},
    {2600,     1.30f, 1,      .06f,  .12f,   0},
    {4000,     1.25f, .015f,  1,     .16f,   0},
    {5300,     1.10f, .015f,  1,     .16f,   0},
    {6800,     1.90f, 1,      .49f,  .045f,  0},
    {8000,     1.55f, 1,      .49f,  .045f,  0},
    {9200,     kPeakLevel, 0, 0,     0,      1},
    {kCycleMs, 1.10f, 0,      0,     0,      1},
};

float blend(float from, float to, float weight) {
  return from + (to - from) * weight;
}
Color blend(Color from, Color to, float weight) {
  return {blend(from.red, to.red, weight), blend(from.green, to.green, weight),
          blend(from.blue, to.blue, weight), blend(from.white, to.white, weight)};
}

Rgbw output(Color color, float level) {
  // Keep the same combined-channel brightness cap as the December 1 build.
  const float sum = color.red + color.green + color.blue + color.white;
  const float scale = kOutputLimit * level / (kPeakLevel * sum);
  return {static_cast<uint8_t>(color.red * scale), static_cast<uint8_t>(color.green * scale),
          static_cast<uint8_t>(color.blue * scale), static_cast<uint8_t>(color.white * scale)};
}

float clamp(float value) {
  return fmaxf(0, fminf(1, value));
}

Rgbw emberPixel(int houseId, size_t pixel, float seconds) {
  const float phase = houseId * 1.93f + pixel * .72f;
  const float drift = .022f * sinf(seconds * kTau / 11 + phase) +
                      .008f * sinf(seconds * kTau / 5.5f + phase * 1.4f);
  return output(blend(kEmber, kWarmWhite, .20f + 2 * drift), .21f + drift);
}

Rgbw finalePixel(float position, size_t pixel, float seconds) {
  const float glow = 1.72f + .38f * sinf(seconds * kTau / 10 - position * kPi);
  const auto candlelight =
      blend(kWarmWhite, kGold, .13f + .05f * sinf(seconds * kTau / 13));
  const int sweep = static_cast<int>(seconds / kFinalePeriod);
  const float time = seconds - sweep * kFinalePeriod;
  const bool reverse = sweep % 2 != 0;
  const float distance = reverse ? 1 - position : position;
  const size_t window = reverse ? 2 - pixel : pixel;
  const float center = 3.5f + 8.5f * distance + .16f * window;
  const float offset = (time - center) / 2.5f;
  const float magnitude = fabsf(offset);
  if (magnitude >= 1) return output(candlelight, glow);

  const float edge = clamp(magnitude / .65f);
  const auto hue = blend(kGold, offset < 0 ? kCranberry : kPine, edge);
  const float weight = .5f + .5f * cosf(kPi * clamp((magnitude - .65f) / .35f));
  const float peak = 2.18f - .87f * edge;
  return output(blend(candlelight, hue, .94f * weight), blend(glow, peak, weight));
}
}  // namespace

Rgbw todaysPixel(uint32_t elapsedMs, size_t pixel) {
  // Left, front and right receive the same cue 950 ms apart.
  const uint32_t phaseMs =
      (elapsedMs % kCycleMs + kCycleMs - pixel * kWindowDelayMs) % kCycleMs;
  const Cue* end = kCues + 1;
  while (phaseMs >= end->timeMs) ++end;
  const Cue& start = *(end - 1);
  const float position = static_cast<float>(phaseMs - start.timeMs) /
                         static_cast<float>(end->timeMs - start.timeMs);
  const float weight = position * position * (3.0f - 2.0f * position);

  const Color color = blend({start.red, start.green, start.blue, start.white},
                            {end->red, end->green, end->blue, end->white}, weight);
  return output(color, blend(start.level, end->level, weight));
}

const char* testModeName(TestMode mode) {
  switch (mode) {
    case TestMode::kCalendar: return "calendar";
    case TestMode::kOff: return "off";
    case TestMode::kWarmWhite: return "white";
    case TestMode::kRed: return "red";
    case TestMode::kGreen: return "green";
    case TestMode::kBlue: return "blue";
    case TestMode::kReveal: return "reveal";
    case TestMode::kEmber: return "ember";
    case TestMode::kFinale: return "finale";
    case TestMode::kIdentify: return "identify";
    default: return "";
  }
}

Rgbw testPixel(TestMode mode, int houseId, float position, size_t pixel, uint32_t ms) {
  const float seconds = ms / 1000.0f;
  switch (mode) {
    case TestMode::kWarmWhite: return output(kWarmWhite, kPeakLevel);
    case TestMode::kRed: return output({1, 0, 0, 0}, kPeakLevel);
    case TestMode::kGreen: return output({0, 1, 0, 0}, kPeakLevel);
    case TestMode::kBlue: return output({0, 0, 1, 0}, kPeakLevel);
    case TestMode::kReveal: return todaysPixel(ms, pixel);
    case TestMode::kEmber: return emberPixel(houseId, pixel, seconds);
    case TestMode::kFinale: return finalePixel(position, pixel, seconds);
    case TestMode::kIdentify:
      // Left, front, right light in turn, then all three flash together.
      return (ms / 250) % 4 == pixel || (ms / 250) % 8 == 7 ? output(kWarmWhite, kPeakLevel)
                                                             : Rgbw{};
    default: return {};
  }
}

Rgbw housePixel(const LightingTime& time, int revealDay, int houseId,
                float position, size_t pixel) {
  if (time.finale) return finalePixel(position, pixel, time.seconds);
  if (revealDay > time.day) return {};
  if (revealDay < time.day) return emberPixel(houseId, pixel, time.seconds);
  return todaysPixel(static_cast<uint32_t>(time.seconds * 1000), pixel);
}
}  // namespace village
