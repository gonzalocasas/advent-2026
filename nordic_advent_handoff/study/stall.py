"""Two separate solids for the small public-square market stall."""
import json

import trimesh

from .geometry import box, gable, to_trimesh
from .materials import STALL_FILAMENTS, part_record


def make_stall():
    def solid(*bounds):
        return to_trimesh(box(*bounds))

    frame = [
        solid(-15, -9, 0, 15, 9, 2.8),
        solid(-15, -9, 8, 15, -6, 10.6),
        solid(-14, -8, 18.3, 14, 8, 20.2),
    ]
    for x in (-12.6, 12.6):
        for y in (-6.8, 6.8):
            frame.append(solid(x-1.55, y-1.55, 2.4, x+1.55, y+1.55, 18.8))
    body = trimesh.boolean.union(frame, engine="manifold")
    roof = to_trimesh(gable(-17, -11, 20.2, 17, 11, 5.5))
    return {"body": body, "roof": roof}


def export_stall(output):
    output.mkdir(parents=True, exist_ok=True)
    records = []
    for name, mesh in make_stall().items():
        mesh.apply_translation([0, 0, -mesh.bounds[0, 2]])
        filename = f"{name}.stl"
        mesh.export(output / filename)
        records.append(part_record(f"market-stall-{name}", STALL_FILAMENTS[name], file=filename))
    (output / "print-parts.json").write_text(json.dumps(records, indent=2) + "\n")
