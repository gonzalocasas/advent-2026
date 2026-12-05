#include "village_strip.h"

#include <Arduino.h>
#include <driver/rmt.h>
#include <esp_attr.h>
#include <esp_intr_alloc.h>

namespace village {
namespace {
constexpr auto kChannel = RMT_CHANNEL_0;
constexpr uint8_t kClockDivider = 4;
constexpr uint32_t kTickHz = 20000000;
constexpr uint8_t kMemoryBlocks = 4;
constexpr size_t kMaxPixels = 72;
constexpr size_t kBitsPerPixel = 32;

// Longer frames use the RMT interrupt to refill hardware memory during transmission.
DRAM_ATTR rmt_item32_t pulses[kMaxPixels * kBitsPerPixel];

bool check(esp_err_t status, const char* operation) {
  if (status == ESP_OK) return true;
  Serial.printf("LED %s failed: %s\n", operation, esp_err_to_name(status));
  return false;
}
}  // namespace

bool startStrip() {
  rmt_config_t config = RMT_DEFAULT_CONFIG_TX(static_cast<gpio_num_t>(D2), kChannel);
  config.clk_div = kClockDivider;
  config.mem_block_num = kMemoryBlocks;
  if (!check(rmt_config(&config), "RMT configuration") ||
      !check(rmt_set_source_clk(kChannel, RMT_BASECLK_APB), "RMT clock source") ||
      !check(rmt_driver_install(kChannel, 0, ESP_INTR_FLAG_IRAM), "RMT driver setup")) {
    return false;
  }
  uint32_t tickHz = 0;
  if (!check(rmt_get_counter_clock(kChannel, &tickHz), "RMT clock read")) return false;
  if (tickHz != kTickHz) {
    Serial.printf("LED RMT clock failed: expected 20000000 Hz, got %lu Hz\n",
                  static_cast<unsigned long>(tickHz));
    return false;
  }
  delayMicroseconds(100);
  return true;
}

bool showStrip(const three_pixel::Rgbw* pixels, size_t count) {
  if (count == 0 || count > kMaxPixels) return false;
  size_t next = 0;
  for (size_t i = 0; i < count; ++i) {
    const auto& color = pixels[i];
    const uint8_t channels[] = {color.green, color.red, color.blue, color.white};
    for (uint8_t value : channels) {
      for (uint8_t mask = 0x80; mask != 0; mask >>= 1) {
        const bool one = (value & mask) != 0;
        auto& pulse = pulses[next++];
        // At 20 MHz, a zero is high for 0.3 us and a one for 0.6 us.
        pulse.level0 = 1;
        pulse.duration0 = one ? 12 : 6;
        pulse.level1 = 0;
        pulse.duration1 = one ? 12 : 18;
      }
    }
  }

  const auto status = rmt_write_items(kChannel, pulses, next, true);
  delayMicroseconds(100);  // Idle low to latch the frame.
  return check(status, "RMT transmit");
}
}  // namespace village
