# XIAO ESP32S3 firmware

PlatformIO + Arduino firmware for the **Seeed Studio XIAO ESP32S3**.
Open the repository root in VS Code with the PlatformIO extension; its Build,
Upload and Serial Monitor tasks use the root `platformio.ini`.

The Espressif32 platform is pinned to 7.0.1, matching the installed toolchain
(Arduino ESP32 2.0.17). The board definition enables USB CDC serial and configures
the board's flash and PSRAM. All libraries come with the Arduino framework.

## Village firmware

For the two-tray bench setup, use this data order:
**level shifter → House 09 DIN → House 09 DOUT → House 19 DIN**. Insulate
House 19 DOUT. Within each tray, the pixels run left → front → right. When
adding trays, edit `kConnectedHouses` in [village_config.h](src/village_config.h)
to match the physical chain from the controller, then reflash. Omit any
bypassed socket. The build reads reveal dates and left-to-right sweep positions
from the [village layout](../nordic_advent_handoff/outputs/clusters/layout.json).

From the repository root, copy the Wi-Fi template once:

```sh
cp -n firmware/src/village_wifi.example.h firmware/src/village_wifi.local.h
```

Edit `firmware/src/village_wifi.local.h` with your 2.4 GHz network name and
password. The file is ignored by Git. Disconnect external LED power for the
USB upload, then run:

```sh
~/.platformio/penv/bin/pio run -e village -t upload
```

If `pio` is already on your PATH, use `pio` directly. In VS Code, use
**PlatformIO → Project Tasks → village → Upload**.

On power-up, the houses stay dark until the first internet time sync. The
controller keeps time through Wi-Fi interruptions while it remains powered
and reconnects automatically. The onboard LED blinks at boot, blinks faster
while Wi-Fi connects or reconnects, and stays solid once Wi-Fi is connected.
The solid LED can come on before time sync. A very rapid blink signals an LED
output failure. A slow blink after boot signals missing Wi-Fi settings.
The serial monitor is optional. Wi-Fi transmit power is capped at 8.5 dBm.
This setting resolved authentication timeouts on the village XIAO with
the default Wi-Fi power saving active.

Each house reveals at **07:00 Zurich time**. On December 2, House 09 shows the
bright daily animation until 07:00, then becomes a slow ember while House 19
takes over the bright 12-second warm-white, red, evergreen and gold animation.
Future houses stay dark. From **December 24 at 22:00 CET**, connected houses
glow with alternating cranberry, gold and pine sweeps every 36 seconds until
midnight at the start of December 1 the following year. The brightness cap is
the same as the December 1 build.

For the current two-tray setup, see the [bench wiring notes](../nordic_advent_handoff/ELECTRICAL.md#two-tray-village-bench-setup).

## Build and upload

Run from the repository root:

```sh
pio run
pio device list
pio run --target upload
pio device monitor
```

If `pio` is not on your shell PATH, use `~/.platformio/penv/bin/pio` in its
place, or run `export PATH="$HOME/.platformio/penv/bin:$PATH"` for that terminal.
The first build may download missing toolchain packages.

Connect the board using a USB-C **data** cable. Upload normally detects the port.
If multiple serial devices are connected, select the XIAO explicitly:

```sh
pio run --target upload --upload-port /dev/cu.usbmodemXXXX
pio device monitor --port /dev/cu.usbmodemXXXX
```

Replace the example port with the one reported by `pio device list`. Close the
serial monitor with Ctrl+C before uploading. If the board will not enter download
mode, hold BOOT, press and release RESET, then release BOOT and retry upload.
Press RESET afterward if needed; the serial port may change after a reset.

## Starter behavior

`firmware/src/main.cpp` blinks the onboard user LED every 500 ms and prints an
uptime heartbeat once a second at 115200 baud. It boots without a serial monitor
and leaves the external lighting pins unconfigured. This checks the basic board,
USB upload and serial connection before adding village lighting control.

## House 01 three-pixel test

Use the [bench wiring diagram](../nordic_advent_handoff/wiring/bench-wiring.svg).
Leave the three SK6812 RGBW pixels joined on the strip for the first test.
Power the XIAO over USB-C and the strip from the separate 5 V supply, with a
shared ground and the XIAO's 5V pad open.

```sh
pio run -e house01_led_test -t upload
```

For a bench restart, turn on the strip's 5 V supply before powering the XIAO
over USB-C. After about 1.5 seconds the three-pixel test loops automatically:

1. **Past day** for 5 seconds. Low warm white with independent amber flicker.
2. **Today** for 5 seconds. One complete warm-white breath with a brief flare
   from left to right near its peak.

The test uses the dedicated warm-white channel and caps brightness for the
bench. The onboard LED blinks steadily. A fast blink signals a problem with
the XIAO's LED data output routine.

## December 1 single house

Connect House 09 as the only tray on the [one-house bench harness](../nordic_advent_handoff/wiring/bench-wiring.svg).
The three SK6812 RGBW pixels are in **left → front → right** order.
Connect tray DIN to the shifter through the existing data resistor and
leave tray DOUT insulated. Upload through USB-C with the base power disconnected.

From the repository root (`advent-2026`, where `platformio.ini` lives), build
and then upload with these commands:

```sh
pio run -e day01
pio run -e day01 -t upload
```

In VS Code, open the repository root and use **PlatformIO → Project Tasks →
day01 → Build** or **Upload**. The default environment builds the starter blink.
For normal operation, power the LED rail and shifter HV before starting
the XIAO. It starts the animation about 1.5 seconds after power-up and
repeats the viewer's 12-second warm white, red, evergreen and gold effect,
with each cue moving from left to front to right. The warm-white cue uses
the strip's dedicated white channel. The combined RGBW output per pixel
is capped at 64 on a 0–255 scale for the bench.

The animation runs continuously at power-up. The onboard LED blinks to show
the controller is running, with a faster blink if LED data output fails.

## Village pin assignments

| Function | Arduino pin | ESP32S3 GPIO |
| --- | --- | --- |
| Pixel data to level shifter | `D2` | GPIO3 |
| Spare | `D3` | GPIO4 |
| Optional I²C clock module SDA | `D4` | GPIO5 |
| Optional I²C clock module SCL | `D5` | GPIO6 |
| Onboard heartbeat LED (active-low) | `LED_BUILTIN` | GPIO21 |

Use the Arduino pad names when adding lighting control. The starter drives
`LED_BUILTIN`. The `day01` and `house01_led_test` builds drive the tray
through D2. See the
[complete pinout and wiring guide](../nordic_advent_handoff/ELECTRICAL.md), including
the D2/GPIO3 reset strapping detail. Harness connector IDs D0–D3 are cable labels,
not Arduino pins.

References: [PlatformIO board definition](https://docs.platformio.org/en/stable/boards/espressif32/seeed_xiao_esp32s3.html)
and [Seeed getting started / pinout](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/).
