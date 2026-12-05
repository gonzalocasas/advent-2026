# Current design and build state

The Nordic Advent Village is a reusable Christmas scene with 24 visibly
unnumbered houses on a black IKEA bookshelf. Each house contains a small gift,
often a figure or object that can be added to the scene. The mood is pale wood,
snowy ground and warm windows. See the [visual reference](reference_inspiration.png)
and the [current village at dusk](outputs/clusters/village-at-dusk.png).

## Layout and interaction

- On November 28 the user approved **1097 × 291 × 250 mm** (width × depth × clear height), using five purchased **1000 × 97 × 9 mm** boards.
  The absolute available depth is 400 mm.
- **Four quiet clusters**, with **11 houses in front and 13 behind**. The
  entrance to the public square occupies the former two central front-row
  sites. The rear street rises **9 mm** above a **24 mm** modeled main surface (9 mm board plus provisional 15 mm wiring space).
- The square is about 149 × 194 mm. Furniture, firs, figures, a market stall,
  and four lamps frame the open area. Three short picket-fence runs sit in
  the clusters. Their modeled height is 22 mm pending a measurement.
- Every day from December 1 through 24, the controller should reveal one
  house at **07:00 Europe/Zurich**. Earlier houses remain softly lit and
  the current house is brighter. The default recorded sequence shuffles
  within four-day blocks and avoids immediate cluster repeats.
- Coordinates, stable house IDs, `day_order`, filament IDs and part
  quantities live in the [cluster layout](outputs/clusters/layout.json).
  The model reserves at least **61.8 × 56.8 × 68 mm** for gifts and has
  **35 mm** minimum modeled overhead clearance after the lift and hand
  allowances. Actual wrapped gifts, rear reach and sightlines need testing.

## Fabrication

The houses have carved facades, side flutes and windows on three sides. The
side dividers are open and the front divider remains. Six houses have a star
opening. The hollow roofs use a **6 mm collar with 0.35 mm clearance per side**.

The current [24 body STLs](outputs/house-bodies) fit the existing
[24 hollow roofs](outputs/house-roofs). Each house rests on a 6 mm tray with
rotated side LEDs. Three tray sizes cover all houses. The [tray guide](wiring/DECK.md)
lists the sizes and [exploded assembly](outputs/base/house-01-tray-exploded.png).
The user started printing the final House 01 trial tray. Its soldered fit and
light with a gift in place still need a bench check.

House 01 has a **65 × 68 × 80 mm** body, **1.6 mm** walls and a **2 mm**
floor. The front pickup is **20 × 5 mm** and each side pickup is **3 × 8 mm**.
The [prototype record](outputs/prototype/prototype.json) lists the diffuser
sizes. Test one street lamp with the actual warm-white LED and translucent
diffuser before making the full set.

## Current electrical and base plan

The user placed orders for the **RS PRO 5 V / 8 A adapter and Delock 90174
inlet setup**. The design uses a **XIAO ESP32S3**, **72 SK6812 RGBW pixels**
and four separate fused cluster feeds. Each house has front, left and right
emitters. Four two-lead street lamps share a switched branch. The
[electrical guide](ELECTRICAL.md) documents the schematic, power budget
and bench checks. The [base routing plan](wiring/BASE.md) has connector
labels, cable lanes, route lengths and all 72 pickup coordinates.

Three full boards form the main deck; a 291 × 97 mm crosscut from board 5 extends it to 1097 mm. Board 4 and a 97 × 97 mm offcut form the rear terrace at Y194–291. The [board assembly drawing](outputs/base/board-assembly.png) shows cuts and seams. Printed removable joints remain a concept pending a fit test; Test their fit on an offcut.

The trays sit above the wood. Use the two wire bores at each tray's IN and
OUT slots, with optional recessed fasteners. The [wire-hole coordinates](wiring/wire-holes.csv)
and [board diagrams](outputs/base/board-assembly.png) match the current layout.
On the rear step, drill through both wood layers. The underside wiring allowance
is 15 mm provisionally. Check the assembled service bay before cutting.

House data runs **IN → left → front → right → OUT**. The user confirmed the
[three-pixel bench firmware](../firmware/README.md#house-01-three-pixel-test)
lights all three pixels. Current measurement at a steady brightness and the
daily reveal firmware are pending.

Pixel data uses D2/GPIO3, lamp PWM D3/GPIO4, and the optional I²C clock
module uses D4/GPIO5 (SDA) and D5/GPIO6 (SCL).

## Next physical checks

1. Check a current House 01 body and roof together with a wrapped gift.
2. Connect three cut pixels and the diffusers. Check window brightness,
   leakage and the longest intended controller-to-pixel cable.
3. Mock up a rear house at the 9 mm rise under the actual shelf, with a
   front house in place. Check reach, roof withdrawal and sightlines.
4. Fit the adapter plug to the Delock inlet before drilling, then mock up
   the base service bay and verify supply loading and fuse selection.

[Archive of earlier carriers, prototypes, plates and wiring](../_archive)
