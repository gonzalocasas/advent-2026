#include <Arduino.h>

namespace {
constexpr uint32_t kBlinkIntervalMs = 500;
uint32_t lastBlinkMs = 0;
bool ledOn = false;
}  // namespace

void setup() {
  // The XIAO ESP32S3 user LED (GPIO21) is active-low.
  digitalWrite(LED_BUILTIN, HIGH);
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  // Do not wait for USB: the village must also start on standalone power.
}

void loop() {
  const uint32_t now = millis();
  if (now - lastBlinkMs >= kBlinkIntervalMs) {
    lastBlinkMs = now;
    ledOn = !ledOn;
    digitalWrite(LED_BUILTIN, ledOn ? LOW : HIGH);

    // Repeat so a monitor connected after boot still gets a heartbeat.
    if (ledOn && Serial) {
      Serial.printf("XIAO ESP32S3 ready | uptime: %lu ms\n",
                    static_cast<unsigned long>(now));
    }
  }
  delay(1);
}
