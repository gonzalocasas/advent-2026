# Under-base wiring plan

The [routing drawing](base-harness.svg) is a top view through the wood and
uses the front-left corner as X/Y zero. X increases right and Y increases
toward the back. The [electrical diagram](village-wiring.svg) shows how the
circuits connect.
Use the [West cluster bench-style diagram](cluster-west-wiring.svg) to wire
and test one cluster before repeating the power and tray connections.

## Lay the power rails first

Use the [service bay and power rails schematic](service-bay-rails.svg) to
prepare the backbone. Route one +5 V and ground pair from each P1–P4
connector and split it into a front pair at Y114 and a rear pair at Y206.
Label each pair and insulate its loose ends individually. Add the house
taps and data jumpers as trays are built. Leave the unfinished harness
disconnected while using the separate one-tray bench circuit.

For December 1, start with [the existing three-pixel setup](../ELECTRICAL.md#december-1-with-the-existing-bench-setup).
Cut, route and label the base wires in parallel. If connectors or fuse
holders are still missing, insulate the loose ends and keep the unfinished
harness disconnected from power.

## Bring up Centre-east first

- Install the **F3 / P3** power pair and wire the data sockets in order
  **07 → 19 → 20 → 21 → 09 → 08**. Keep the D2 and D3 inter-cluster
  connectors accessible.
- Finish **09 (Dec 1)** and **19 (Dec 2)** first. Use the existing
  [three-pixel bench setup](../ELECTRICAL.md#december-1-with-the-existing-bench-setup)
  to test each tray directly. The three-pixel firmware addresses one tray.
- For a Centre-east-only test, switch off power, disconnect both
  inter-cluster links and connect the shifter's data and common ground to
  the Centre-east side of D2, which leads to House 07 DIN. Use the regulated,
  current-limited bench supply for the cluster. Temporarily power shifter
  HV from that same 5 V rail and share ground with the XIAO. Keep the series
  resistor at the first active DIN and the capacitor across the local power
  pair. Bridge DIN to DOUT at each vacant socket before the last tray
  under test. Use an 18-pixel pattern to test all six installed trays.
- When joining the full village, restore D2 and D3, remove the loopbacks as
  trays are fitted and return shifter HV to F1. Put the series resistor and
  capacitor back at House 01. Use the village data order.

## Build the base before making the trays

1. **Build the service bay.** Install the Delock J0 inlet, F0 holder, +5 V
   and GND terminal blocks, and the branch holders. Leave the terminals
   accessible and insulated. Make the controller and shifter connections
   removable for firmware uploads.
   [Input and fuses](../ELECTRICAL.md#input-and-fuses) ·
   [Controller connections](../ELECTRICAL.md#controller-and-buffer)
2. **Run four power harnesses.** From F1–F4, run one fused +5 V and ground
   pair to each cluster via P1–P4. Tap the appropriate pair at all six
   house positions. All four ground returns meet at the ground block.
   Leave the four positive branches separate downstream of their fuses.
3. **Run the data harness.** From shifter HV1, run D0 to House 01 DIN. Then
   wire each station's DOUT to the next station's DIN, with a ground
   companion. Follow the numbered order in the diagram. D1–D3 carry data
   and ground between clusters. Insulate the unused DOUT at House 22.
   Install the series resistor near House 01 DIN and the capacitor at the
   House 01 power tap so both stay with the base. The resistor is nominally
   330 Ω. The 1000 µF capacitor's striped negative lead goes to GND.
4. **Terminate and label all 24 sockets.** Use a keyed plug with a fixed
   order of **+5 V, GND, DIN, DOUT**. Label both ends with the house ID and
   use the same pin order on every tray. Prefer recessed, shrouded power
   contacts on the base side. Leave enough slack to connect the tray
   through the drilled holes without trapping the harness under the wood.
   When a tray is ready, solder its four leads and plug it into that house socket.

## Check the empty base

1. With power disconnected and the controller and trays unplugged, check
   each DOUT-to-next-DIN wire and the common ground. Pull F1–F4 to verify
   that the downstream +5 V branches are isolated from one another. Check
   for shorts between +5 V, GND and data; the capacitor can briefly charge
   on the meter. The first data lead includes the series resistor.
2. Refit the fuses needed for the test. With trays unplugged, connect the
   regulated bench supply at **5.00 V** through J0 with the controller
   still disconnected. Start at about **100 mA** for this unloaded
   test. A brief charging pulse is expected from the capacitor. If the
   supply stays in current limit, turn it off and find the fault.
   Verify +5 V polarity and voltage at every socket, one branch at a time
   if needed. Power off before connecting the controller or a tray.
3. Plug in the known-good House 01 tray and connect the controller using
   the [chosen power setup](../ELECTRICAL.md#controller-and-buffer).
   Power the LEDs and shifter HV from the bench supply and run the
   three-pixel test. Check cold start, current draw and socket voltage.
   Increase the load in stages. The RS PRO powers the base after the
   harness and fuse ratings are verified.

A vacant tray socket breaks the data chain. For a temporary test with
missing houses, use an insulated loopback plug that joins **DIN to DOUT
only**. Each skipped tray uses zero pixel positions, so the downstream
indices shift until the missing trays are installed.

## Cable placement

- Drill the two wire bores per house from the [IN/OUT coordinates](wire-holes.csv)
  or mark them using the actual tray. The amber [LED centers](pixel-centres.csv)
  locate emitters on the tray. Drill at the wire slots through all overlapping
  wood, including the crosspieces shaded in the drawing.
- At each tray, bring +5 V, GND and DIN up through IN. Run **left → front → right**
  and return DOUT through OUT. Carry a ground alongside each data run. Use a
  keyed four-pin station connector such as +5 V, GND, DIN, DOUT, with the leads
  split to the two holes. Power down before unplugging a station.
- Run each fused cluster's power pair from the bay to its front rail at Y114
  and rear rail at Y206. Data and common ground cross cluster joins. Keep each
  cluster's +5 V on its own fuse. D0 runs from the level shifter to House 01 IN.
- Reserve X521–658, Y88–158 for the accessible electronics bay. Verify plug
  clearance at the Delock inlet at X593. Keep screws clear of wire bores and
  keep the underside of each crosspiece clear where the harness crosses below
  it. The model allows 6 mm there. Add accessible plugs and service loops at
  detachable seams.
- Mount the 330 Ω data resistor near House 01 DIN and the 1000 µF capacitor
  near its 5 V/GND supply. Check the actual longest run and load before
  fixing the harness in place.

[Data routes](data-routes.csv) · [Power routes](power-routes.csv) · [Tray assembly](DECK.md)
