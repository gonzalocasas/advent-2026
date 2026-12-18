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
- The square is about 149 × 194 mm. A printed 136.6 × 169 × 2 mm
  [paving tile](outputs/clusters/square-paving) covers its floor, with a planter
  in the middle for a model tree. Furniture, firs, figures, a market stall,
  and four lamps frame the open area. The picket fence wraps along both sides
  and the front, with a 149 mm opening at the square and the back open. Each
  side steps up 9 mm at the rear board. The modeled runs total about 1.51 m,
  with a provisional height of 22 mm. Dry-fit the purchased fence before cutting.
- Every day from December 1 through 24, the controller should reveal one
  house at **07:00 Europe/Zurich**. Earlier houses remain softly lit and
  the current house is brighter. House 09 opens December 1, House 19 opens
  December 2 and House 01 opens December 16. Start wiring with Centre-east.
- The grand finale starts at **22:00 CET on December 24** and runs until
  **00:00 on December 1** of the following year. The live 3D viewer follows
  this schedule. All houses glow warmly, with an occasional cranberry,
  gold and pine sweep across both rows.
- Coordinates, stable house IDs, `day_order`, filament IDs and part
  quantities live in the [cluster layout](outputs/clusters/layout.json).
  The model reserves at least **61.8 × 52.8 × 62 mm** for gifts and has
  **41 mm** minimum modeled overhead clearance after the lift and hand
  allowances. Actual wrapped gifts, rear reach and sightlines need testing.

## Fabrication

The houses have carved facades, side flutes and windows on three sides. The
side dividers are open. The front divider joins both outer walls for support. Six houses have a star
opening. The hollow roofs use a **6 mm collar with 0.35 mm clearance per side**.

The current [24 body STLs](outputs/house-bodies) fit the existing
[24 hollow roofs](outputs/house-roofs). Each house sits flush on the wood. A flat tray with rotated side LEDs nests
under its 6 mm raised floor. Three tray sizes cover all houses. The [tray guide](wiring/DECK.md)
lists the sizes and [exploded assembly](outputs/base/house-01-tray-exploded.png).
The user confirmed that the assembled House 01 prototype runs with all three
LEDs attached to the tray. Check the light with a wrapped gift in place before
batch printing.

House 01 has a **65 × 68 × 80 mm** body, **1.6 mm** walls and a **2 mm**
floor. The front pickup is **20 × 5 mm** and each side pickup is **8 × 10 mm**.
The [prototype record](outputs/prototype/prototype.json) lists the diffuser
sizes. Print the four street lamps as unlit decorations.

## Current electrical and base plan

The user placed orders for the **RS PRO 5 V / 8 A adapter and Delock 90174
inlet setup**. The design uses a **XIAO ESP32S3**, **72 SK6812 RGBW pixels**
and four separate fused cluster feeds. Each house has front, left and right
emitters. The
[electrical guide](ELECTRICAL.md) documents the schematic, power budget
and bench checks. The first house can use the existing three-pixel bench
setup. Either regulated 5 V source can feed the finished base through J0.
Fuse ratings and the optional single-supply XIAO feed need a bench check.
The [base routing plan](wiring/BASE.md) has the harness build sequence,
connector labels, cable lanes, route lengths and all 72 pickup coordinates.

Three full boards form the main deck. A 291 × 97 mm crosscut from board 5
extends it to 1097 mm. Board 4 and a 97 × 97 mm offcut form the rear step at
Y194–291. Cut two more **291 × 97 × 9 mm** pieces from board 5 and fasten them
under the deck with **3 × 14 mm wood screws**. One is flush with the left end
and one is centered under the right-hand extension seam. [Board assembly drawing](outputs/base/board-assembly.png) · [Cut and drill guide](wiring/DECK.md#cut-and-drill-the-village-base)

The trays nest inside the house walls above the wood. Use the two wire bores at each tray's IN and
OUT slots, with optional recessed fasteners. The [wire-hole coordinates](wiring/wire-holes.csv)
and [board diagrams](outputs/base/board-assembly.png) match the current layout.
Drill through all wood at each wire hole, including the rear step and
crosspieces where they overlap. The model allows 15 mm below the deck and
6 mm below each crosspiece. Check the assembled service bay and cable clearance
before fixing the base on the shelf.

House data runs **IN → left → front → right → OUT**. The user confirmed the
[three-pixel bench firmware](../firmware/README.md#house-01-three-pixel-test)
lights all three pixels. Current measurement at a steady brightness and the
daily reveal firmware are pending.

Pixel data uses D2/GPIO3, and the optional I²C clock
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
