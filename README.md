# Nordic Advent Village

A 24-house illuminated Advent calendar for a 1100 × 320 mm shelf. The village
uses four quiet clusters, a raised rear street and an open public square.

[Current village at dusk](nordic_advent_handoff/outputs/clusters/village-at-dusk.png) ·
[Public square close-up](nordic_advent_handoff/outputs/clusters/village-close-up.png) ·
[Dimensioned site plan](nordic_advent_handoff/outputs/clusters/plan.png)

| Task | Start here |
| --- | --- |
| Pick up the project | [Current decisions, build state and physical checks](nordic_advent_handoff/HANDOFF.md) |
| Program the XIAO ESP32S3 | [Firmware setup, build and USB upload](firmware/README.md) |
| Run the viewer or regenerate files | [Workspace commands](nordic_advent_handoff/README.md) |
| Print the parts | [A1 mini plates](nordic_advent_handoff/outputs/print-plates) · [Plate map](nordic_advent_handoff/outputs/print-plates/plate-layouts.svg) · [House 01 fit test](nordic_advent_handoff/outputs/prototype) |
| Build the base | [Plywood deck and House 01 test station](nordic_advent_handoff/wiring/DECK.md) |
| Wire the village | [Electrical guide](nordic_advent_handoff/ELECTRICAL.md) · [Whole-village diagram](nordic_advent_handoff/wiring/village-wiring.svg) |
| Route the cables | [Under-base harness plan](nordic_advent_handoff/wiring/BASE.md) · [Underside drawing](nordic_advent_handoff/wiring/base-harness.svg) |

With the project environment installed, run from the repository root:

```bash
cd nordic_advent_handoff
../.venv/bin/python -m study --view
```

The viewer opens at [127.0.0.1:9001](http://127.0.0.1:9001/).
