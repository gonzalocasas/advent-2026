# Build guide

How to build the village from scratch: print the houses, build the wooden
base, solder the electronics, wire the chains and flash the controller. Each
step links to the detailed guide and the files it needs. Budget about a week
of evenings, plus the print time and the board delivery from JLCPCB.

1. [Shopping list](#1-shopping-list)
2. [Print the parts](#2-print-the-parts)
3. [Build the wooden base](#3-build-the-wooden-base)
4. [Build and test the base board](#4-build-and-test-the-base-board)
5. [Solder the house boards](#5-solder-the-house-boards)
6. [Make the feeds and test each chain on the table](#6-make-the-feeds-and-test-each-chain)
7. [Install the village](#7-install-the-village)
8. [Fill the houses](#8-fill-the-houses)

## 1. Shopping list

| What | Details |
| --- | --- |
| Wood | Five 1000 × 97 × 9 mm boards, 3 × 14 mm wood screws |
| Filament | Bambu Lab PLA Wood **White Oak** (20 bodies), PLA Basic **Beige** (bodies 06, 09, 17, 23), PLA Matte **Ivory White** (roofs, paving tile, base box) |
| Power | RS PRO 5 V / 8 A adapter with a barrel plug, Delock 90174 panel-mount barrel inlet |
| Circuit boards | 30 assembled house boards and 5 bare base boards from JLCPCB. Upload files and settings: [ORDER.md](electronics/order/ORDER.md) |
| Parts | Base board parts and 30 SparkFun CAB-14575 lead pairs from Mouser: [BOM upload file](electronics/order/3_mouser_base_board.csv) |
| Controller | Seeed Studio XIAO ESP32S3 |
| Cable | About 2.7 m of 3-core cable, 0.5 mm² or thicker, heat-shrink, labels |
| Box | Four M3 × 8 self-tapping screws for the base board, two wood screws for the box |
| Tools | Soldering iron with a fine chisel tip, 0.5–0.8 mm solder and flux, multimeter, flush cutters, wire stripper, heat gun, drill with a Ø12 mm bit |

## 2. Print the parts

All files are generated from the model and print-ready. Arrange them on
plates in your slicer.

| Part | Files | Filament | Notes |
| --- | --- | --- | --- |
| 24 house bodies | [house-bodies](outputs/house-bodies) | White Oak or Beige, as in each file name | Upright, with build-plate-only supports under the raised floor. Check in the slicer preview that supports reach the floor pocket's ceiling |
| 24 roofs | [house-roofs](outputs/house-roofs) | Ivory White | As exported (gable end down). Try a 5 mm brim with a 0 mm gap |
| Chapel tower and spire | [house-23-spire.stl](outputs/house-roofs/house-23-spire.stl) | Gold or Ivory White | Upright on its spigot, supports to the plate under the sloped foot, 0.12 mm layers |
| Base board box and lid | [base-box](outputs/base-box) | Ivory White | Box upright, lid star side down, no supports |
| Square paving tile | [paving.stl](outputs/clusters/square-paving/paving.stl) | Ivory White | Flat, no supports. Fits an A1 mini plate |

House 23 is the [December 24 chapel](electronics/PCB.md#house-23-the-december-24-house),
taller than the rest and with a separate lantern tower that drops into its
roof. The bodies of houses 04, 09, 16 and 21 are wider and have ribs that
centre the house board.

Test one house first: fit a body, its roof and a wrapped 50 × 50 × 60 mm
gift together, and check that a rear roof lifts off under your shelf.

## 3. Build the wooden base

The base is **1097 × 291 mm**, with a 9 mm raised rear step and two
crosspieces underneath that hold it 15 mm off the shelf for the cables.
[Board assembly drawing](outputs/base/board-assembly.png)

| Part | Cut and placement |
| --- | --- |
| Main deck B1–B3 | Three uncut boards side by side |
| End extension B5a | Crosscut 291 mm from board 5 and turn it across the right end |
| Rear step B4 | One uncut board on top, over Y194–291 |
| Step extension B5b | A 97 × 97 mm piece from board 5, above the rear of B5a |
| Left crosspiece B5c | Another 291 mm from board 5, underneath, flush with the left end |
| Seam crosspiece B5d | The last 291 mm from board 5, underneath, centred on the X1000 seam |

1. Dry-fit the deck face down on a flat surface. Screw B5c into each of the
   three long boards. At B5d, fasten each long board on one side of the seam
   and the extension on the other, once per row. Use the 3 × 14 mm screws
   from below; test the pilot hole depth on an offcut first.
2. Print the [A4 drill templates](outputs/base/village-drill-templates-a4.pdf)
   at **actual size (100%)** and check both scale bars. Trim the front and
   rear strips, align the front strip with the front edge of the deck and
   the rear strip with the front lip of the rear step, and place each at the
   X mark printed on it.
3. Check screw positions, then drill the 48 **Ø12 mm** lead holes through
   every layer. Double rings mark holes that also pass through a crosspiece.
   Measure a JST-SM plug first: it must pass through the hole.

## 4. Build and test the base board

The circuit, part choices and board layout are in [PCB.md](electronics/PCB.md#base-board).
The [soldering guide](electronics/base_board/assembly.png) shows every step
on the board. Before you start, check the diode D1 with the meter's diode
setting: it must be the **two-lead** MBR1045 and conduct with red on A and
black on K, about 0.3–0.4 V.

Every part goes in from the side with the white silkscreen. Solder one pin,
check that the part sits flat, then solder the rest and trim the leads.
Lowest parts first:

1. Resistors. R1–R4 are 10 kΩ (brown-black-black-red-brown), R5–R8 are
   100 Ω (brown-black-black-black-brown). Check each with the meter first.
2. D2 (SA5.0A) and D3 (1N5819). The **band goes to the K** on the board.
3. C6 (100 nF), either way round.
4. U1 (SN74AHCT125N), **notch toward the U1 label**, on the square pad.
   Keep each joint to about 2 s.
5. The XIAO sockets J7 and J8: plug both female headers onto the XIAO, drop
   the whole thing in with **USB-C toward the USB-C label**, solder, then
   lift the XIAO off. J6 (clock module) is optional.
6. Chain fuses F2–F5 (MF-RHT200), either way round.
7. Push-in terminals J2–J5, **wire openings toward the board edge**.
8. Input terminal J1, **screw openings toward the left edge**.
9. Fuse holder F1, with plenty of heat. Push in the T5A fuse.
10. D1 (MBR1045) upright, **metal tab toward the top edge**, K on the K mark.
11. Electrolytics last: C1 (1000 µF) and C2–C5 (470 µF). **Long lead to +**.
    Check all five twice: a reversed one can burst.
12. Inspect the back for bridges and clean off the flux.

Test it before the XIAO goes in:

1. With nothing connected, J1 +5V to GND, and 5V to G on J2–J5, should rise
   above 100 Ω as the capacitors charge.
2. Wire the Delock inlet: about 6 cm of red wire on the **centre terminal**
   (+5 V) and green on a flat tab (ground), with heat-shrink.
3. Plug in the adapter and measure the inlet's wires: **+5.1 V** with red
   on red. A reversed supply blows F1.
4. Unplug, put **red into J1 +5V** (lower) and **green into GND** (upper),
   and plug in again. Expect 4.9–5.2 V from 5V to G on J2–J5 and about
   4.6–4.9 V on J8 pin 1. D1, F1 and U1 stay cold.
5. Unplug, seat the XIAO, and [flash the firmware](../firmware/README.md#set-up-and-upload)
   over USB with the adapter unplugged.

Fit it in the box: push the inlet's thread out through the hole in the left
wall and fit the lock washer and nut outside. Screw the board onto the four
standoffs. USB-C lines up with the rear window, and J2–J5 face the notches.

## 5. Solder the house boards

Every board and feed uses the same lead colours: **red to 5V, green to G,
yellow to D**. Plug one CAB-14575 pair together and check with the meter
that each colour passes straight through. A board wired differently shorts
5 V when it is plugged into its neighbour.
[Lead colours](electronics/wiring/WIRING.md#1-check-the-lead-colours)

Check every board first: three LEDs flat and centred, no bridges, and more
than 100 Ω from 5V to G on the IN pads. The front and right LEDs are turned
180°; that is correct.

For each board, about 10 minutes:

1. Write the house number in the **HOUSE** box.
2. Solder the **male** lead to **IN** (left side, seen from the top) and the
   **female** lead to **OUT** (right side). Strip 4 mm, tin, feed each wire
   up through the relief hole below its pad, bend it flat and solder it on
   top: red on 5V, green on G, yellow on D. Follow the pad labels: IN is
   5V, G, D and OUT is mirrored.
3. Keep the underside flat; the board lies on the wood.
4. Check: IN 5V to G above 100 Ω, and 5V and G connect from IN to OUT.

[Detailed steps](electronics/wiring/WIRING.md#2-solder-the-house-boards)

## 6. Make the feeds and test each chain

The village runs as four chains, each with its own fused terminal and data
line:

| Chain | Terminal | Houses in data order | Feed cut length |
| --- | --- | --- | ---: |
| A | J2 | 13 → 14 → 15 → 16 → 17 → 18 | 800 mm |
| B | J3 | 01 → 02 → 06 → 03 → 04 → 05 | 1000 mm |
| C | J4 | 07 → 19 → 20 → 21 → 22 → 23 → 24 | 350 mm |
| D | J5 | 08 → 09 → 10 → 11 → 12 | 500 mm |

1. Cut the 3-core cable to length and label both ends. Splice a **female**
   lead half onto the house end, stagger the joints and heat-shrink them.
   Push the box end into its terminal: **5V, G, D**.
2. Plug one chain's boards together on the table in data order, with the
   feed at the first board.
3. List only that chain in [village_config.h](../firmware/src/village_config.h),
   flash, and open the [test page](../firmware/README.md#test-page) at
   http://village.local/. **Identify** should light left, front and right
   in every house; Red, Green, Blue and Warm white check every channel.
4. Repeat for the other chains, then list all four.

If a chain lights only up to a house, the fault is at that house's OUT or
the next house's IN: resolder that joint, not the LEDs.

## 7. Install the village

Work one chain at a time, following the [chains plan](electronics/wiring/chains-plan.svg).
[Wiring guide](electronics/wiring/WIRING.md#4-lay-the-chains) ·
[Connections](electronics/wiring/connections.svg)

1. Stand the box on the shelf behind the middle of the base, 10 mm back
   from the rear edge with the board centred about 590 mm from the left end,
   and screw it down through its tabs.
2. Run each feed under the rear edge to its first house's IN hole and bring
   the plug up through the hole.
3. Seat each house: plug its IN onto the plug from the hole, push both leads
   down, lay the board flat in the pocket with **FRONT** to the front, and
   put the body and roof on.
4. Tape the free OUT plug of the last house in each chain: 18, 05, 24, 12.
5. Lay the paving tile loose in the public square, between houses 05 and 08.
6. Power up and check each chain on the test page. Then press **End test
   mode**: past days glow softly and today's house runs its animation.

To swap a board later, lift the house off, unplug its two leads under the
deck and pull them up through the holes.

**If something goes wrong.** A dark chain with a warm resettable fuse has a
short: unplug the adapter, wait a minute, and look at the last house you
touched. If the whole village goes dark, check F1 before fitting a spare T5A
fuse.

## 8. Fill the houses

Each house opens on one December day, at 07:00 Zurich time. The house
numbers are only on the boards, so use the
[date-to-house key](outputs/advent-dates.png) to put each gift in the right
house before December 1. House 23, the chapel, opens on Christmas Eve and
the finale starts at 22:00.

| Dec | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| House | 09 | 19 | 17 | 10 | 08 | 18 | 22 | 06 | 20 | 15 | 16 | 24 |

| Dec | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| House | 13 | 12 | 05 | 01 | 04 | 21 | 11 | 02 | 03 | 14 | 07 | 23 |

The calendar repeats every year: the finale glow lasts until December 1,
and the village starts again from House 09.
