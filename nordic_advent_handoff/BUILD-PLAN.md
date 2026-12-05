# Advent village checklist

- [x] Buy the five boards and order the power adapter and inlet.
- [x] Update the layout, 3D preview and wiring plan for the new base.
- [x] Test the controller with the blink program.
- [x] Replace the solid roof models with hollow roofs after the print trouble.
- [x] Roll out the nested tray, raised floor and 8 × 10 mm side openings across all 24 houses.
- [x] Run House 01 with all three LEDs attached to the tray.
- [ ] Check House 01 with a wrapped gift and confirm a rear roof lifts off under the shelf before printing the rest.
- [ ] Print the decorative street lamps and caps separately.
- [x] Assemble the wooden base, rear step and two screw-on crosspieces. [Board assembly](outputs/base/board-assembly.png)
- [x] Drill the wood wire holes. [A4 drill templates](outputs/base/village-drill-templates-a4.pdf) · [Cut and drill guide](wiring/DECK.md#cut-and-drill-the-village-base)
- [x] Light House 09 on the one-tray harness with the [village firmware](../firmware/README.md#village-firmware).
- [x] Wire House 09 → House 19 and check both animations in the December 2 preview on the [two-tray bench setup](ELECTRICAL.md#two-tray-village-bench-setup).
- [x] Verify all six colors with the RMT comparison and restore the scheduled [village firmware](../firmware/README.md#village-firmware) for the two trays.
- [ ] Lay and label the four power feeds and their front and rear rails. Cap the loose ends. [Service bay and rails schematic](wiring/service-bay-rails.svg)
- [ ] Build and bench-check the base harness with all 24 keyed sockets. [Base wiring checklist](wiring/BASE.md#build-the-base-before-making-the-trays)
- [ ] Wire and plug in the individual trays. Check cable clearance under the base and test the power supply.
- [ ] Verify the 07:00 Zurich reveal on the assembled village.
- [ ] Set up the village and fill the houses in Advent order for December 1.

## Print progress

Use individual STLs and arrange the plates in Bambu Studio. A batch stays
**started** until its usable prints are confirmed. Queued trays use 65 × 68 mm unless a different size is shown.

| Part | Confirmed usable | Started, result pending | Queued by reveal date |
| --- | --- | --- | --- |
| White Oak bodies | 01, 02, 03, 07, 08, 10, 15, 16, 18, 19, 20, 21, 22 |  | 24, 13, 12, 05, 04, 11, 14 |
| Beige bodies | 09, 17, 06 |  | 23 |
| Roofs | 01–10, 15–22, 24 | **13, 12, 11, 14, 23** |  |
| Trays | **11 × 65 × 68 mm**, including the tray in House 01, and **1 × 69 × 68 mm**. Both five-tray batches and both test prints are usable. | **2 × 68 × 68 mm** (04, 16) and **1 × 69 × 68 mm** (21) | 24, 13, 12, 05, 11, 02, 03, 14, 23 |

### Print next

**White Oak bodies.** [House 24](outputs/house-bodies/house-24-body-white-oak.stl) is next by Advent date.

**Centre-east.** Assemble 09 and 19 first, then 08 and 20. Add 07 and 21
to complete the cluster. House 21’s roof is done and its 69 × 68 mm tray is awaiting confirmation.

The full tray count is **20 × 65 × 68 mm**, **2 × 68 × 68 mm** (04, 16),
and **2 × 69 × 68 mm** (09, 21). [Tray STLs](outputs/base/trays) · [Body STLs](outputs/house-bodies) · [Roof STLs](outputs/house-roofs)

Use the flat tray STLs for new prints. The printed trays with corner stops
fit the same houses and count toward the totals.

## December reveal order

Dates follow the [current village layout](outputs/clusters/layout.json). **X** means printed. Standard trays are allocated to Centre-east first, then to the earliest remaining dates. House 01 keeps its installed tray.

| Cluster | House | December day | Tray size (mm) | Body color | Roof color | Body | Roof | Tray |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| West | 01 | Dec 16 | 65 × 68 | White Oak | Ivory White | X | X | X |
| West | 02 | Dec 20 | 65 × 68 | White Oak | Ivory White | X | X |  |
| West | 06 | Dec 8 | 65 × 68 | Beige | Ivory White | X | X | X |
| West | 13 | Dec 13 | 65 × 68 | White Oak | Ivory White |  |  |  |
| West | 14 | Dec 22 | 65 × 68 | White Oak | Ivory White |  |  |  |
| West | 15 | Dec 10 | 65 × 68 | White Oak | Ivory White | X | X | X |
| Centre-west | 03 | Dec 21 | 65 × 68 | White Oak | Ivory White | X | X |  |
| Centre-west | 04 | Dec 17 | 68 × 68 | White Oak | Ivory White |  | X |  |
| Centre-west | 05 | Dec 15 | 65 × 68 | White Oak | Ivory White |  | X |  |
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
| East | 11 | Dec 19 | 65 × 68 | White Oak | Ivory White |  |  |  |
| East | 12 | Dec 14 | 65 × 68 | White Oak | Ivory White |  |  |  |
| East | 22 | Dec 7 | 65 × 68 | White Oak | Ivory White | X | X | X |
| East | 23 | Dec 24 | 65 × 68 | Beige | Ivory White |  |  |  |
| East | 24 | Dec 12 | 65 × 68 | White Oak | Ivory White |  | X |  |

## House 01 bench test

1. [x] Assemble and power the three-pixel bench circuit. [Bench wiring diagram](wiring/bench-wiring.svg) · [Wiring and supply notes](ELECTRICAL.md#controller-and-buffer)
2. [x] Upload the House 01 test firmware and confirm all three pixels light up automatically. [Test firmware instructions](../firmware/README.md#house-01-three-pixel-test)
3. [x] Mount all three pixels on the tray and run the assembled House 01 prototype. [House 01 assembly steps](wiring/DECK.md#house-01-first)
4. [ ] Check the windows with the diffusers and gift in place, and measure current at steady brightness before scaling up. [Bench checks](ELECTRICAL.md#power-budget-and-bench-test)
