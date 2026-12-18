# Advent village checklist

- [x] Buy the five boards and order the power adapter and inlet.
- [x] Update the layout, 3D preview and wiring plan for the new base.
- [x] Test the controller with the blink program.
- [x] Replace the solid roof models with hollow roofs after the print trouble.
- [x] Roll out the nested tray, raised floor and 8 × 10 mm side openings across all 24 houses.
- [x] Run House 01 with all three LEDs attached to the tray.
- [x] Check House 01 with a wrapped gift and confirm a rear roof lifts off under the shelf before printing the rest.
- [ ] ~~Print the decorative street lamps and caps separately.~~ Skipped.
- [x] Print the public square paving tile. The market stall is skipped. [Square prints](#v2-and-public-square-prints)
- [ ] Reprint the v2 house bodies and print the House 23 chapel and base board box. [v2 prints](#v2-and-public-square-prints)
- [x] Assemble the wooden base, rear step and two screw-on crosspieces. [Board assembly](outputs/base/board-assembly.png)
- [x] Drill the wood wire holes. [A4 drill templates](outputs/base/village-drill-templates-a4.pdf) · [Cut and drill guide](wiring/DECK.md#cut-and-drill-the-village-base)
- [x] Light House 09 on the one-tray harness with the [village firmware](../firmware/README.md#village-firmware).
- [x] Wire House 09 → House 19 and check both animations in the December 2 preview on the [two-tray bench setup](ELECTRICAL.md#two-tray-village-bench-setup).
- [x] Verify all six colors with the RMT comparison and restore the scheduled [village firmware](../firmware/README.md#village-firmware) for the two trays.
- [ ] Check the boards, build and test the base board, and make the four feeds. [Day 1](#day-1-check-everything-and-build-the-base-board)
- [ ] Solder the leads onto the 24 house boards and test each chain on the bench. [Day 2](#day-2-solder-and-bench-test-the-house-boards)
- [ ] Move the village over to the v2 boards one chain at a time. [Day 3](#day-3-move-the-village-over)
- [ ] Verify the 07:00 Zurich reveal on the assembled village.
- [ ] Set up the village and fill the houses in Advent order for December 1.

## Print progress

Use individual STLs and arrange the plates in Bambu Studio. A batch stays
**started** until its usable prints are confirmed.

| Part | Confirmed usable | Started, result pending | Queued by reveal date |
| --- | --- | --- | --- |
| White Oak bodies | 01, 02, 03, 07, 08, 10, 15, ~~16~~, 18, 19, 20, ~~21~~, 22, 16 (v2), 24, 13, 12, 05 |  | 04 (v2), 21 (v2), 11, 14 |
| Beige bodies | ~~09~~, 17, 06, 23 (v2) |  | 09 (v2) |
| Roofs | 01–22, ~~23~~, 24, 23 (v2) |  |  |
| Chapel tower, gold or ivory | 23 (v2) |  |  |
| Square paving tile, Ivory White | tile |  |  |
| Base board box | ~~box, lid~~ |  | box, lid with the inlet pocket |
| ~~Trays~~ | ~~11 × 65 × 68 mm and 1 × 69 × 68 mm~~ | ~~2 × 68 × 68 mm (04, 16) and 1 × 69 × 68 mm (21)~~ | None. The v2 house boards replace the trays. |

### Print next

**White Oak bodies.** [House 04 (v2)](v2/prints/house-bodies/house-04-body-white-oak-pcb.stl) is next by Advent date (December 17).

**Centre-east.** Assemble 09 and 19 first, then 08 and 20. Add 07 and 21
to complete the cluster. [Body STLs](outputs/house-bodies) · [Roof STLs](outputs/house-roofs)

No more trays are needed. The v2 house boards replace them, and the printed
trays keep running until each house gets its board.

### v2 and public square prints

The v2 house boards need new bodies for the four wider houses, and House 23
becomes the finale chapel. Bodies already printed from the old files for 09, 16 and 21 must be reprinted.
04 and 23 are not printed yet, so print them straight from the new files.
Roofs stay the same except on House 23. [v2 house changes](v2/PCB.md#changes-to-the-houses)

- [ ] [House 04 body (v2)](v2/prints/house-bodies/house-04-body-white-oak-pcb.stl), White Oak. Not printed yet.
- [ ] [House 09 body (v2)](v2/prints/house-bodies/house-09-body-beige-pcb.stl), Beige. Reprint.
- [x] [House 16 body (v2)](v2/prints/house-bodies/house-16-body-white-oak-pcb.stl), White Oak. Reprint.
- [ ] [House 21 body (v2)](v2/prints/house-bodies/house-21-body-white-oak-pcb.stl), White Oak. Reprint.
- [x] House 23 chapel: [body](v2/prints/finale/house-23-body-beige.stl) in Beige,
  [roof](v2/prints/finale/house-23-roof.stl) in Ivory White and
  [lantern tower and spire](v2/prints/finale/house-23-spire.stl) in gold or ivory.
  The House 23 roof already printed from the old file does not fit the chapel.
  [House 23](v2/PCB.md#house-23-the-december-24-house)
- [ ] [Base board box](v2/prints/base-box/base-board-box.stl) and [lid](v2/prints/base-box/base-board-lid.stl). Reprint both:
  the box is now 147 mm wide, with a pocket on the left for the Delock inlet, which screws through the left wall.
  The first print only had a hole for wires. [Base board box](v2/PCB.md#base-board-box)
- [x] [Square paving tile](outputs/clusters/square-paving/paving.stl), Matte Ivory White,
  136.6 × 169 × 2 mm. Print it flat with no supports. It fits an A1 mini plate.
  A 16 mm planter box in the middle stands 7 mm above the pavers. Its hole
  tapers from Ø6 mm at the top to Ø4.8 mm, 8 mm deep, so a model tree's trunk
  wedges in. Test-fit the trunk before gluing.
  Lay it loose on the deck between houses 05 and 08. Its back edge stops 4 mm
  short of the rear step and its front edge sits 21 mm back from the front of
  the base. The stall, the two square lamps, both firs, the bench, the snowman
  and the two figures stand on it.
- ~~[Market stall](outputs/clusters/market-stall): body in Wood Ochre Yellow,
  roof in Matte Ivory White.~~ Skipped.
- ~~[Street lamps](outputs/prototype/led-street-lamp), four sets: post and
  cage in Beige, cap in Matte Ivory White, and a light or translucent diffuser.
  Two stand on the square and two on the rear lane.~~ Skipped.

The stall, lamps, firs, figures, benches and snowman stay in the viewer only.

## December reveal order

Dates follow the [current village layout](outputs/clusters/layout.json). **X** means printed. The Tray column records the v1 trays already printed. Every house gets the same v2 house board instead.

| Cluster | House | December day | Tray size (mm) | Body color | Roof color | Body | Roof | Tray |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| West | 01 | Dec 16 | 65 × 68 | White Oak | Ivory White | X | X | X |
| West | 02 | Dec 20 | 65 × 68 | White Oak | Ivory White | X | X |  |
| West | 06 | Dec 8 | 65 × 68 | Beige | Ivory White | X | X | X |
| West | 13 | Dec 13 | 65 × 68 | White Oak | Ivory White | X | X |  |
| West | 14 | Dec 22 | 65 × 68 | White Oak | Ivory White |  | X |  |
| West | 15 | Dec 10 | 65 × 68 | White Oak | Ivory White | X | X | X |
| Centre-west | 03 | Dec 21 | 65 × 68 | White Oak | Ivory White | X | X |  |
| Centre-west | 04 | Dec 17 | 68 × 68 | White Oak | Ivory White |  | X |  |
| Centre-west | 05 | Dec 15 | 65 × 68 | White Oak | Ivory White | X | X |  |
| Centre-west | 16 | Dec 11 | 68 × 68 | White Oak | Ivory White | X | X |  |
| Centre-west | 17 | Dec 3 | 65 × 68 | Beige | Ivory White | X | X | X |
| Centre-west | 18 | Dec 6 | 65 × 68 | White Oak | Ivory White | X | X | X |
| Centre-east | 07 | Dec 23 | 65 × 68 | White Oak | Ivory White | X | X | X |
| Centre-east | 08 | Dec 5 | 65 × 68 | White Oak | Ivory White | X | X | X |
| Centre-east | 09 | Dec 1 | 69 × 68 | Beige | Ivory White | X | X | X |
| Centre-east | 19 | Dec 2 | 65 × 68 | White Oak | Ivory White | X | X | X |
| Centre-east | 20 | Dec 9 | 65 × 68 | White Oak | Ivory White | X | X | X |
| Centre-east | 21 | Dec 18 | 69 × 68 | White Oak | Ivory White | X | X |  |
| East | 10 | Dec 4 | 65 × 68 | White Oak | Ivory White | X | X | X |
| East | 11 | Dec 19 | 65 × 68 | White Oak | Ivory White |  | X |  |
| East | 12 | Dec 14 | 65 × 68 | White Oak | Ivory White | X | X |  |
| East | 22 | Dec 7 | 65 × 68 | White Oak | Ivory White | X | X | X |
| East | 23 | Dec 24 | 65 × 68 | Beige | Ivory White | X | X |  |
| East | 24 | Dec 12 | 65 × 68 | White Oak | Ivory White | X | X |  |

## v2 board assembly

The JLCPCB boards should arrive on December 16. This plan spreads the work
over three evenings, so each changeover is tested before the 07:00 reveal.
The circuit is in [PCB.md](v2/PCB.md). Cable lengths and drawings are in the
[wiring guide](v2/wiring/WIRING.md).

### Before the boards arrive

- [x] Lay out the tools:
  - a soldering iron at about 330 °C (360 °C for the ground pads), with a fine chisel tip
  - 0.5–0.8 mm solder and a flux pen
  - a multimeter with continuity and diode test
  - flush cutters and a wire stripper
  - heat-shrink and a heat gun or lighter
  - helping hands or a board vice
  - masking tape and a marker
- [x] Check the Mouser parts against the
  [parts list](v2/base_board/fab/base_board_parts.csv). The diode D1 must be
  the **two-lead** MBR1045, not MBR1045CT. Test it with the meter's diode
  setting: it conducts with red on A and black on K, about 0.3–0.4 V.
- [x] Check that `village_wifi.local.h` exists and that
  `pio run -e village` builds. [Village firmware](../firmware/README.md#village-firmware)
- [ ] [Map the lead colours](v2/wiring/WIRING.md#1-map-the-lead-colours) on one
  CAB-14575 pair. Fill in the table in
  [ORDER.md](v2/order/ORDER.md#4-plug-in-leads-in-the-mouser-order) and keep a
  copy on the bench. Every board and feed uses the same mapping.
- [ ] Measure a JST-SM plug and choose the drill size for the deck holes (about Ø12 mm).

### Day 1: check everything and build the base board

**Check the boards.**

- [ ] Count 30 house boards and 5 bare base boards.
- [ ] On every house board, check the three LEDs under a lamp or loupe. They should be flat and centred, with no solder bridges.
  The FRONT LED and the right LED are turned 180°. This is correct.
- [x] On every house board, measure from 5V to G on the IN pads. It should rise above 100 Ω after a second. Near 0 Ω means a short, so put that board aside.

**Solder the base board, lowest parts first.** [Soldering guide](v2/base_board/assembly.png) shows every step on the board. Every part goes in from the
side with the white silkscreen. Solder one pin, check that the part sits flat,
then solder the other pins and trim the leads.

1. [x] Solder the resistors. R1–R4 are 10 kΩ, brown-black-black-red-brown. R5–R8 are 100 Ω, brown-black-black-black-brown (1 % parts, five bands). The 100 Ω ones sit above the chain fuses.
   Check each value with the meter before soldering; the colour bands are easy to misread.
2. [x] Solder D2 (SA5.0A) and D3 (1N5819). The **band goes to the K** marked on the board.
3. [x] Solder C6 (100 nF). It has no polarity.
4. [x] Solder U1 (SN74AHCT125N) with its **notch or dot toward the U1 label**, on the square pad. Bend the pins slightly inward to fit.
   Keep each joint to about 2 s and let the chip cool between rows.
5. [x] Solder the XIAO sockets J7 and J8. Plug both 1×7 female headers onto the XIAO's male pins and drop the whole thing in, with **USB-C toward the USB-C label** at the board edge.
   Solder the end pins of each socket, check that they sit flat, then solder the rest.
   Lift the XIAO off. J6 (clock) is optional, so leave it out unless you have the module.
6. [x] Solder the chain fuses F2–F5 (MF-RHT200). They have no polarity.
7. [x] Solder the push-in terminals J2–J5 with the **wire openings toward the board edge**, under the A–D letters. Let them cool before using the release buttons.
8. [x] Solder the input terminal J1 with the **screw openings toward the left edge**. +5V is the lower pin and GND the upper one.
9. [x] Solder the fuse holder F1. Use plenty of heat, because these pins feed a wide copper area. Push in the T5A fuse.
10. [x] Solder D1 (MBR1045), standing upright with the **metal tab toward the top edge**, along the thick silkscreen line. The K pin goes on the K mark.
11. [x] Solder the electrolytic capacitors last: C1 (1000 µF) and C2–C5 (470 µF). The **long lead goes to +**, and the stripe on the side faces away from the + mark.
    A reversed electrolytic can burst when powered, so check all five twice.
12. [x] Look over the back with a light for bridges and dull joints. Remove flux residue with isopropyl alcohol.

**Test the base board without the XIAO.**

- [x] With nothing plugged in, measure from J1 +5V to GND. It should rise above 100 Ω as C1 charges. Then measure 5V to G on J2–J5 the same way.
- [x] Wire the Delock inlet. The **centre terminal** at the back is +5V and both flat tabs are ground.
  Solder about 6 cm of wire to each, taken from a spare lead half (20 AWG stranded): **red on the centre terminal, green on one tab**, with heat-shrink over both joints.
- [x] Before connecting J1, plug in the adapter and **measure the inlet polarity** in DC volts: red probe on the red wire, black probe on the green wire, about +5.1 V. A reversed supply makes D1 short it and blow F1.
- [x] Unplug the adapter. Strip 6–7 mm, then put **red into J1 +5V** (lower) and **green into GND** (upper), tighten, and plug in again. You should read **4.9–5.2 V** from 5V to G at each of J2–J5, about 0 V from D to G, and about 4.6–4.9 V on J8 pin 1 (XIAO 5V, after D3).
  D1, F1 and U1 should stay cold.
- [x] Unplug the adapter. Seat the XIAO in its sockets with USB-C at the board edge.
  Flash the village firmware over USB with the adapter unplugged, then plug the adapter back in.
  D3 makes it safe to leave USB plugged in alongside the adapter.

**Fit the board in the box.**

- [ ] Push the inlet's thread out through the Ø8.4 mm hole in the left wall from inside. Fit the lock washer and nut outside and tighten.
  The inlet stays wired to J1, so the board follows it in.
- [ ] Screw the board onto the four standoffs (M3 × 8 self-tapping). The XIAO's USB-C should line up with the rear window, and J2–J5 face the four notches.

**Make the four feeds.**

- [ ] Cut them to length and splice them as in [Make the four feeds](v2/wiring/WIRING.md#3-make-the-four-feeds): A 800, B 1000, C 350, D 500 mm.
  The female plug goes at the house end. Label both ends.
- [ ] Push each feed into its terminal: **5V, G, D**. Check continuity from each terminal pin to the matching plug pin, and that no two plug pins connect.

**Test one house board.** Done: House 13 lights on feed A. Solder the leads onto the board for **House 13**, as in step 1 of Day 2.
Plug it into feed A. Flash the firmware with chain A listed as `{13}` and the other chains as `{}`.
On the [test page](../firmware/README.md#test-page), **Identify** should light left, front and right in that order.
Red, Green, Blue and Warm white should each light all three pixels.
This proves the lead mapping before the other 23 boards are soldered.

### Day 2: solder and bench test the house boards

Solder chain by chain, in data order. Each finished chain gets tested on the
table before it goes under the deck. Expect about 10 minutes per board.

| Chain | Houses in data order | Feed | Last house, OUT taped |
| --- | --- | --- | --- |
| A | 13 → 14 → 15 → 16 → 17 → 18 | 800 mm | 18 |
| B | 01 → 02 → 06 → 03 → 04 → 05 | 1000 mm | 05 |
| C | 07 → 19 → 20 → 21 → 22 → 23 | 350 mm | 23 |
| D | 08 → 09 → 10 → 11 → 12 → 24 | 500 mm | 24 |

For each board:

1. [ ] Write the house number in the HOUSE box first, so boards cannot get mixed up.
2. [ ] Solder the **male** lead to **IN** (left side, seen from the top) and the
   **female** lead to **OUT** (right side). Strip 4 mm, tin, feed each wire up
   through the relief hole below its pad, bend it flat onto the pad and solder
   it on top. The pad order is **5V, G, D** at IN and **D, G, 5V** at OUT,
   mirrored. Follow the labels, not the wire positions.
3. [ ] Keep the underside flat: no wire or solder may stand proud below the
   board, because it lies on the wood.
4. [ ] Check with the meter: IN 5V to G is above 100 Ω, and 5V and G connect from IN to OUT.

After each chain, plug its six boards together on the table in data order, with
the feed at the first board. List only that chain in `village_config.h`, flash,
and check every house with **Identify** and the four colours. Then add the
next chain to the list.

If a chain lights only up to a house, the fault is at that house's OUT or the
next house's IN. Resolder that joint, not the LEDs.

### Day 3: move the village over

Work one chain at a time. Do it in the evening, so a chain that goes wrong can
be fixed before 07:00.

1. [ ] Unplug the adapter and the v1 harness. Store the trays rather than
   discarding them, until all four chains have run a full day.
2. [ ] Enlarge the deck holes for the chain to about Ø12 mm, using the old
   holes as pilots. [Lay the chains](v2/wiring/WIRING.md#4-lay-the-chains) ·
   [chains plan](v2/wiring/chains-plan.svg)
3. [ ] Run the feed from the box under the rear edge to the first house's IN hole.
4. [ ] Seat each house in turn: plug its IN onto the plug that comes up through
   the hole, push both leads down, set the board flat in the pocket with the
   FRONT label to the front, and put the body on.
5. [ ] For House 12 → 24 (268 mm), plug a spare lead pair in between.
6. [ ] Tape the last house's free OUT plug.
7. [ ] Power up, check the chain on the test page, then do the next one.
8. [ ] With all four chains listed, set **Live calendar** and check that the
   days so far show as soft embers and today's house runs its animation.

**Houses without a final body.** The chain must be complete, so every board goes in even if its body is not printed yet.
- For houses 04, 11 and 14, the board lies bare until the body arrives.
- Houses 09 and 21 can keep their old bodies over the board for now. The board will sit loose, and the side LEDs miss the openings by 2 mm, until the v2 bodies are printed.

**If something goes wrong.** A dark chain with a warm resettable fuse has a short. Unplug the adapter, wait a minute, and look for it at the last house you added.
If the whole box goes dark, check F1 with the meter before fitting a spare T5A fuse.

## House 01 bench test

1. [x] Assemble and power the three-pixel bench circuit. [Bench wiring diagram](wiring/bench-wiring.svg) · [Wiring and supply notes](ELECTRICAL.md#controller-and-buffer)
2. [x] Upload the House 01 test firmware and confirm all three pixels light up automatically. [Test firmware instructions](../firmware/README.md#house-01-three-pixel-test)
3. [x] Mount all three pixels on the tray and run the assembled House 01 prototype. [House 01 assembly steps](wiring/DECK.md#house-01-first)
4. [ ] Check the windows with the diffusers and gift in place, and measure current at steady brightness before scaling up. [Bench checks](ELECTRICAL.md#power-budget-and-bench-test)
