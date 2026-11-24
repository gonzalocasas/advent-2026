# Nordic Advent Village

Read [HANDOFF.md](HANDOFF.md) for current decisions and [README.md](README.md)
for commands. Inspect `study/model.py` and `outputs/clusters/layout.json`
before geometry or layout changes.

- Use millimetres. X runs left to right, Y front to back, Z up.
- The working footprint is 1100 × 320 mm under 250 mm of shelf clearance.
  The absolute depth limit is 400 mm.
- Preserve the public square, 18 mm rear rise, and 24 lift-off roofs with
  stable house IDs. IDs stay invisible and independent of Advent days.
- Keep room for 50 × 50 × 60 mm gifts after the roof collar, light channels
  and retrieval allowance. Distinguish CAD clearances from physical checks.
- Keep the body and roof filament assignments in the model. The viewer,
  render and print plates should agree with the layout export.
- Pixel pickups and under-base routes depend on floor geometry and house
  coordinates. Regenerate and check their outputs when either changes.
- Preserve the current `outputs/clusters/{layout.json,plan.png,massing.png}`
  paths. Use the generators for updated layouts, fixtures and print exports.
- Run `../.venv/bin/python -m unittest discover -s tests -v` from this
  directory. Use the live smoke test for viewer transport changes and add
  regression checks for geometry changes that affect count, fit or collision.
