# Village workspace

The parametric model behind the village, its generated files and the
electronics. Everything printable or drillable is generated from
[study/model.py](study/model.py), so a layout change flows through to the
STLs, drawings, wiring and firmware.

## Setup

Tested with Python 3.13 on macOS arm64, COMPAS 2.16.0, COMPAS ThreeJS 2.0.0,
Trimesh 5.2.2 and Manifold3D 3.5.5. Set it up with
[uv](https://docs.astral.sh/uv/) from the repository root:

```bash
uv venv --python 3.13 --seed .venv
uv pip install --python .venv/bin/python -r village/requirements-study.lock.txt
```

Run every command below from this `village/` directory.

## Viewer

```bash
../.venv/bin/python -m study --view
```

Opens a live 3D viewer at [127.0.0.1:9001](http://127.0.0.1:9001/). It shows
the finished village with house boards, the base board box and the chain
cables under the deck.

- **Live calendar** follows the real schedule. The day slider and presets
  preview any day, **Play daily lights** runs the reveal animation and
  **Christmas finale** previews the finale. **Pause lights** freezes a frame.
- **Explode** lifts the roofs, bodies, house boards and base board apart.
  The view buttons look into the December 24 house, at the base board box
  from behind, and up at the colour-coded chains underneath.
- **Render in Blender** runs Cycles for the selected day and saves stills
  under `outputs/renders/`. Blender is found on the command path or in its
  standard macOS location; set `ADVENT_BLENDER` for another executable.

Restart the process after editing the model; the browser reloads the scene
by itself. `--port` and `--no-browser` change how it starts.

### Web viewer

The [web viewer](https://gonzalocasas.github.io/advent-2026/) shows the same
scene without Python. `study.site_export` records the compas_pb messages the
live viewer would send into `web/public/scene.bin`, with the window, camera and
explode data in `scene.json`. The page in [`web/`](../web) replays them into
[compas_threejs_ts](https://github.com/compas-dev/compas_threejs_ts) and runs
the lights and the explode in the browser. `web/src/lighting.ts` is a copy of
`lighting.py` and `calendar.py`, checked against samples from the Python code.

```bash
../.venv/bin/python -m study.site_export   # scene + lighting samples
cd ../web
npm ci
npm test                                   # lighting.ts against the samples
npm run dev                                # http://localhost:5173
```

Every push to `main` bakes the scene and publishes the page through
[`.github/workflows/pages.yml`](../.github/workflows/pages.yml). Change
`lighting.py` or `calendar.py` and you must also update `lighting.ts`; the
unit tests fail until the samples are regenerated and the TypeScript matches.

## Regenerate

| Command | Writes |
| --- | --- |
| `../.venv/bin/python -m study` | [layout.json](outputs/clusters/layout.json), [plan](outputs/clusters/plan.png), [massing](outputs/clusters/massing.png), [board assembly](outputs/base/board-assembly.png) |
| `../.venv/bin/python -m study.prints` | [house bodies](outputs/house-bodies), [roofs and spire](outputs/house-roofs), [base box](outputs/base-box), [paving tile](outputs/clusters/square-paving) |
| `../.venv/bin/python -m study.drill_templates` | [A4 drill templates](outputs/base/village-drill-templates-a4.pdf) |
| `../.venv/bin/python -m electronics.wiring.build_wiring` | [chains plan](electronics/wiring/chains-plan.svg), [connections](electronics/wiring/connections.svg), [cable list](electronics/wiring/cables.csv) |

Run them in this order after a layout change: the others read `layout.json`.
`study --help` lists the layout parameters. `--output` keeps an experiment
away from the committed layout, and `--day-order` takes a JSON array of all
24 house IDs to set a different reveal order. The firmware reads
`layout.json` at build time, so rebuild it as well.

The Cycles stills in `outputs/clusters` come from:

```bash
../.venv/bin/python -m study.scene_export /tmp/advent-village.json
blender --factory-startup -b -P study/blender_stills.py -- /tmp/advent-village.json "$PWD/outputs/clusters"
```

The circuit boards are generated with KiCad's bundled Python. See
[PCB.md](electronics/PCB.md) for the scripts that build the boards, check
the design rules and export the JLCPCB files.

## Tests

```bash
../.venv/bin/python -m unittest discover -s tests -v
../.venv/bin/python tests/smoke_viewer.py   # with the viewer running
```

The tests check the layout envelope, gift space, house board fit, light
openings, deck holes, the chapel, the base box and the lighting schedule.

## Source map

| Path | Purpose |
| --- | --- |
| `study/model.py`, `materials.py` | Parameters, layout, reveal order, checks and filament assignments |
| `study/geometry.py`, `facade.py`, `prototype.py`, `ornament.py` | House bodies, facades, roofs and the chapel |
| `study/prints.py` | Every printed part, including the base board box |
| `study/construction.py`, `deck.py`, `drill_templates.py` | Wooden base, lead holes and drill templates |
| `study/scenery.py`, `lamp.py`, `stall.py`, `paving.py` | Square, fence, trees, figures and props |
| `study/lighting.py`, `calendar.py` | Calendar schedule and light animations, mirrored by the firmware |
| `study/viewer.py`, `electronics_scene.py`, `render*.py`, `scene_export.py`, `blender_stills.py` | Viewer, drawings and Blender rendering |
| `study/site_export.py` | Bakes the scene and lighting samples for the web viewer in `../web` |
| `electronics/house_board/`, `base_board/` | KiCad projects, generator scripts and fabrication files |
| `electronics/wiring/` | Chain wiring drawings, cable list and guide |
| `electronics/order/` | The files and settings for the JLCPCB and Mouser orders |
| `tests/` | Unit tests and the live viewer smoke test |
