#pragma once

#include "village_calendar.h"
#include "village_lighting.h"

#include <stdint.h>

// A small web page on the village network for testing the lights house by
// house: http://village.local/ (or the IP address printed on the serial monitor).
namespace village::web {
// Starts the HTTP server. Call once the Wi-Fi driver is running.
void start();
// Announces http://village.local/ once the network is up. Safe to call repeatedly.
void announce();
// Handles requests and ends test mode after 30 minutes without a request.
void serve(uint32_t now);
// What the calendar is showing, for the status line on the page.
void report(const LightingTime& time, bool synced);

bool testing();
TestMode houseMode(int houseId);
}  // namespace village::web
