# Plywood deck and House 01 test station

The base is a plywood deck on wood battens, with printed LED carriers,
cable clips and a removable electronics tray. Start with one front station
before cutting the full deck or printing the remaining mounts.

## Build the sample

| Item | First sample |
| --- | --- |
| Plywood coupon | 100 × 100 × 6 mm birch plywood |
| LED carrier | [78 × 56 × 6 mm STL](../outputs/base/house-01-led-carrier.stl), flat side on the print bed |
| Drill pattern | [Full-scale House 01 template](../outputs/base/house-01-drill-template.svg) |
| Mounting | Two Ø3.2 mm carrier clearance holes for nominal 3 mm screws |
| House | [Current House 01 body](../outputs/prototype/body.stl) and [matching roof](../outputs/prototype/roof-gable-end-down.stl) |

1. Print the template at 100% and measure the 50 mm reference line. Use the
   house outline to preview placement. Drill one 5 mm front opening and two
   4 mm side openings through the coupon. From the centre of the house,
   the hole offsets are (0, −28.9), (−29.1, −6.8) and (+29.1, −6.8) mm.
   X runs to the right and Y runs towards the back.
2. Print one carrier in Basic PLA Beige. The two tall screw bosses face up
   against the plywood, with the single front pixel seat towards the front
   of the shelf. Centre the tray left to right under the coupon and place its
   front edge 13 mm in from the coupon's front edge. Sight the hole centres
   from above to check alignment. Mark pilot positions from the underside
   through the carrier. Limit the screw-tip penetration into the coupon
   to 4–5 mm and use a drill depth stop for the pilot holes.
3. Check the widths and cut marks on the actual SK6812 tape. The open-ended
   12.6 mm seats accept nominal 12 mm tape, with the strip length running left
   to right. Cut one pixel per opening and centre the emitter under the hole.
   Secure each piece with removable electrically insulating tape clear of the
   emitter. The carrier leaves 3.4 mm from the tape seat to the plywood
   underside. Check the actual package and solder-joint height. Use a thin
   insulating shim under the PCB if the emitter sits too far below the deck.
4. Follow the [one-house wiring drawing](bench-wiring.svg) and
   [bench procedure](../ELECTRICAL.md#power-budget-and-bench-test).
   Test front, left and right separately, then together with the diffusers
   and a gift installed. Check for light leaking at floor level. Keep the
   seat clear of snow material and consider a thin opaque gasket around the
   pickups if there's a visible halo. Confirm the house can lift free and
   the carrier can be removed from below without disturbing adjacent wiring.

## Full deck starting dimensions

| Part | Proposed size or placement |
| --- | --- |
| Main deck | 1100 × 320 × 6 mm birch plywood, trimmed to the actual shelf fit |
| Timber supports | Battens or blocks supporting the deck with about 15 mm clear underneath. Mark the cable lanes and carrier positions first. Provide clearance at every crossing. |
| Raised rear street | Separate, screw-removable 6 mm plywood skin on 12 mm spacers, with its top 18 mm above the main deck. Model break line is around Y195 mm. Fit the shallow scenic slope in front. |
| Electronics tray | Reserve the current 137 × 70 mm service-bay footprint under the square. Make the carrier removable from below and size its standoffs and cable exits to the actual components. |
| Delock inlet | Mock up at X593 mm on the rear edge. Verify plug insertion and cable bend with the deck in the shelf before drilling. |

The 6 mm deck and 15 mm allowance make a **21 mm front deck height** as a
starting point. That's 9 mm taller than the CAD's 12 mm base and leaves about
**35 mm modeled clearance above the roof-lift and hand allowances** before
any adjustments. Measure the populated electronics tray and tallest
connector before setting the final batten height.

Keep the rear carrier immediately below the **raised plywood skin**.
Open the main deck underneath wherever needed for carrier, connector and wire
access. The light path should go through the rear skin once. Check that any
openings leave adequate room for the supports.

Use the [under-base drawing](base-harness.svg) and
[72 pickup centres](pixel-centres.csv) to lay out the full deck after the sample
passes. Start cable clips at the two planned rails (Y114 and Y206 mm).
Leave the four fused branch connectors and the service tray screws reachable
when the deck is lifted. Size and drill the remaining carriers after measuring
the actual plywood, tape, connectors, and installed cable crossings.

Regenerate the sample files from the workspace with
`../.venv/bin/python -m study.base_station`.
