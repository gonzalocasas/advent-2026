# Cable routing beneath the village

[Open the underside plan](base-harness.svg) alongside the [electrical diagram](village-wiring.svg). The plan is a view through the deck, with the front-left corner as X/Y zero. X increases to the right and Y increases toward the back. Transfer measurements from that datum or mirror the drawing if the board is flipped over.

Use the [plywood deck and House 01 test station](DECK.md) to check the
mechanical fit and under-deck clearance before transferring the full harness.

## Service bay and cable lanes

- Reserve X 521–658, Y 88–158 mm under the public square for one accessible carrier. Put the main fuse, cluster fuse distribution, XIAO ESP32S3, shifter, lamp module and lamp resistors there. Mock up the carrier with the actual parts before setting the underside clearance or drilling. If the hardware needs more room, deepen the bay locally after checking rear roof clearance.
- The proposed rear Delock inlet J0 is at X 593 mm. Its pair passes through the gap between houses 07 and 19. Confirm the plug and cable bend clear the shelf back. If rear access is poor, the front edge of the public square can take an accessible inlet and a shorter feed to the same bay.
- Route four independent fused pairs from the bay to P1–P4. Each splits into one front rail at Y 114 mm and one rear rail at Y 206 mm. Use a dedicated pair or a labeled compartment for each cluster. The red lines at crossings with other clusters remain electrically separate. Keep each cluster's +5 V on its own fused branch.
- The blue path is a data wire and its companion ground. Connector D0 enters house 01 from the level shifter driven by XIAO ESP32S3 D2/GPIO3. D0–D3 are harness connector IDs, not MCU pad names. D1–D3 disconnect the three inter-cluster links and carry data and ground. Fit the 330 Ω resistor near the first pixel and the 1,000 µF capacitor across the local fused West feed, per the electrical drawing.
- Run four individual lamp pairs to L1–L4 with one series resistor on each outgoing positive lead in the bay. The purple lines show where separate pairs share a sleeve or clip. AUX is a parking point for the optional garland feed until its location is set.
- Run the pairs flat with screw-down or snap-in clips fixed to the plywood. Lay intersecting runs on separate levels with a bridge clip or short insulated sleeve. Label both ends of every removable feed, leave a small folded service loop beside each connector, and leave open access between the battens. The rear seat leads pass down through their own terrace openings to the main cable space.

## Build one station, then repeat

Use a keyed four-pin plug per station with a documented pin order, for example **+5 V, GND, DIN, DOUT**. All three pixels share that station's parallel +5 V and ground. Daisy-chain the three cut pixels **front → left → right**, then return the right pixel's DOUT to the plug. Screw or clip the station carrier to the underside of the base and keep the three LEDs aligned to the house pickups. The house lifts off from above. Power down before unplugging a station, since downstream data passes through it.

Label the underside of each carrier with the house ID and pixel numbers, such as **H01 / 0–2**. Install three pixel pieces in H01 first and set the plywood and terrace light-transfer details on that sample. Measure the actual installed cable paths, connector depths and strain relief before cutting the remaining wires. The longest controller-to-pixel run in the drawing is around half a metre, so test the RUNCCI-YUN shifter on that cable before committing to the remaining stations.

## Coordinates and routing lengths

- [72 pickup centres](pixel-centres.csv) includes the house ID, index, front/left/right designation, X/Y centre and deck rise above the front surface. These are centres derived from the house floor geometry. Check the printed house, optical aperture and LED board fit before using these as drill locations.
- [Data route lengths and waypoints](data-routes.csv) gives the 24 flat route centre-lines from the shifter through the house chain.
- [Power route lengths and waypoints](power-routes.csv) gives trunk, branch, rail and tap centre-lines. Add the installed vertical drops, connector terminations, bend allowance and service loops to both route lists before cutting.

Regenerate the plan and tables with `python -m study.harness` from the handoff directory using the project environment.

## Modular base revision — November 28

Coordinates and route lengths now follow the 1097 × 291 mm base and 9 mm rear step.
See [the board assembly](../outputs/base/board-assembly.png). Board joints at Y97, Y194
and X1000 need accessible unplugging connections wherever a cable crosses them;
these extra connectors and service loops are not included in the drawn route lengths.
Keep support and joint hardware clear of carriers and cable lanes.
