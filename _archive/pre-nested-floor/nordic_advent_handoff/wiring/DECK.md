# Wood base and above-deck LED trays

The base is **1097 × 291 mm** with a **9 mm rear step** at Y194. All houses
sit on **6 mm trays above the wood**. Each house lifts off its tray so the
LEDs and wiring stay in place. The two small wire bores per tray are the
only LED-related holes in the wood, unless you choose to screw the trays down.

## House 01 first

1. Pair the [65 mm tray](../outputs/base/trays/tray-65x68.stl) with the
   [revised House 01 body](../outputs/house-bodies/house-01-body.stl) and
   [existing roof](../outputs/house-roofs/house-01-roof.stl).
2. Wire **IN → left → front → right → OUT**. Point the left LED arrow to
   the front, the front LED arrow to the right and the right LED arrow
   toward the back. Use short insulated leads at the pads and copper tape
   for flat runs if desired. Keep tape and screw heads clear of each other.
   Check for a short between 5 V and GND before switching on.
3. Put the house on the tray and check lift-off, wire and solder clearance,
   and window brightness with a gift in place. The side LEDs shine through
   straight floor openings into the open interior.
4. Use the tray to mark the wire bores on scrap wood or print its
   [full-size template](../outputs/base/trays/tray-65x68-wood-template.svg).
   Print at 100% and check the 50 mm scale line. The two nominal Ø5 mm bores
   sit below the left IN and right OUT slots. Check actual wire bundle fit
   before drilling. The countersunk Ø3.2 mm screw holes are optional.

[Exploded assembly and orientation](../outputs/base/house-01-tray-exploded.png)

## Nested House 01 trial

The separate [trial files](../outputs/base/house-01-nested-trial) raise the
floor inside the original-height body by 6 mm. The body walls reach the wood;
the tray and four support pads fit underneath with 0.35 mm nominal clearance
on each side. Use the two trial STLs as a pair with the existing House 01 roof.
The wire holes and data order are the same as the current tray, so the 65 mm
wood drill template still applies.

Print the trial body upright with removable supports under the raised floor.
In Preview, check that support reaches the inside of the underside pocket.
Once clean, try the fit with the soldered LEDs and a wrapped gift before
switching the rest of the village to this design.

## Match the trays

| House footprint | Houses | Print and drill |
| --- | --- | --- |
| 65 × 68 mm | All except 04, 09, 16, 21 (20 total) | [Tray](../outputs/base/trays/tray-65x68.stl) · [Template](../outputs/base/trays/tray-65x68-wood-template.svg) |
| 68 × 68 mm | 04, 16 | [Tray](../outputs/base/trays/tray-68x68.stl) · [Template](../outputs/base/trays/tray-68x68-wood-template.svg) |
| 69 × 68 mm | 09, 21 | [Tray](../outputs/base/trays/tray-69x68.stl) · [Template](../outputs/base/trays/tray-69x68-wood-template.svg) |

Each tray extends 2.5 mm forward to support the front LED tape.

## Cut and drill the village base

| Part | Cut and placement |
| --- | --- |
| Main deck B1–B3 | Three uncut 1000 × 97 × 9 mm boards side by side |
| End extension B5a | Crosscut 291 mm from board 5 and turn it across the right end |
| Rear terrace B4 | One uncut 1000 × 97 × 9 mm board over Y194–291 |
| Terrace extension B5b | Cut a 97 × 97 × 9 mm piece from board 5 and place it above the rear of B5a |

Allow for saw kerf. The modeled wiring allowance is 15 mm beneath the wood.
The main and rear wood surfaces sit at Z24 and Z33. House bottoms sit at
Z30 and Z39. That leaves **35 mm of modeled overhead clearance** after the
roof-lift and hand allowances. Measure the actual service bay before sizing
supports. Support both sides of seams. Removable board joints still need a
prototype. Rear wire bores pass through **both** layers.

[Board assembly drawing](../outputs/base/board-assembly.png) · [Wire-hole coordinates for all houses](wire-holes.csv) · [Harness routes](BASE.md)
