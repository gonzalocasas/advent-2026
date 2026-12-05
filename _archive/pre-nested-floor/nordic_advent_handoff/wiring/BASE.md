# Under-base wiring plan

The [routing drawing](base-harness.svg) is a top view through the wood and
uses the front-left corner as X/Y zero. X increases right and Y increases
toward the back. The [electrical diagram](village-wiring.svg) shows how the
circuits connect.

- Drill the two wire bores per house from the [IN/OUT coordinates](wire-holes.csv)
  or mark them using the actual tray. The amber [LED centers](pixel-centres.csv)
  locate emitters on the tray. Drill at the wire slots.
- At each tray, bring +5 V, GND and DIN up through IN. Run **left → front → right**
  and return DOUT through OUT. Carry a ground alongside each data run. Use a
  keyed four-pin station connector such as +5 V, GND, DIN, DOUT, with the leads
  split to the two holes. Power down before unplugging a station.
- Run each fused cluster's power pair from the bay to its front rail at Y114
  and rear rail at Y206. Data and common ground cross cluster joins. Keep each
  cluster's +5 V on its own fuse. D0 runs from the level shifter to House 01 IN.
- Reserve X521–658, Y88–158 for the accessible electronics bay. Verify plug
  clearance at the Delock inlet at X593. Keep wiring clear of supports and
  board joints. Add accessible plugs and service loops at detachable seams.
- Mount the 330 Ω data resistor near House 01 DIN and the 1000 µF capacitor
  near its 5 V/GND supply. Check the actual longest run and load before
  fixing the harness in place.

[Data routes](data-routes.csv) · [Power routes](power-routes.csv) · [Tray assembly](DECK.md)
