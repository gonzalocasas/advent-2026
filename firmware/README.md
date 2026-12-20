# Village firmware

PlatformIO + Arduino firmware for the **Seeed Studio XIAO ESP32S3** on the
base board. It runs the Advent calendar, the Christmas finale and a test page
on the local network. Open the repository root in VS Code with the PlatformIO
extension; its Build, Upload and Serial Monitor tasks use the root
`platformio.ini`, which has a single `village` environment.

## Chains

The firmware drives the base board's **four chains**, one per output:

| Chain | Pin | Houses in data order |
| --- | --- | --- |
| A | D0 / GPIO1 | 13 → 14 → 15 → 16 → 17 → 18 |
| B | D1 / GPIO2 | 01 → 02 → 06 → 03 → 04 → 05 |
| C | D2 / GPIO3 | 07 → 19 → 20 → 21 → 22 → 23 → 24 |
| D | D3 / GPIO4 | 08 → 09 → 10 → 11 → 12 |

Within each house the pixels run left → front → right. The chains are listed
in [village_config.h](src/village_config.h). To skip houses that are not
installed yet, end a chain early with `0`. The build stops with an error if a
house appears twice or a chain has a gap. One RMT transmitter sends the
chains one after another, about 0.7 ms each; idle outputs stay low.

The bit timing gives a 0.7 µs high time for a one. The SKC6812 LEDs on the
house boards need at least 0.65 µs.

The build reads reveal dates and left-to-right sweep positions from the
[village layout](../village/outputs/clusters/layout.json), through
[tools/village_layout.py](tools/village_layout.py).

## Set up and upload

From the repository root, copy the Wi-Fi template once:

```sh
cp -n firmware/src/village_wifi.example.h firmware/src/village_wifi.local.h
```

Edit `firmware/src/village_wifi.local.h` with your 2.4 GHz network name and
password. The file is ignored by Git. Unplug the 5 V adapter for the USB
upload, then run:

```sh
pio run -t upload
pio device monitor   # optional
```

If `pio` is not on your shell PATH, use `~/.platformio/penv/bin/pio`. In VS
Code, use **PlatformIO → Project Tasks → village → Upload**. The first build
may download toolchain packages. The Espressif32 platform is pinned to 7.0.1
(Arduino ESP32 2.0.17) so builds stay reproducible. All libraries come with
the Arduino framework.

Use a USB-C **data** cable. If several serial devices are connected, pass
`--upload-port /dev/cu.usbmodemXXXX` (from `pio device list`). Close the
serial monitor before uploading. If the board will not enter download mode,
hold BOOT, press and release RESET, then release BOOT and retry. D3 on the
base board makes it safe to leave USB plugged in alongside the adapter.

## Behaviour

On power-up, the houses stay dark until the first internet time sync. The
controller keeps time through Wi-Fi interruptions while it remains powered
and reconnects automatically. The onboard LED blinks at boot, blinks faster
while Wi-Fi connects or reconnects, and stays solid once Wi-Fi is connected.
The solid LED can come on before time sync. A very rapid blink signals an LED
output failure. A slow blink after boot signals missing Wi-Fi settings.
The serial monitor is optional. Wi-Fi transmit power is capped at 8.5 dBm.
This setting resolved authentication timeouts on the village XIAO with
the default Wi-Fi power saving active.

Each house reveals at **07:00 Zurich time**. On December 2, for example,
House 09 shows the bright daily animation until 07:00, then becomes a slow
ember while House 19 takes over the bright 12-second warm-white, red,
evergreen and gold animation.
Future houses stay dark. From **December 24 at 22:00 CET**, connected houses
glow with alternating cranberry, gold and pine sweeps every 36 seconds until
midnight at the start of December 1 the following year.

### Test page

The village firmware serves a small test page on the local network at
**http://village.local/**. If `.local` names don't resolve, the serial monitor
prints the IP address. The page lists every chain in data order. Start test mode
there and give any house its own light, or set all of them at once:

| Mode | What the house shows |
| --- | --- |
| Calendar | What the Advent calendar shows now (the default) |
| Off | Dark |
| Warm white, Red, Green, Blue | One LED channel at the normal brightness cap, to check each colour |
| Reveal cycle | The bright 12-second reveal-day animation |
| Ember glow | The slow glow of an earlier day |
| Finale | The Christmas finale sweeps |
| Identify | Left, front and right light in turn, then flash together, to find a house and check its pixel order |

Test mode also works before the first time sync. Houses left on Calendar then
stay dark. **End test mode** returns every house to the calendar, and test
mode ends by itself 30 minutes after the last change. The page has no
password: anyone on the same network can open it.

Without Wi-Fi settings, the controller opens its own network, **Nordic
Village**, with the password `julbyen-2026`. Join it and open
http://village.local/ or http://192.168.4.1/. To change the password, add
`#define VILLAGE_AP_PASSWORD "..."` (8 characters or more) to
`village_wifi.local.h`.

## Pin assignments

| Function | Arduino pin | ESP32S3 GPIO |
| --- | --- | --- |
| Chain A data to the buffer | `D0` | GPIO1 |
| Chain B data to the buffer | `D1` | GPIO2 |
| Chain C data to the buffer | `D2` | GPIO3 |
| Chain D data to the buffer | `D3` | GPIO4 |
| Optional I²C clock module SDA | `D4` | GPIO5 |
| Optional I²C clock module SCL | `D5` | GPIO6 |
| Onboard heartbeat LED (active-low) | `LED_BUILTIN` | GPIO21 |

D2 is an ESP32-S3 strapping pin; it only matters if the JTAG source eFuse is
set, which it is not by default. The circuit is in
[PCB.md](../village/electronics/PCB.md#base-board).

References: [PlatformIO board definition](https://docs.platformio.org/en/stable/boards/espressif32/seeed_xiao_esp32s3.html)
and [Seeed getting started / pinout](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/).
