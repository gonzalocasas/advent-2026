# Design

The Nordic Advent Village is a reusable Christmas scene with 24 unnumbered
houses on a black IKEA bookshelf. Each house hides a small gift, often a
figure or object that can then join the scene. The mood is pale wood, snowy
ground and warm windows. [Visual reference](reference_inspiration.png) ·
[Village at dusk](outputs/clusters/village-at-dusk.png)

## Layout

- **1097 × 291 mm** footprint under **250 mm** of shelf clearance, built
  from five purchased 1000 × 97 × 9 mm boards.
- **Four quiet clusters**, 11 houses in front and 13 behind. The rear street
  rises **9 mm**. The modeled main surface is 24 mm: the 9 mm deck plus
  15 mm of cable space below.
- A **public square** of about 149 × 194 mm opens in the middle of the front
  row. A printed paving tile with a tree planter covers it. Firs, figures,
  benches, lamps and a market stall appear in the viewer; the stall and lamps
  stayed digital.
- A picket fence wraps both sides and the front, open at the square.
- Coordinates, house IDs, reveal order, filaments and part list live in the
  generated [cluster layout](outputs/clusters/layout.json).
  [Site plan](outputs/clusters/plan.png) · [Massing](outputs/clusters/massing.png)

House IDs are stable and invisible, and independent of the Advent days. The
reveal order is a fixed list in [study/model.py](study/model.py)
(`DEFAULT_REVEAL_ORDER`) that moves around the village from day to day.
[Date-to-house key](outputs/advent-dates.png)

## Houses

Most houses are 65 × 68 mm; houses 04 and 16 are 68 mm wide, 09 and 21 are
69 mm. Walls are 1.6 mm thick with carved facades, side flutes and windows
on three sides. Six houses have a star window. Twenty bodies are White Oak
wood-fill PLA, and one per cluster (06, 09, 17, 23) is Beige.

- **Gift space.** Every house reserves at least **61.8 × 52.8 × 62 mm** for
  a 50 × 50 × 60 mm gift, with room to grab it.
- **Roofs** lift off. They are hollow, with a 6 mm collar and 0.35 mm
  clearance per side. A rear roof clears the shelf above with a 12 mm lift
  and a 20 mm hand allowance.
- **Light.** A 6 mm pocket under each house's raised floor holds the house
  board. Its three LEDs shine up through a 20 × 5 mm front opening and two
  8 × 10 mm side openings into a light well behind the front windows and
  into the side windows.
- **House 23** opens on December 24 and is a small Nordic chapel: taller,
  with lancet windows, a star window, a wreath on the door, a fish-scale
  roof and a separate lantern tower with a spire. It is the tallest point of
  the village, with 9 mm to spare under the shelf when its roof is lifted.
  [Preview](outputs/clusters/chapel-preview.png)

## Light and calendar

- From **December 1 to 24**, one house is revealed each morning at **07:00
  Europe/Zurich**. Today's house plays a 12-second warm-white, red,
  evergreen and gold animation across its three windows. Earlier houses
  glow like slow embers, and later houses stay dark.
- The **finale** starts at **22:00 on December 24**: every house glows
  warmly, with a cranberry, gold and pine sweep across the village every
  36 seconds, alternating direction. It runs until December 1 of the next
  year, when the calendar starts over.
- The viewer and the firmware share the same timing, colours and reveal
  order: [study/lighting.py](study/lighting.py) and
  [village_lighting.cpp](../firmware/src/village_lighting.cpp).

## Electronics

72 SKC6812 RGBW pixels, three per house, on 24 identical house boards that
JLCPCB assembles. A hand-soldered base board in a printed box behind the
village holds the XIAO ESP32S3 controller, a 3.3 → 5 V buffer, the main
fuse and four separately fused chain outputs. A 5 V / 8 A adapter feeds it
through a panel-mount inlet. The houses plug together under the deck in
four chains of five to seven houses, so no plug carries more than one
chain's current (at most 0.85 A).
[PCB.md](electronics/PCB.md) has the circuit and the reasoning, and
[WIRING.md](electronics/wiring/WIRING.md) has the cabling.

## What still depends on your setup

The CAD checks cover clearances, fits and collisions. Gift size, rear reach,
sightlines and roof lift under your shelf are worth a physical check before
printing all 24 houses. The cable lengths assume the box sits behind the
middle of the base; change `BOX_CENTRE_X` in
[build_wiring.py](electronics/wiring/build_wiring.py) and rerun it if yours
is elsewhere.
