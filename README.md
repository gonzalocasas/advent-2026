# Nordic Advent Village

A 24-house illuminated Advent calendar for a 1097 × 291 mm shelf. The village
uses four quiet clusters, a raised rear street and an open public square.

[Current village at dusk](nordic_advent_handoff/outputs/clusters/village-at-dusk.png) ·
[Public square close-up](nordic_advent_handoff/outputs/clusters/village-close-up.png) ·
[Dimensioned site plan](nordic_advent_handoff/outputs/clusters/plan.png)

| Task | Start here |
| --- | --- |
| Pick up the project | [Current decisions, build state and physical checks](nordic_advent_handoff/HANDOFF.md) |
| Program the XIAO ESP32S3 | [Firmware setup, build and USB upload](firmware/README.md) |
| Run the viewer or regenerate files | [Workspace commands](nordic_advent_handoff/README.md) |
| Print the parts | [Body STLs](nordic_advent_handoff/outputs/house-bodies) · [Roof STLs](nordic_advent_handoff/outputs/house-roofs) · [Trays and templates](nordic_advent_handoff/outputs/base/trays) |
| Build the base | [Wood base and House 01 tray](nordic_advent_handoff/wiring/DECK.md) |
| Wire the village | [Electrical guide](nordic_advent_handoff/ELECTRICAL.md) · [Whole-village diagram](nordic_advent_handoff/wiring/village-wiring.svg) |
| Route the cables | [Under-base harness plan](nordic_advent_handoff/wiring/BASE.md) · [Underside drawing](nordic_advent_handoff/wiring/base-harness.svg) |
| Build and wire v2 | [PCBs](nordic_advent_handoff/v2/PCB.md) · [v2 wiring guide](nordic_advent_handoff/v2/wiring/WIRING.md) · [Chains plan](nordic_advent_handoff/v2/wiring/chains-plan.svg) · [v2 print files](nordic_advent_handoff/v2/prints) |

With the project environment installed, run from the repository root:

```bash
cd nordic_advent_handoff
../.venv/bin/python -m study --view
```

[Earlier prototypes and plates](_archive)

The viewer opens at [127.0.0.1:9001](http://127.0.0.1:9001/).
