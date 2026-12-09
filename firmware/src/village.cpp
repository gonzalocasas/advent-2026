#include "village_calendar.h"
#include "village_config.h"
#include "village_layout.h"
#include "village_lighting.h"
#include "village_strip.h"
#include "village_web.h"

#include <Arduino.h>
#include <WiFi.h>
#include <esp_sntp.h>
#include <esp_wifi.h>

#include <atomic>

#if __has_include("village_wifi.local.h")
#include "village_wifi.local.h"
#else
#define VILLAGE_WIFI_SSID ""
#define VILLAGE_WIFI_PASSWORD ""
#endif
#ifndef VILLAGE_AP_PASSWORD
// Password of the village's own network, used when no Wi-Fi is configured.
#define VILLAGE_AP_PASSWORD "julbyen-2026"
#endif

namespace {
constexpr char kSsid[] = VILLAGE_WIFI_SSID;
constexpr char kPassword[] = VILLAGE_WIFI_PASSWORD;
constexpr size_t kLayoutCount = sizeof(kHouses) / sizeof(kHouses[0]);
constexpr size_t kPixelsPerHouse = three_pixel::kPixelCount;
constexpr uint32_t kFrameMs = 33;
constexpr uint32_t kBootMs = 1000;
constexpr uint32_t kReconnectMs = 30000;

constexpr size_t chainLength(size_t chain, size_t slot = 0) {
  return slot < kMaxChainHouses && kChains[chain][slot] != 0
             ? chainLength(chain, slot + 1)
             : slot;
}

// Every slot after the first 0 must also be 0.
constexpr bool tailEmpty(size_t chain, size_t slot) {
  return slot >= kMaxChainHouses || (kChains[chain][slot] == 0 && tailEmpty(chain, slot + 1));
}

constexpr size_t occurrences(uint8_t id, size_t chain = 0, size_t slot = 0) {
  return chain >= village::kChainCount ? 0
         : slot >= kMaxChainHouses     ? occurrences(id, chain + 1, 0)
                                       : (kChains[chain][slot] == id) + occurrences(id, chain, slot + 1);
}

constexpr bool validSlots(size_t chain = 0, size_t slot = 0) {
  return chain >= village::kChainCount ? true
         : slot >= kMaxChainHouses     ? validSlots(chain + 1, 0)
         : kChains[chain][slot] == 0   ? tailEmpty(chain, slot) && validSlots(chain + 1, 0)
                                       : kChains[chain][slot] <= kLayoutCount &&
                                             occurrences(kChains[chain][slot]) == 1 &&
                                             validSlots(chain, slot + 1);
}

constexpr size_t longestChain(size_t chain = 0) {
  return chain >= village::kChainCount
             ? 0
             : (chainLength(chain) > longestChain(chain + 1) ? chainLength(chain)
                                                             : longestChain(chain + 1));
}

static_assert(validSlots(), "List each house ID from 1 to 24 at most once in village_config.h, "
                            "with no gaps inside a chain.");
static_assert(longestChain() > 0, "Connect at least one house in village_config.h.");

village::Rgbw pixels[longestChain() * kPixelsPerHouse]{};
std::atomic<bool> clockSynced{false};
std::atomic<uint8_t> disconnectReason{0};
bool stripReady = false;
bool booting = true;
bool ntpStarted = false;
bool reportedSync = false;
bool statusLedOn = true;
uint32_t bootAt = 0;
uint32_t lastStatusToggle = 0;
uint32_t lastFrame = 0;
uint32_t lastConnect = 0;

void onTimeSync(timeval*) {
  clockSynced.store(true);
}

void onWifiDisconnect(arduino_event_id_t, arduino_event_info_t info) {
  disconnectReason.store(info.wifi_sta_disconnected.reason);
}

const char* wifiFailure(uint8_t reason) {
  switch (reason) {
    case WIFI_REASON_NO_AP_FOUND: return "network not found";
    case WIFI_REASON_AUTH_EXPIRE: return "authentication timed out";
    case WIFI_REASON_AUTH_FAIL: return "authentication rejected";
    case WIFI_REASON_ASSOC_FAIL: return "association rejected";
    case WIFI_REASON_4WAY_HANDSHAKE_TIMEOUT:
    case WIFI_REASON_HANDSHAKE_TIMEOUT: return "security handshake timed out";
    case WIFI_REASON_BEACON_TIMEOUT: return "lost access point signal";
    default: return "disconnected";
  }
}

void startAccessPoint() {
  // Without a home network the village opens its own, so the test page still works.
  if (!WiFi.mode(WIFI_AP) || !WiFi.softAP("Nordic Village", VILLAGE_AP_PASSWORD)) {
    Serial.println("Wi-Fi access point could not start.");
    return;
  }
  Serial.println("Wi-Fi is unset; join the \"Nordic Village\" network for the test page.");
  village::web::start();
  village::web::announce();
}

void startWifi() {
  if (kSsid[0] == '\0') {
    Serial.println("Wi-Fi is unset. Create firmware/src/village_wifi.local.h and rebuild.");
    startAccessPoint();
    return;
  }
  WiFi.persistent(false);
  if (!WiFi.mode(WIFI_STA)) {
    Serial.println("Wi-Fi could not start in station mode.");
    return;
  }
  // Station mode starts the driver before Arduino processes its station-ready event.
  const auto powerStatus = esp_wifi_set_max_tx_power(WIFI_POWER_8_5dBm);
  if (powerStatus != ESP_OK) {
    Serial.printf("Wi-Fi could not set transmit power: %s.\n", esp_err_to_name(powerStatus));
  }
  WiFi.setAutoReconnect(true);
  WiFi.onEvent(onWifiDisconnect, ARDUINO_EVENT_WIFI_STA_DISCONNECTED);
  Serial.println("Joining Wi-Fi...");
  if (WiFi.begin(kSsid, kPassword) == WL_CONNECT_FAILED) {
    Serial.println("Wi-Fi could not start connecting. Check the network settings.");
  }
  village::web::start();
  lastConnect = millis();
}

void updateClock(uint32_t now, bool connected) {
  if (kSsid[0] == '\0') return;
  const auto reason = disconnectReason.exchange(0);
  if (reason != 0) Serial.printf("Wi-Fi: %s (reason %u).\n", wifiFailure(reason), reason);
  if (connected) {
    if (!ntpStarted) {
      sntp_set_time_sync_notification_cb(onTimeSync);
      configTzTime(village::kZurichTime, "ch.pool.ntp.org", "pool.ntp.org", "time.cloudflare.com");
      ntpStarted = true;
      Serial.println("Wi-Fi connected; waiting for time sync.");
    }
    village::web::announce();
  } else if (now - lastConnect >= kReconnectMs) {
    lastConnect = now;
    Serial.println("Retrying Wi-Fi...");
    WiFi.reconnect();
  }
}

void updateStatusLed(uint32_t now, bool connected) {
  if (stripReady && connected) {
    statusLedOn = true;
    lastStatusToggle = now;
    digitalWrite(LED_BUILTIN, LOW);
    return;
  }

  uint32_t interval = 125;  // Connecting or reconnecting.
  if (!stripReady) interval = 60;
  else if (booting) interval = 250;
  else if (kSsid[0] == '\0') interval = 750;
  if (now - lastStatusToggle >= interval) {
    lastStatusToggle = now;
    statusLedOn = !statusLedOn;
    digitalWrite(LED_BUILTIN, statusLedOn ? LOW : HIGH);
  }
}

void paint(const village::LightingTime& time) {
  bool ok = true;
  for (size_t chain = 0; chain < village::kChainCount; ++chain) {
    const size_t count = chainLength(chain);
    if (count == 0) continue;
    for (size_t slot = 0; slot < count; ++slot) {
      const auto id = kChains[chain][slot];
      const auto& house = kHouses[id - 1];
      const auto mode = village::web::houseMode(id);
      for (size_t pixel = 0; pixel < kPixelsPerHouse; ++pixel) {
        pixels[slot * kPixelsPerHouse + pixel] =
            mode == village::TestMode::kCalendar
                ? village::housePixel(time, house.revealDay, id, house.position, pixel)
                : village::testPixel(mode, id, house.position, pixel, millis());
      }
    }
    ok = village::showStrip(chain, pixels, count * kPixelsPerHouse) && ok;
  }
  stripReady = ok;
}
}  // namespace

void setup() {
  digitalWrite(LED_BUILTIN, LOW);
  pinMode(LED_BUILTIN, OUTPUT);
  bootAt = lastStatusToggle = millis();
  Serial.begin(115200);

  stripReady = village::startStrip();
  if (stripReady) paint({});
}

void loop() {
  if (booting && millis() - bootAt >= kBootMs) {
    booting = false;
    startWifi();
  }
  const uint32_t now = millis();
  const bool connected = !booting && kSsid[0] != '\0' && WiFi.status() == WL_CONNECTED;
  updateStatusLed(now, connected);
  if (!booting) updateClock(now, connected);
  const bool synced = clockSynced.load();

  if (synced && !reportedSync) {
    reportedSync = true;
    Serial.println("Time synchronized. Village calendar active.");
  }
  village::web::serve(now);
  // Test mode also runs before the clock is set; calendar houses then stay dark.
  if ((synced || village::web::testing()) && stripReady && now - lastFrame >= kFrameMs) {
    lastFrame = now;
    village::LightingTime lighting{};
    if (synced) {
      timeval time{};
      gettimeofday(&time, nullptr);
      lighting = village::scheduledLighting(time);
    }
    village::web::report(lighting, synced);
    paint(lighting);
  }
  delay(1);
}
