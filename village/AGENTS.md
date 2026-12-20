# Nordic Advent Village

Read [DESIGN.md](DESIGN.md) for the design and [README.md](README.md) for
commands. Inspect `study/model.py` and `outputs/clusters/layout.json` before
geometry or layout changes.

- Use millimetres. X runs left to right, Y front to back, Z up.
- The working footprint is 1097 × 291 mm under 250 mm of shelf clearance.
  The absolute depth limit is 400 mm.
- Preserve the public square, 9 mm rear rise, and 24 lift-off roofs with
  stable house IDs. IDs stay invisible and independent of Advent days.
- Keep room for 50 × 50 × 60 mm gifts after the roof collar, light channels
  and retrieval allowance. Distinguish CAD clearances from physical checks.
- Keep the body and roof filament assignments in the model. The viewer,
  renders and print files should agree with the layout export.
- Every house uses the same house board (`electronics/house_board`). Light
  openings, floor pockets, deck holes and chain wiring depend on its LED
  and lead positions and on the house coordinates. Regenerate and check
  their outputs when either changes.
- The chains are listed in `electronics/wiring/build_wiring.py` and
  `firmware/src/village_config.h`. Keep both in step.
- The light animations live in `study/lighting.py` and `calendar.py`, the
  firmware and `../web/src/lighting.ts`. Keep all three in step; after a
  change, run `python -m study.site_export` and `npm test` in `../web`.
- Preserve the `outputs/clusters/{layout.json,plan.png,massing.png}` paths;
  the firmware build reads `layout.json`. Use the generators for updated
  layouts and print files.
- Run `../.venv/bin/python -m unittest discover -s tests -v` from this
  directory. Use the live smoke test for viewer transport changes and add
  regression checks for geometry changes that affect count, fit or collision.
