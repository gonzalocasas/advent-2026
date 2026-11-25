# XIAO ESP32S3 firmware

PlatformIO + Arduino starter for the **Seeed Studio XIAO ESP32S3**.
Open the repository root in VS Code with the PlatformIO extension; its Build,
Upload and Serial Monitor tasks use the root `platformio.ini`.

The Espressif32 platform is pinned to 7.0.1, matching the installed toolchain
(Arduino ESP32 2.0.17). The board definition enables USB CDC serial and configures
the board's flash and PSRAM. No additional libraries are needed yet.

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

## Village pin assignments

| Function | Arduino pin | ESP32S3 GPIO |
| --- | --- | --- |
| Pixel data to level shifter | `D2` | GPIO3 |
| Street-lamp PWM to DFR0457 SIG | `D3` | GPIO4 |
| Optional I²C clock module SDA | `D4` | GPIO5 |
| Optional I²C clock module SCL | `D5` | GPIO6 |
| Onboard heartbeat LED (active-low) | `LED_BUILTIN` | GPIO21 |

Use the Arduino pad names when adding lighting control. The starter only drives
`LED_BUILTIN`; external lighting control is not implemented yet. See the
[complete pinout and wiring guide](../nordic_advent_handoff/ELECTRICAL.md), including
the D2/GPIO3 reset strapping detail. Harness connector IDs D0–D3 are cable labels,
not Arduino pins.

References: [PlatformIO board definition](https://docs.platformio.org/en/stable/boards/espressif32/seeed_xiao_esp32s3.html)
and [Seeed getting started / pinout](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/).
