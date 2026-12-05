# Village workspace

Start with the [current design and build state](HANDOFF.md). The
[cluster layout](outputs/clusters/layout.json) is the generated record of house
coordinates, dimensions, Advent order and material assignments.

## Setup and viewer

The tested environment is Python 3.13 on macOS arm64, with COMPAS 2.16.0,
COMPAS ThreeJS 2.0.0, Trimesh 5.2.2 and Manifold3D 3.5.5. From the repository root:

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r nordic_advent_handoff/requirements-study.lock.txt
cd nordic_advent_handoff
../.venv/bin/python -m study --view
```

Open [the local viewer](http://127.0.0.1:9001/). It starts on **Clusters**
with controls for Advent day, shelf-eye view, overview and public-square
close-up. Day 0 darkens the house windows. Restart the Python process after
changing the model or colors. The browser detects the new scene automatically.

**Render in Blender** runs Cycles on the selected layout and day. It returns
links to the whole village, close-up and facade detail while the viewer stays
available. Images are saved under `outputs/renders/`. Blender is found on
the command path or at its standard macOS install location. Use
`ADVENT_BLENDER` for another executable.

## Regenerate and verify

Run these commands inside `nordic_advent_handoff`:

```bash
../.venv/bin/python -m study --variant clusters
../.venv/bin/python -m study.print_plates
../.venv/bin/python -m study.base_station
../.venv/bin/python -m study.harness
../.venv/bin/python -m unittest discover -s tests -v
../.venv/bin/python tests/smoke_viewer.py  # default viewer running, with all layouts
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

## November 28 wood revision

The current base is **1097 × 291 mm**, with a **9 mm rear step** at Y194.
See the [board assembly](outputs/base/board-assembly.png), [updated plan](outputs/clusters/plan.png)
and [Blender scene](outputs/clusters/village.blend). House dimensions and filament assignments
are unchanged; the existing house plates remain applicable. Printed board joints are not yet designed.

## Printing

The [plate map](outputs/print-plates/plate-layouts.svg) shows the packed footprints.
The [manifest](outputs/print-plates/manifest.json) lists every 3MF, part and
filament. Houses 02, 09, 17 and 23 use Beige bodies. The other 20 use White Oak.
All roofs use Ivory White. The lamp posts and cages use Beige, the caps use
Ivory White, and the stall body uses Ochre Yellow. Four lamp diffusers still
need a translucent filament.

The generator groups the layout's part records by filament and tries several
orientations and arrangements. Defaults are 8 mm between parts and 5 mm around
the A1 mini bed. Use `--gap` for more room around supports or brims.
Use `--output` to save a separate batch.

Open one 3MF in Bambu Studio, keep its arrangement, select the matching
A1 mini filament profile and use **By Layer**. The four numbered Ivory White
plates contain hollow house roofs. Apply a **5 mm outer brim** with a **0 mm
brim-object gap** in the slicer. The plates leave at least 12 mm between roof footprints
for the brims. The Ivory White accessory plate contains the lamp caps and stall roof.
Check the sliced preview for adhesion, house-window bridges, roof collar
ledges and lamp-cap supports. Print one hollow House 01 roof first to check
adhesion and physical fit.

For a fit test, use the matching [House 01 body](outputs/prototype/body.stl)
and [gable-end-down roof](outputs/prototype/roof-gable-end-down.stl). See the
[house assembly](outputs/prototype/prototype.png),
[lamp assembly and STLs](outputs/prototype/led-street-lamp) and
[market stall STLs](outputs/clusters/market-stall) for individual parts.

## Source map

| Path | Purpose |
| --- | --- |
| `study/model.py`, `materials.py` | Layout, checks, stable house profiles and spool assignments |
| `study/geometry.py`, `facade.py`, `scenery.py` | Shared geometry, hollow house bodies and scene props |
| `study/prototype.py`, `lamp.py`, `stall.py`, `print_plates.py` | Printable geometry and plate packing |
| `study/base_station.py`, [`wiring/DECK.md`](wiring/DECK.md) | Plywood deck plan, LED carrier and drill template |
| `study/viewer.py`, `render_jobs.py`, `scene_export.py`, `blender_stills.py` | Local viewer and Blender rendering |
| `study/harness.py`, `wiring/` | Under-base cable routes, wiring diagrams and coordinate tables |
| `tests/` | Geometry, clearances, print files, wiring and live viewer checks |
