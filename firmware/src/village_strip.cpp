#include "village_strip.h"

#include <Arduino.h>
#include <driver/gpio.h>
#include <driver/rmt.h>
#include <esp_attr.h>
#include <esp_intr_alloc.h>
#include <esp_rom_gpio.h>
#include <soc/gpio_sig_map.h>

namespace village {
namespace {
constexpr auto kChannel = RMT_CHANNEL_0;
constexpr uint8_t kClockDivider = 4;
constexpr uint32_t kTickHz = 20000000;
constexpr uint8_t kMemoryBlocks = 4;
constexpr size_t kMaxPixels = 72;
constexpr size_t kBitsPerPixel = 32;
constexpr gpio_num_t kChainPins[kChainCount] = {
    static_cast<gpio_num_t>(D0), static_cast<gpio_num_t>(D1),
    static_cast<gpio_num_t>(D2), static_cast<gpio_num_t>(D3)};

// Longer frames use the RMT interrupt to refill hardware memory during transmission.
DRAM_ATTR rmt_item32_t pulses[kMaxPixels * kBitsPerPixel];
int attachedChain = -1;

bool check(esp_err_t status, const char* operation) {
  if (status == ESP_OK) return true;
  Serial.printf("LED %s failed: %s\n", operation, esp_err_to_name(status));
  return false;
}

void holdLow(gpio_num_t pin) {
  // Route the pin back to its plain output register, which is low.
  gpio_set_level(pin, 0);
  esp_rom_gpio_connect_out_signal(pin, SIG_GPIO_OUT_IDX, false, false);
}

// One RMT transmitter serves all four chains. Only the chain being sent is
// routed to the RMT signal; the base board's pull-downs keep the rest low.
bool attach(size_t chain) {
  if (attachedChain == static_cast<int>(chain)) return true;
  if (attachedChain >= 0) holdLow(kChainPins[attachedChain]);
  if (!check(rmt_set_gpio(kChannel, RMT_MODE_TX, kChainPins[chain], false), "RMT pin switch")) {
    attachedChain = -1;
    return false;
  }
  attachedChain = static_cast<int>(chain);
  return true;
}
}  // namespace

bool startStrip() {
  for (const auto pin : kChainPins) {
    gpio_reset_pin(pin);
    gpio_set_direction(pin, GPIO_MODE_OUTPUT);
    gpio_set_level(pin, 0);
  }
  rmt_config_t config = RMT_DEFAULT_CONFIG_TX(kChainPins[0], kChannel);
  config.clk_div = kClockDivider;
  config.mem_block_num = kMemoryBlocks;
  if (!check(rmt_config(&config), "RMT configuration") ||
      !check(rmt_set_source_clk(kChannel, RMT_BASECLK_APB), "RMT clock source") ||
      !check(rmt_driver_install(kChannel, 0, ESP_INTR_FLAG_IRAM), "RMT driver setup")) {
    return false;
  }
  attachedChain = 0;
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

bool showStrip(size_t chain, const three_pixel::Rgbw* pixels, size_t count) {
  if (chain >= kChainCount || count == 0 || count > kMaxPixels) return false;
  if (!attach(chain)) return false;
  size_t next = 0;
  for (size_t i = 0; i < count; ++i) {
    const auto& color = pixels[i];
    const uint8_t channels[] = {color.green, color.red, color.blue, color.white};
    for (uint8_t value : channels) {
      for (uint8_t mask = 0x80; mask != 0; mask >>= 1) {
        const bool one = (value & mask) != 0;
        auto& pulse = pulses[next++];
        // At 20 MHz, a zero is high for 0.3 us and a one for 0.7 us. The
        // SKC6812 on the v2 boards needs at least 0.65 us for a one; the v1
        // SK6812 strip accepts both.
        pulse.level0 = 1;
        pulse.duration0 = one ? 14 : 6;
        pulse.level1 = 0;
        pulse.duration1 = one ? 12 : 20;
      }
    }
  }

  const auto status = rmt_write_items(kChannel, pulses, next, true);
  delayMicroseconds(100);  // Idle low to latch the frame.
  return check(status, "RMT transmit");
}
}  // namespace village
