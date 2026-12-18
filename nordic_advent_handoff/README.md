# Village workspace

Start with the [current design and build state](HANDOFF.md) and the
[print tracker](BUILD-PLAN.md#print-progress). The
[cluster layout](outputs/clusters/layout.json) is the generated record of house
coordinates, dimensions, Advent order and material assignments.

## Setup and viewer

The tested environment is Python 3.13 on macOS arm64, with COMPAS 2.16.0,
COMPAS ThreeJS 2.0.0, Trimesh 5.2.2 and Manifold3D 3.5.5. Set it up with
[uv](https://docs.astral.sh/uv/), which downloads its own Python 3.13, so
Homebrew Python upgrades cannot break the environment. From the repository root:

```bash
uv venv --python 3.13 --seed .venv
uv pip install --python .venv/bin/python -r nordic_advent_handoff/requirements-study.lock.txt
cd nordic_advent_handoff
../.venv/bin/python -m study --view
```

Open [the local viewer](http://127.0.0.1:9001/) to see the final village.
The viewer shows the v2 build: house boards under every body, the base board in
its box behind the base, and the four chain cables under the deck.
**Explode** animates the village apart: roofs move clear, bodies rise and the
house boards lift off the deck, and the base board rises out of its box. Untick
it to reassemble. The view buttons keep the current explode state:
**December 24 house** looks into the finale house and its neighbours,
**Base board box** looks at the box from behind, and **Wiring underneath** looks up
at the colour-coded chains.
The viewer opens in **Live calendar** mode. Each house is revealed at 07:00
Zurich time. On December 24 at 22:00 CET, the finale takes over until midnight
at the start of December 1 the following year.

To preview a day, use the slider or presets and click **Play daily lights**.
Past houses glow like slow embers. In today's house, red, evergreen and gold
sweep across the three windows before they fade to warm white. **Christmas
finale** previews the bright candlelit glow with a cranberry, gold and pine
sweep every 36 seconds. Each sweep travels in the opposite direction from the
last. **Pause lights** freezes the current frame and **Live calendar** returns
to the schedule. Preview day 0 switches off the house windows.

Restart the Python process after editing the model or colors. The browser
detects the new scene automatically.

**Render in Blender** runs Cycles on the selected layout and day. It returns
links to the whole village, close-up and facade detail while the viewer stays
available. Images are saved under `outputs/renders/`. Blender is found on
the command path or at its standard macOS install location. Use
`ADVENT_BLENDER` for another executable.

## Regenerate and verify

Run these commands inside `nordic_advent_handoff`:

```bash
../.venv/bin/python -m study --variant clusters
../.venv/bin/python -m study.base_station
../.venv/bin/python -m study.tray_exploded
../.venv/bin/python -m study.tray_section
../.venv/bin/python -m study.harness
../.venv/bin/python -m unittest discover -s tests -v
../.venv/bin/python tests/smoke_viewer.py  # run with the viewer open
```

`study --help` lists the layout parameters. Use `--no-browser` to launch
the viewer without a tab, `--port` to select another port or `--output` to
keep an experiment separate from the committed cluster layout. Pass
`--day-order` with a JSON array of all 24 house IDs to set an explicit reveal
order. The viewer and Blender use the same generated model.

For the published Cycles stills:

```bash
../.venv/bin/python -m study.scene_export /tmp/advent-village.json
blender --factory-startup -b -P study/blender_stills.py -- /tmp/advent-village.json "$PWD/outputs/clusters"
```

## Current assembly and print files

The base is **1097 × 291 mm** with a **9 mm rear step** and two underside
crosspieces cut from board 5. The houses sit flush on the wood. Each 6 mm pocket houses a
flat nested tray with rotated side LEDs and two wire bores per house. See the
[board assembly](outputs/base/board-assembly.png), [complete Blender scene](outputs/clusters/village.blend),
[tray view](outputs/clusters/led-trays.png), [House 01 exploded view](outputs/base/house-01-tray-exploded.png)
and [floor section](outputs/base/house-01-tray-section.png).

- [24 current body STLs](outputs/house-bodies). Houses 06, 09, 17 and 23 are Beige.
  The other 20, including House 02, are White Oak. Each filename includes its color.
  Print upright with build-plate-only supports
  beneath the raised floor. Check the underside pocket in the slicer preview.
  For houses 04, 09, 16 and 21, print the [v2 bodies](v2/prints/house-bodies) instead. House 23 is the
  [finale chapel](v2/prints/finale).
- [24 hollow roof STLs](outputs/house-roofs). Use Ivory White and try a 5 mm
  outer brim with a 0 mm gap for the gable roofs.
- [Three tray STLs and drill templates](outputs/base/trays). Match the size
  using the [build guide](wiring/DECK.md#match-the-trays).
- [Decorative lamp STLs](outputs/prototype/led-street-lamp), [market stall STLs](outputs/clusters/market-stall)
  and the [public square paving tile](outputs/clusters/square-paving).

The [root archive](../_archive) contains the earlier carrier versions and old
3MF plates. To generate new 3MF plates if needed, run
`../.venv/bin/python -m study.print_plates`.

## Source map

| Path | Purpose |
| --- | --- |
| `study/model.py`, `materials.py` | Layout, checks, stable house profiles and spool assignments |
| `study/geometry.py`, `facade.py`, `scenery.py` | Shared geometry, hollow house bodies and scene props |
| `study/prototype.py`, `lamp.py`, `stall.py`, `paving.py`, `print_plates.py` | Printable geometry and plate packing |
| `study/base_station.py`, [`wiring/DECK.md`](wiring/DECK.md) | Tray and body STL export, wire-hole templates |
| `study/viewer.py`, `render_jobs.py`, `scene_export.py`, `blender_stills.py` | Local viewer and Blender rendering |
| `study/harness.py`, `wiring/` | Under-base cable routes, wiring diagrams and coordinate tables |
| `tests/` | Geometry, clearances, print files, wiring and live viewer checks |
