# Wood base and nested LED trays

The base is **1097 × 291 mm** with a **9 mm rear step** at Y194. Each house wall rests on the wood and its floor is raised 6 mm internally.
The matching flat tray nests underneath, located by the outer walls of the
house. Each house lifts off so the LEDs and
wiring stay in place. The two small wire bores per tray are the
only LED-related holes in the wood, unless you choose to screw the trays down.

## House 01 first

1. Pair the [65 mm tray](../outputs/base/trays/tray-65x68.stl) with the
   [revised House 01 body](../outputs/house-bodies/house-01-body-white-oak.stl) and
   [existing roof](../outputs/house-roofs/house-01-roof.stl).
2. Wire **IN → left → front → right → OUT**. Point the left LED arrow to
   the front, the front LED arrow to the right and the right LED arrow
   toward the back. Use short insulated leads at the pads and copper tape
   for flat runs if desired. Keep tape and screw heads clear of each other.
   Check for a short between 5 V and GND before switching on.
3. Print the body upright with **build-plate-only supports** under the raised
   floor. In the sliced preview, check that support reaches the ceiling of
   the underside pocket. Remove the supports before fitting the tray.
4. Lift the body on and off and check solder clearance, window brightness
   and fit with a gift in place. The two **8 × 10 mm** side openings shine
   into the open interior.
5. Use the tray to mark the wire bores on scrap wood or print its
   [full-size template](../outputs/base/trays/tray-65x68-wood-template.svg).
   Print at 100% and check the 50 mm scale line. The two nominal Ø5 mm bores
   sit below the left IN and right OUT slots. Check actual wire bundle fit
   before drilling. The countersunk Ø3.2 mm screw holes are optional.

[Exploded assembly and orientation](../outputs/base/house-01-tray-exploded.png)

[Section through the raised floor and nested tray](../outputs/base/house-01-tray-section.png)

## Match the trays

| House footprint | Houses | Print and drill |
| --- | --- | --- |
| 65 × 68 mm | All except 04, 09, 16, 21 (20 total) | [Tray](../outputs/base/trays/tray-65x68.stl) · [Template](../outputs/base/trays/tray-65x68-wood-template.svg) |
| 68 × 68 mm | 04, 16 | [Tray](../outputs/base/trays/tray-68x68.stl) · [Template](../outputs/base/trays/tray-68x68-wood-template.svg) |
| 69 × 68 mm | 09, 21 | [Tray](../outputs/base/trays/tray-69x68.stl) · [Template](../outputs/base/trays/tray-69x68-wood-template.svg) |

The names use the house footprint. Each tray measures 3.9 mm less in width
and depth than the body and leaves 0.35 mm of nominal clearance per side
inside the walls. The flat plate is 2.4 mm thick and the LED guides rise
1 mm above it. Earlier trays with corner stops use the same footprint,
wire slots and drill template, so you can keep using the ones you've printed.

## Cut and drill the village base

| Part | Cut and placement |
| --- | --- |
| Main deck B1–B3 | Three uncut 1000 × 97 × 9 mm boards side by side |
| End extension B5a | Crosscut 291 mm from board 5 and turn it across the right end |
| Rear terrace B4 | One uncut 1000 × 97 × 9 mm board over Y194–291 |
| Terrace extension B5b | Cut a 97 × 97 × 9 mm piece from board 5 and place it above the rear of B5a |
| Left crosspiece B5c | Crosscut another 291 mm from board 5 and fit it underneath, flush at X0–97 |
| Seam crosspiece B5d | Crosscut the last 291 mm length from board 5 and center it below the extension seam at X1000. It spans X951.5–1048.5 |

Board 5 uses **970 mm** before saw kerf. Dry-fit the deck face down on a flat
surface. Screw B5c into each of the three long boards. At B5d, fasten each long
board on one side of the seam and the extension on the other side, once per row.
Use **3 × 14 mm wood screws** from underneath and test the pilot hole and screw
depth on an offcut first. If screwing on the rear step from below, place those
screws away from the underside crosspieces.

Mark the tray wire holes before placing screws. Drill through every layer at
each marked hole. Over a crosspiece that means **two layers at the front**
and **three at the rear**. The assembly drawing highlights the affected holes.

Use the [four-sheet A4 drill template](../outputs/base/village-drill-templates-a4.pdf)
to mark all 48 bores on the assembled base. Print landscape at **actual size
(100%)** and measure the 50 mm and 25 mm scale bars. Trim the front and rear
strips separately at their dashed lines. Align the front strip to the front
edge of the main deck and the rear strip to the front lip of the raised board.
Use the printed X tick to place each strip at its distance from the left end.
Double rings mark bores through a crosspiece. Check screw positions first.

The modeled clearance beneath the deck is **15 mm**, reduced to **6 mm** beneath
each crosspiece. Use spacers or supports so the crosspieces sit clear of the
shelf wherever wires pass below. Check bundle thickness in the dry fit. The main
and rear surfaces remain at Z24 and Z33, with the floor undersides at Z30 and Z39.
The model leaves **41 mm of overhead clearance** after the roof-lift and hand
allowances.

[Board assembly drawing](../outputs/base/board-assembly.png) · [Wire-hole coordinates for all houses](wire-holes.csv) · [Harness routes](BASE.md)
