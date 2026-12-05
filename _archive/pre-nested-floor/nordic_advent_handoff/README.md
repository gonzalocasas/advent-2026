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
close-up. **Show LED trays** lifts the houses out of the view. Day 0 darkens the house windows. Restart the Python process after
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
../.venv/bin/python -m study.base_station
../.venv/bin/python -m study.tray_exploded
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

## Current assembly and print files

The base is **1097 × 291 mm** with a **9 mm rear step**. The houses sit on
6 mm trays with rotated side LEDs and two wire bores per house. See the
[board assembly](outputs/base/board-assembly.png), [complete Blender scene](outputs/clusters/village.blend),
[tray view](outputs/clusters/led-trays.png) and [House 01 exploded view](outputs/base/house-01-tray-exploded.png).

- [24 current body STLs](outputs/house-bodies). Houses 02, 09, 17 and 23 are Beige.
  The other 20 are White Oak.
- [24 hollow roof STLs](outputs/house-roofs). Use Ivory White and try a 5 mm
  outer brim with a 0 mm gap for the gable roofs.
- [Three tray STLs and drill templates](outputs/base/trays). Match the size
  using the [build guide](wiring/DECK.md#match-the-trays).
- [Lamp STLs](outputs/prototype/led-street-lamp) and [market stall STLs](outputs/clusters/market-stall).

The [root archive](../_archive) contains the earlier carrier versions and old
3MF plates. To generate new 3MF plates if needed, run
`../.venv/bin/python -m study.print_plates`.

## Source map

| Path | Purpose |
| --- | --- |
| `study/model.py`, `materials.py` | Layout, checks, stable house profiles and spool assignments |
| `study/geometry.py`, `facade.py`, `scenery.py` | Shared geometry, hollow house bodies and scene props |
| `study/prototype.py`, `lamp.py`, `stall.py`, `print_plates.py` | Printable geometry and plate packing |
| `study/base_station.py`, [`wiring/DECK.md`](wiring/DECK.md) | Tray and body STL export, wire-hole templates |
| `study/viewer.py`, `render_jobs.py`, `scene_export.py`, `blender_stills.py` | Local viewer and Blender rendering |
| `study/harness.py`, `wiring/` | Under-base cable routes, wiring diagrams and coordinate tables |
| `tests/` | Geometry, clearances, print files, wiring and live viewer checks |
