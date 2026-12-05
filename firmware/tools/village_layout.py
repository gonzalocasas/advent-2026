"""Expose the viewer's reveal days and finale positions to the firmware."""

import json
from pathlib import Path

Import("env")  # Provided by PlatformIO.

root = Path(env.subst("$PROJECT_DIR"))
layout = json.loads(
    (root / "nordic_advent_handoff/outputs/clusters/layout.json").read_text()
)
order = layout["day_order"]
positions = {house["id"]: house["x"] for house in layout["houses"]}
expected = set(range(1, 25))
if set(order) != expected or len(order) != len(expected) or positions.keys() != expected:
    raise ValueError("The village layout must specify 24 unique houses and reveal days.")

left, right = min(positions.values()), max(positions.values())
rows = [
    f"    {{{order.index(house_id) + 1}, {(positions[house_id] - left) / (right - left):.9f}f}},"
    for house_id in range(1, 25)
]
header = (
    "// Generated from the village layout. Indexed by house ID minus one.\n"
    "#pragma once\n"
    "struct HouseLighting { int revealDay; float position; };\n"
    "constexpr HouseLighting kHouses[] = {\n"
    + "\n".join(rows)
    + "\n};\n"
)
build_dir = Path(env.subst("$BUILD_DIR"))
build_dir.mkdir(parents=True, exist_ok=True)
output = build_dir / "village_layout.h"
if not output.exists() or output.read_text() != header:
    output.write_text(header)
env.Append(CPPPATH=[str(build_dir)])
