#include "village_calendar.h"

#include <time.h>

namespace village {
namespace {
constexpr int kFirstSeason = 2026;
constexpr int kDecember = 11;  // tm_mon starts at zero.
constexpr int kRevealHour = 7;
constexpr int kFinaleHour = 22;
constexpr int kFinaleDay = 24;

time_t decemberTime(int year, int day, int hour) {
  tm local{};
  local.tm_year = year - 1900;
  local.tm_mon = kDecember;
  local.tm_mday = day;
  local.tm_hour = hour;
  local.tm_isdst = -1;
  return mktime(&local);
}

float phaseSeconds(const timeval& now, time_t start, int period) {
  // Wrap before converting to float so animation stays smooth months later.
  return static_cast<float>((now.tv_sec - start) % period) + now.tv_usec / 1000000.0f;
}
}  // namespace

LightingTime scheduledLighting(const timeval& now) {
  const time_t instant = now.tv_sec;
  tm local{};
  if (!localtime_r(&instant, &local)) return {};
  const int year = local.tm_year + 1900;
  const int seasonYear = year - (local.tm_mon != kDecember);
  if (seasonYear >= kFirstSeason) {
    const time_t finaleStart = decemberTime(seasonYear, kFinaleDay, kFinaleHour);
    // The two glow oscillations and the alternating sweep repeat together every 4680 s.
    if (instant >= finaleStart) return {24, true, phaseSeconds(now, finaleStart, 4680)};
  }
  if (local.tm_mon != kDecember || year < kFirstSeason) return {};

  const int day = local.tm_mday - (local.tm_hour < kRevealHour);
  if (day == 0) return {};
  // The 12 s daily cues and 11 s / 5.5 s embers repeat together every 132 s.
  return {day, false, phaseSeconds(now, decemberTime(year, day, kRevealHour), 132)};
}
}  // namespace village
