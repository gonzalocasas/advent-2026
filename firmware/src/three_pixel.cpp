#include "three_pixel.h"

#include <Arduino.h>
#include <driver/rmt.h>

namespace {
using three_pixel::Rgbw;
using three_pixel::kPixelCount;

constexpr auto kChannel = RMT_CHANNEL_0;
constexpr uint8_t kClockDivider = 4;
constexpr uint32_t kTickHz = 20000000;
constexpr uint32_t kStartupDelayMs = 1500;
constexpr uint32_t kFrameMs = 33;
constexpr uint32_t kHeartbeatMs = 500;
constexpr uint32_t kErrorBlinkMs = 125;

constexpr size_t kBytesPerPixel = 4;

bool stripReady = false;
bool heartbeatOn = false;
uint32_t lastHeartbeat = 0;
uint32_t bootAt = 0;
uint32_t lastFrame = 0;

bool show(const Rgbw (&pixels)[kPixelCount]) {
  rmt_item32_t pulses[kPixelCount * kBytesPerPixel * 8]{};
  size_t next = 0;
  for (const auto& color : pixels) {
    // Wire order is GRBW, most significant bit first.
    const uint8_t channels[kBytesPerPixel] = {color.green, color.red, color.blue, color.white};
    for (uint8_t value : channels) {
      for (uint8_t mask = 0x80; mask != 0; mask >>= 1) {
        const bool one = (value & mask) != 0;
        auto& pulse = pulses[next++];
        // 50 ns ticks. A zero is 0.3 us high / 0.9 us low.
        // A one is 0.6 us high / 0.6 us low.
        pulse.level0 = 1;
        pulse.duration0 = one ? 12 : 6;
        pulse.level1 = 0;
        pulse.duration1 = one ? 12 : 18;
      }
    }
  }
  const auto status = rmt_write_items(kChannel, pulses, next, true);
  delayMicroseconds(100);  // Idle low to latch the frame.
  if (status != ESP_OK) Serial.printf("RMT transmit failed: %s\n", esp_err_to_name(status));
  return status == ESP_OK;
}

bool startOutput() {
  rmt_config_t config = RMT_DEFAULT_CONFIG_TX(static_cast<gpio_num_t>(D2), kChannel);
  config.clk_div = kClockDivider;
  config.mem_block_num = 3;  // Fit all 96 bits plus the end marker in hardware memory.
  auto status = rmt_config(&config);
  if (status == ESP_OK) status = rmt_set_source_clk(kChannel, RMT_BASECLK_APB);
  if (status == ESP_OK) status = rmt_driver_install(kChannel, 0, 0);
  uint32_t tickHz = 0;
  if (status == ESP_OK) status = rmt_get_counter_clock(kChannel, &tickHz);
  if (status != ESP_OK || tickHz != kTickHz) {
    Serial.printf("RMT setup failed: %s, clock %lu Hz\n", esp_err_to_name(status),
                  static_cast<unsigned long>(tickHz));
    return false;
  }
  delayMicroseconds(100);
  return true;
}
}  // namespace

void setup() {
  digitalWrite(LED_BUILTIN, HIGH);
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  stripReady = startOutput();
  bootAt = millis();
}

void loop() {
  const uint32_t now = millis();
  if (now - lastHeartbeat >= (stripReady ? kHeartbeatMs : kErrorBlinkMs)) {
    lastHeartbeat = now;
    heartbeatOn = !heartbeatOn;
    digitalWrite(LED_BUILTIN, heartbeatOn ? LOW : HIGH);
  }

  const uint32_t elapsedMs = now - bootAt;
  if (stripReady && elapsedMs >= kStartupDelayMs && now - lastFrame >= kFrameMs) {
    lastFrame = now;
    Rgbw pixels[kPixelCount];
    for (size_t i = 0; i < kPixelCount; ++i) {
      pixels[i] = three_pixel::animationPixel(elapsedMs - kStartupDelayMs, i);
    }
    stripReady = show(pixels);
  }
  delay(1);
}
