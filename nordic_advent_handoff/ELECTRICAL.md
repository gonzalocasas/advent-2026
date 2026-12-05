# Advent village wiring proposal

Build plan for the Seeed Studio XIAO ESP32S3, an RS PRO 5 V / 8 A
adapter and a Delock 90174 inlet. The user placed orders for the Delock
setup. The house harness uses **72 pixels**, three per house, from the
BTF-LIGHTING SK68121M144RGBWWW30 reel on hand. The assembled circuit
and measured power budget still need bench verification.

## Circuit layout

Open the [base wiring diagram](wiring/village-wiring.svg) for the single 5 V
input, the fuses and terminal blocks, and the complete data chain through all
72 pixels. The four numbered contacts around each house belong to one keyed
tray connector. Solid dots mark splices and gaps mark insulated crossings.
The [West cluster bench-style diagram](wiring/cluster-west-wiring.svg) zooms in
on the controller, F1, all six West trays and the D1 link to House 16.
The [under-base routing plan](wiring/BASE.md) covers the physical cable runs,
station connectors, and coordinates for the 72 LEDs.

## Two-tray village bench setup

For December 2, use the [village firmware](../firmware/README.md#village-firmware)
with House 09 first and House 19 second. Keep the [bench wiring](wiring/bench-wiring.svg)
at House 09, including the capacitor and series resistor. Connect **09 DOUT
to 19 DIN** and insulate **19 DOUT**. Feed both trays and shifter HV from the
same current-limited 5.00 V bench supply. Power the XIAO over USB-C, leave its
5V pad open, and share ground across the circuit. Switch the LED supply on
before the XIAO.

## December 1 with the existing bench setup

Use the same XIAO, level shifter, series resistor and capacitor that ran
House 01. Put House 09 on that three-pixel test connection when its tray is
ready. Keep the LEDs and shifter HV on the current-limited 5 V bench supply.
If a 5 V USB wall charger is already available, use it for the XIAO's USB-C
port. Keep the grounds common and leave the XIAO 5V pad open. Turn on the
LED supply before the XIAO. The [one-house bench diagram](wiring/bench-wiring.svg)
shows the tested connections. Upload the [December 1 firmware](../firmware/README.md#december-1-single-house)
for the continuous today's-house animation.

Fit and label the passive base harness in parallel. The full RS PRO
distribution and single-supply controller wiring can follow after
the first house is ready.

The houses share one addressable data chain. Each of the four clusters gets
its own fused 5 V feed from a distribution block and returns to common ground.
The four street lamps are unlit decorations. Mount the pixels in trays on
top of the wood and route the harness through the two wire slots per tray.

Connect every pixel ground, the inlet sleeve,
the shifter ground and XIAO GND. Route a ground companion
along each data jumper. The power returns go to the distribution block and
carry the LED current independently of the XIAO ground lead.

## Input and fuses

Use **one 5 V DC source** at J0 for the full base. For testing, set the regulated bench supply
to 5.00 V and use a center-positive barrel lead into the Delock inlet. For
normal use, plug the RS PRO 5 V / 8 A adapter into the same inlet. Current
capacity and current limiting differ between the two supplies. Verify
polarity at the disconnected barrel lead with a meter. [RS PRO adapter](https://ch.rs-online.com/web/p/steckernetzteile/2047562) · [Delock inlet](https://www.delock.com/produkt/90174/merkmale.html)

Wire the J0 center lug to **F0, then the +5 V distribution block**. Put the
holder close to J0. The J0 sleeve goes straight to the common GND block.
Start each branch at the positive block through its own accessible holder.

| Fuse | Location | Rating |
| --- | --- | --- |
| F0 | J0 center → F0 → +5 V distribution | Select for measured total load, inlet wiring and adapter overload behavior |
| F1–F4 | +5 V block → one fuse per cluster → P1–P4 and the tray taps | 2 A each is provisional |

Use holders and fuses with a DC rating for the circuit. Check the fuse's
time-current curve against startup, the weakest downstream wire or connector,
and the supply's fault current. Add protection at a tap if its pigtail needs a
lower fuse rating than the rest of its cluster. Measure the branches and
confirm protection before switching the assembled base to the 8 A adapter.
[Littelfuse fuse selection guide](https://www.littelfuse.com/assetdocs/littelfuse-fuseology?assetguid=c81c1a21-b903-44b6-b46d-180c48f7c3c5)

A fuse opens the circuit under excess current. An ordinary resistor can
heat up under a fault and cannot replace a fuse. The 330 Ω resistor belongs
in the LED data line. Use the rated fuses for the RS PRO installation and the
current-limited supply for the one-house bench test.

## Controller and buffer

The selected controller is the standard **XIAO ESP32S3**. The following
assignments use the board's printed pad labels in Arduino code. Use `D2`
for data and reserve `D4` and `D5` for the optional clock.

The [one-house wiring drawing](wiring/bench-wiring.svg) shows the bench
connections for the RUNCCI-YUN board already on hand, USB-C for the
XIAO, and the adjustable 5 V supply for the pixels and the HV side.

| Board pad | Chip pin | Connection |
| --- | --- | --- |
| D2 | GPIO3 | Addressable data to the pixel level shifter |
| D3 | GPIO4 | Spare |
| D4 / SDA | GPIO5 | Reserved for optional I²C clock module data |
| D5 / SCL | GPIO6 | Reserved for optional I²C clock module clock |
| GND | GND | Common ground |
| USB-C | VBUS and USB data | Programming with the base supply disconnected |

### Remaining S3 pins

| Board pad | Chip pin | Village use |
| --- | --- | --- |
| D0 | GPIO1 | Spare |
| D1 | GPIO2 | Spare |
| D6 / TX | GPIO43 | Spare UART transmit |
| D7 / RX | GPIO44 | Spare UART receive |
| D8 / SCK | GPIO7 | Spare SPI clock |
| D9 / MISO | GPIO8 | Spare SPI input |
| D10 / MOSI | GPIO9 | Spare SPI output |
| Built-in user LED | GPIO21 | Active-low firmware heartbeat |
| BOOT button | GPIO0 | USB download mode |
| 3V3 | Regulated 3.3 V | Shifter LV |
| 5V | USB VBUS | Leave open with USB power. External 5 V input uses a Schottky diode |

D2/GPIO3 is also an ESP32S3 strapping pin for the JTAG signal source at
reset; it becomes normal GPIO afterward. The shifter's pull-up or the
alternate buffer's pull-down can affect that debug selection. Check reset
behavior with the chosen buffer attached before final assembly. This is not
the BOOT button pin. These assignments assume no Sense expansion board.
[Seeed S3 pinout and strapping details](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/).

Harness connector IDs D0–D3 identify removable cable links, not MCU pads.
The controller drives harness connector D0 through the shifter from **D2/GPIO3**.

For a **single-supply installation**, use Seeed's diode-isolated 5V pad
connection. Run a protected 5 V feed through a removable lead and a Schottky
diode to the XIAO 5V pad. The banded cathode faces the XIAO. Connect the
XIAO GND to common ground. The diode is only needed for this pad-power
option. With this option in use, leave USB-C unplugged.
In either setup, feed shifter HV from the first cluster's fused 5 V during
base operation, and feed LV from XIAO 3V3. For firmware uploads, disconnect
base power and unplug the XIAO from the base harness before using computer USB.
[Seeed pinout and power pins](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/#power-pins)

For the three-pixel test, set the bench supply to 5.00 V with an initial
0.30 A current limit. Connect LV to XIAO 3V3, HV to the bench 5 V rail,
and both grounds to the common ground. D2 goes into LV1 and HV1 goes
through 330 Ω near the first DIN. Connect a 1000 µF, 10 V capacitor across
the pixel supply near the strip, with its negative lead to ground. Check
cold starts and the intended controller-to-DIN cable before using this
shifter in the assembled village. The SN74AHCT125N is an alternate buffer
if the signal is unreliable.

For the SN74AHCT125, connect 5 V to VCC and fit a 100 nF bypass capacitor
across VCC and GND close to the chip. For the bench, tie channel 1 active-low
OE to GND, connect D2 to 1A with a 10 kΩ pull-down on 1A, and run 1Y through
330 Ω to the first DIN. Put the resistor near DIN. Disable unused channels
by tying their OE pins to VCC and tie their inputs to GND. Leave unused
outputs open. Add a 1000 µF capacitor rated 10 V near the first pixel
across F1's fused 5 V and GND, observing polarity. The cap serves the West
cluster locally. Leave room for 470–1000 µF after each of F2–F4 if testing
shows local transients. Correct excessive voltage drop in the wiring first
and recheck startup with any added capacitance. Power the LED rail before driving
the data line, and disconnect power before moving connectors. For a final
build with independently switched rails, use a pull-up and open-drain
enable stage on OE to keep the output disabled through startup and shutdown.
[TI buffer data and enable guidance](https://www.ti.com/product/SN74AHCT125) ·
[Adafruit pixel wiring](https://learn.adafruit.com/adafruit-neopixel-uberguide/best-practices).

## House wiring order

Each row in this table is a separate power branch. Run the data in the
listed order from west to east across the four branches. The IDs can go on
the underside of the base. The day order still comes from the cluster
layout JSON.

| Power branch | House IDs in data order | Data indices |
| --- | --- | ---: |
| West | 01 → 02 → 06 → 15 → 14 → 13 | 0–17 |
| Centre-west | 16 → 17 → 18 → 05 → 04 → 03 | 18–35 |
| Centre-east | 07 → 19 → 20 → 21 → 09 → 08 | 36–53 |
| East | 10 → 11 → 12 → 24 → 23 → 22 | 54–71 |

Within each house use **IN → left → front → right → OUT**. Store the three pixel
indices against the house ID in firmware. For a connector between clusters,
carry **data and ground** across the join. Each branch gets its +5 V only
from its own fuse, so an adjacent feed cannot bypass that fuse. All branches
should power up together. A disconnected or unpowered segment interrupts
data to later segments, so keep the cluster connectors accessible.
[Adafruit power distribution guide](https://learn.adafruit.com/adafruit-neopixel-uberguide/powering-neopixels).

## Optional warm-white filament accent

The filament on hand is the standard double-ended Adafruit 5503. Try one
intact 300 mm filament as a softly glowing garland on the square's tree or
in gentle swoops under a market canopy. The lit section is about 285 mm.
Hide both leads down the trunk or posts. Bend the filament front to back
and fasten it to its support so it keeps its shape.
The two electrical contacts are at opposite ends. Adafruit recommends
limiting current to at most 50 mA. On the 5 V rail, start with one
**100 Ω, ¼ W** series resistor per filament and measure its current.
That is roughly 20 mA at a nominal 3 V forward drop. If using several,
wire the resistor-and-filament pairs in parallel. Use a MOSFET
channel if the accent needs independent dimming. Reserve up to 0.25 A
if all five are fitted and run at the full 50 mA limit.
[Adafruit standard filament](https://www.adafruit.com/product/5503) ·
[Bend and mounting guidance](https://learn.adafruit.com/noods-uberguide/physical-properties).

## Power budget and bench test

Your 1 m reel has 144 individually addressable warm-white RGBW pixels.
The pitch is 6.94 mm and the 144-pixel tape is specified at 12 mm wide.
Seventy-two pixels use 0.50 m of active tape, leaving approximately half
the reel for spares. The three pickups on each house are physically
separate. Position individual pixels below them and join the marked
solder pads with short wires in the base. Check the cut marks, solder pad
size and data direction on the actual reel before cutting more than a
sample. Keep the PCB below the floor. The 3 × 8 mm side slots pass the
light out of the pixel, and the PCB does not fit into them.
[BTF-LIGHTING 5 V RGBW product family](https://www.btf-lighting.com/en-intl/products/5v-sk6812-rgbw-addressable-led-strip) ·
[BTF manufacturer catalog, 144-pixel 12 mm version](https://exhibitorsearch.messefrankfurt.com/images/original/document_downloads/10000016202601/508802/1769759081255_208731075.pdf).

BTF listings for this product family differ on power. One shows 25 W/m,
the catalog gives 36 W/m for the 144-pixel IP30 family, and another regional
listing shows 43.2 W/m. These correspond to approximately 2.5 A, 3.6 A
and 4.32 A for 72 pixels at 5 V. Use **80 mA per pixel** as a provisional,
more conservative design allowance until the reel is measured. That gives
**5.76 A** for the houses and **1.44 A** per six-house branch. Allow another
0.5 A for the controller and overhead.
[BTF international listing](https://www.btf-lighting.com/en-intl/products/5v-sk6812-rgbw-addressable-led-strip) ·
[BTF regional listing](https://www.btf-lighting.com/de-intl/products/5v-sk6812-rgbw-addressable-led-strip).

The planning budget is **about 6.5 A** including the filament allowance.
The selected supply is the enclosed **RS PRO 2047562, 5 V / 8 A**
adapter. Its center-positive 5.5 × 2.1 mm barrel plug is 11 mm long.
The drawing assumes a **Delock 90174** 10 A inlet installed with its nut
in an accessible face of the base. Delock lists 9.5 and 12 mm plugs, so
confirm that the RS PRO plug seats firmly before soldering or drilling
the mounting hole. Identify the two lugs with the continuity setting on
the meter while the jack is unpowered. Connect the center lug to the main
DC fuse and the +5 V distribution block. Connect the sleeve lug directly
to the ground block. Insulate both connections.
Use a grounded Swiss Type J to IEC C13 mains cord and keep the adapter
outside the village base.
[RS PRO adapter specifications](https://ch.rs-online.com/web/p/steckernetzteile/2047562) ·
[Delock 90174 specifications](https://www.delock.com/produkt/90174/merkmale.html).

Confirm the [fuse sizes](#input-and-fuses) and check branch current and
far-end voltage under the brightest intended scene before enclosing the base.

The ANSMANN APS 1000 is useful for the bench. At its **5 V setting** it
can supply **1 A (5 W)**, enough for the three-pixel test with the XIAO powered over USB-C. The 12 W marking refers to the 12 V
setting. Check the interchangeable plug's polarity with a multimeter
before connecting the strip. Use a separate regulated 5 V supply for
the full village as designed. A deliberately limited scene might fit within
1 A, but even with the XIAO on separate USB power that budget allows less
than 14 mA per pixel when all 72 are on, before subtracting other loads.
Measure the total at maximum intended brightness before relying on it.
[ANSMANN datasheet](https://media.ansmann.de/files/Products/Standard/1201-0023_APS-1000/1201-0023_APS-1000_DS_EN.pdf).

1. Wire a three-pixel sample cut from the reel at the marked pads. Confirm
   the software's RGBW channel order and measure the white-only and
   all-channels currents on a suitably rated bench supply.
2. Fit the three pixels below the front and side pickups of one printed
   house. Check the star and side windows with all diffusers installed and
   a gift in place. Start with the dedicated warm-white channel at low
   brightness and balance each pickup in software.
3. Measure one cluster at its brightest intended setting and in an
   all-channels test within the supply's limits. Use that measurement to
   check the selected supply, size the wire and fuses, and check for voltage drop and
   unwanted resets on the complete base.

## Firmware handoff

Use the selected pixel protocol and channel order to drive D2, and keep pixel positions indexed by house ID and
read the Advent order from the [cluster layout](outputs/clusters/layout.json).
After Wi-Fi time sync, calculate the current reveal from local time in
Europe/Zurich and switch at 07:00 on December 1–24. Reconstruct the state
after a reboot. Start with pixels dark until the clock is valid, and add
the optional I²C clock only if the village needs reliable starts without
Wi-Fi. Firmware and electrical measurements are still pending.
[Espressif time synchronization and timezone support](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/system_time.html).
