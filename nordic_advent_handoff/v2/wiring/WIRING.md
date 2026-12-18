# Village v2: wiring

How to wire the v2 village: the base board box, four chain feeds and 24 house
boards joined by plug-in leads. The design behind it is in [PCB.md](../PCB.md).

| File | What it shows |
| --- | --- |
| [chains-plan.svg](chains-plan.svg) | Plan view through the deck: every chain, feed and deck hole |
| [connections.svg](connections.svg) | Adapter → inlet → base board → four chains of six houses, and how a lead pair goes on a house board |
| [cables.csv](cables.csv) | Every cable run with its length and what it is made from |

Regenerate all three after any layout change, from `nordic_advent_handoff`:

```sh
../.venv/bin/python -m v2.wiring.build_wiring
```

## The four chains

| Chain | Terminal | Pin | Houses in data order | Feed cut length |
| --- | --- | --- | --- | ---: |
| A | J2 | D0 | 13 → 14 → 15 → 16 → 17 → 18 | 800 mm |
| B | J3 | D1 | 01 → 02 → 06 → 03 → 04 → 05 | 1000 mm |
| C | J4 | D2 | 07 → 19 → 20 → 21 → 22 → 23 | 350 mm |
| D | J5 | D3 | 08 → 09 → 10 → 11 → 12 → 24 | 500 mm |

The firmware lists the same order in
[village_config.h](../../../firmware/src/village_config.h). Each chain is
three wires, **+5 V, GND and DATA**, from its own fused terminal. Nothing
connects one chain to another, and the last house in each chain has its OUT
lead left free.

The drawings place the base board behind the rear edge, centred on X590,
behind the old service bay. The box extends further left for the power inlet. The cut lengths include about 6 cm inside the box and
10 cm slack. Recalculate them if the box ends up elsewhere: change
`BOX_CENTRE_X` in [build_wiring.py](build_wiring.py) and rerun it.

## What you need

- 30 SparkFun CAB-14575 lead pairs (in the Mouser order). Each pair is a male
  and a female JST-SM 3-pin plug, each on about 10 cm of 20 AWG wire.
- About 2.7 m of 3-core cable for the four feeds, 0.5 mm² (AWG 20) or
  thicker. The push-in terminals take 0.2–1.5 mm² stripped 9 mm. A chain draws
  at most 0.73 A, so the drop over 1 m of 0.5 mm² cable is about 0.05 V.
- Heat-shrink for the four feed splices, and labels for the feed cables.

The leads are used like this:

| Use | Lead halves |
| --- | --- |
| 24 house boards | 24 pairs: male at IN, female at OUT |
| 4 feeds | 4 female halves, one spliced onto each feed cable |
| House 12 → 24 extension | 1 pair plugged in between |
| Left over | 1 spare pair and 4 male halves |

## 1. Map the lead colours

The leads have red, green and yellow wires. Plug one male and one female
together. With a meter, find which colour on the male side connects to which
colour on the female side, and which pin each sits on. Pick one wire for
+5 V, one for GND and one for DATA. Then fill in the table in
[ORDER.md](../order/ORDER.md#4-plug-in-leads-in-the-mouser-order) and use it for
every board and feed. A mismatch between two boards in one chain shorts 5 V
when they are plugged together.

## 2. Solder the house boards

Per board, solder the **male** half to the IN pads (left side, seen from the
top) and the **female** half to the OUT pads (right side).

1. Strip about 4 mm and tin each wire.
2. Feed the wire up from below through its relief hole next to the pad.
3. Bend it flat onto the pad labelled +5V, GND or DATA and solder it on top.
4. Write the house number into the HOUSE box on the silkscreen.

Check each board before it goes into a house: no short between +5V and GND
on the IN plug (the meter reads above 100 Ω once the capacitor has charged),
and continuity from each IN pin to the same OUT pin for +5V and GND.

## 3. Make the four feeds

1. Cut the 3-core cable to the lengths in the table above and label each end
   A, B, C or D.
2. At the house end, splice on a **female** lead half, colours as in step 1.
   Stagger the three joints by about 1 cm and cover each with heat-shrink, then
   one larger piece over all three.
3. At the box end, strip 9 mm and push each wire into its terminal: **5V, G,
   D**, as marked on the board. Press the orange release to take a wire out.

The splice stays under the deck, so nothing but the plug has to pass through
a deck hole.

## 4. Lay the chains

Work one chain at a time and follow [chains-plan.svg](chains-plan.svg).

1. Enlarge the deck holes to fit a JST-SM plug (about Ø12 mm; measure a plug
   first). Use the existing holes as pilots.
2. Run the feed under the rear edge to the first house's IN hole and bring
   the female plug up through the hole.
3. Seat each house: plug its IN lead into the previous plug, push both leads
   down through the holes, and set the board in its pocket.
4. For House 12 → 24 (268 mm), plug a spare lead pair in between.
5. Tape the free OUT plug of the last house (18, 05, 23 and 24) so its pins
   cannot touch anything.
6. Press the feed cable through its notch in the box's front wall.

Unplugged house leads can hang under the deck. Lift a house, pull its two
plugs up through the holes, and unplug them to swap a board.

## 5. Power up chain by chain

1. With the adapter unplugged, measure between 5V and G on each terminal on
   the base board. It should read above 100 Ω after the capacitors charge;
   near 0 Ω means a short in that chain.
2. In `village_config.h`, list only chain A's houses and set the others to
   `{}`. Flash the firmware, plug in the adapter and check all 18 LEDs: left,
   front, right in every house. The
   [test page](../../../firmware/README.md#test-page) at http://village.local/
   helps: **Identify** lights each house's left, front and right pixel in turn,
   and Red, Green, Blue and Warm white check every channel.
3. Add chains B, C and D one at a time the same way.
4. Finally, list all four chains.

If a chain stays dark, check the feed's DATA wire and the first board.
If it lights only up to a house, the fault is at that house's OUT or the next
house's IN. A chain that is dark, with its resettable fuse warm, has a short.
Unplug the adapter, wait a minute for the fuse to reset, and find the short
before powering up again.

## During the changeover

Until all v2 boards are in, the v1 strip can stay on D2 as chain C (see the
example in `village_config.h`). Feeds A, B and D can be wired and tested at
the same time, because each chain has its own terminal and fuse.
