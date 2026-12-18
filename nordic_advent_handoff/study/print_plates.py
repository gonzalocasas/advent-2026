"""Pack the village's printable parts into single-filament A1 mini 3MFs."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import trimesh

from .lamp import make_lamp
from .model import House, Parameters
from .prototype import make_house_parts, orient_house_roof
from .paving import make_paving
from .stall import make_stall

BED = 180
DEFAULT_MARGIN = 5
DEFAULT_GAP = 8
ROOF_BRIM = 5
ROOF_BRIM_CLEARANCE = 1
DEFAULT_LAYOUT = Path("outputs/clusters/layout.json")
DEFAULT_OUTPUT = Path("outputs/print-plates")
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
TOL = 1e-6


@dataclass(frozen=True)
class Part:
    name: str
    mesh: trimesh.Trimesh

    @property
    def size(self):
        return tuple(round(float(dimension), 6) for dimension in self.mesh.extents)


@dataclass(frozen=True)
class Placement:
    part: Part
    x: float
    y: float
    rotated: bool

    @property
    def size(self):
        w, d, _ = self.part.size
        return (d, w) if self.rotated else (w, d)


def printable_parts(layout):
    """Read quantities and filament assignments from the layout's print records."""
    grouped = defaultdict(list)
    unassigned = []
    p = Parameters(**layout["parameters"])
    meshes = {}
    for values in layout["houses"]:
        house = House(**values)
        body, roof = make_house_parts(house, p)
        meshes[f"house-{house.id:02}-body"] = body
        meshes[f"house-{house.id:02}-roof"] = orient_house_roof(roof, house.roof)
    if any(row["part_id"].startswith("street-lamp-") for row in layout["print_parts"]):
        meshes.update({f"street-lamp-{name}": mesh for name, mesh in make_lamp().items()})
    if layout.get("public_square_paving_mm"):
        meshes["public-square-paving"] = make_paving(layout["public_square_paving_mm"])
    if any(row["part_id"].startswith("market-stall-") for row in layout["print_parts"]):
        meshes.update({f"market-stall-{name}": mesh for name, mesh in make_stall().items()})

    for row in layout["print_parts"]:
        part_id, filament, quantity = (row[key] for key in ("part_id", "filament_id", "quantity"))
        if filament is None:
            unassigned.append(row)
            continue
        mesh = meshes[part_id]
        if not mesh.is_volume or len(mesh.split()) != 1:
            raise ValueError(f"{part_id} must be a single closed solid")
        mesh.apply_translation(-mesh.bounds[0])
        for index in range(quantity):
            name = part_id if quantity == 1 else f"{part_id}-{index + 1:02}"
            grouped[filament].append(Part(name, mesh))
    return grouped, unassigned


def subtract(free, used):
    """Split one MaxRects free rectangle around a placed rectangle."""
    x0, y0, x1, y1 = free
    u0, v0, u1, v1 = used
    if u0 >= x1 or u1 <= x0 or v0 >= y1 or v1 <= y0:
        return [free]
    sides = [(x0, y0, u0, y1), (u1, y0, x1, y1),
             (x0, y0, x1, v0), (x0, v1, x1, y1)]
    return [rect for rect in sides if rect[2] > rect[0] + TOL and rect[3] > rect[1] + TOL]


def remove_contained(rectangles):
    unique = list(dict.fromkeys(rectangles))
    return [rect for rect in unique if not any(
        other != rect and other[0] <= rect[0] and other[1] <= rect[1]
        and other[2] >= rect[2] and other[3] >= rect[3]
        for other in unique
    )]


def fill_plate(parts, margin, gap, score):
    # The padding lies on each part's right and rear. Allow that padding
    # beyond the usable rectangle so the physical part can reach its edge.
    free = [(margin, margin, BED - margin + gap, BED - margin + gap)]
    plate, remaining = [], []
    for part in parts:
        w, d, height = part.size
        if height > BED:
            raise ValueError(f"{part.name} exceeds the A1 mini build height")
        candidates = []
        for x, y, right, rear in free:
            for width, depth, rotated in ((w, d, False), (d, w, True)):
                padded_w, padded_d = width + gap, depth + gap
                dx, dy = right - x - padded_w, rear - y - padded_d
                if min(dx, dy) >= -TOL:
                    priority = score(dx, dy, (right - x) * (rear - y) - padded_w * padded_d)
                    candidates.append((priority, y, x, rotated, padded_w, padded_d))
        if not candidates:
            remaining.append(part)
            continue
        _, y, x, rotated, width, depth = min(candidates)
        plate.append(Placement(part, x, y, rotated))
        used = (x, y, x + width, y + depth)
        free = remove_contained(piece for rect in free for piece in subtract(rect, used))
    if not plate and remaining:
        raise ValueError(f"{remaining[0].name} cannot fit on an empty plate")
    return plate, remaining


def center(plate):
    x0 = min(slot.x for slot in plate)
    y0 = min(slot.y for slot in plate)
    x1 = max(slot.x + slot.size[0] for slot in plate)
    y1 = max(slot.y + slot.size[1] for slot in plate)
    return [Placement(slot.part, round(slot.x + (BED - x0 - x1) / 2, 6),
                      round(slot.y + (BED - y0 - y1) / 2, 6), slot.rotated)
            for slot in plate]


def pack(parts, margin=DEFAULT_MARGIN, gap=DEFAULT_GAP):
    """Try several sort and fit heuristics, preferring fewer plates and fuller first plates."""
    if not math.isfinite(margin) or not 0 <= margin < BED / 2 or not math.isfinite(gap) or gap < 0:
        raise ValueError("Plate margin and part gap must be finite and fit the bed")
    by_size = (lambda w, d: (w * d, max(w, d)),
               lambda w, d: (max(w, d), min(w, d)),
               lambda w, d: (min(w, d), max(w, d)))
    scores = (lambda dx, dy, area: (min(dx, dy), max(dx, dy)),
              lambda dx, dy, area: (area, min(dx, dy)))
    options = []
    for sort in by_size:
        ordered = sorted(parts, key=lambda part: sort(*part.size[:2]), reverse=True)
        for score in scores:
            remaining = ordered
            plates = []
            while remaining:
                plate, remaining = fill_plate(remaining, margin, gap, score)
                plates.append(plate)
            options.append(sorted(plates, key=len, reverse=True))
    best = min(options, key=lambda option: (len(option), tuple(-len(plate) for plate in option)))
    return [center(plate) for plate in best]


def verify_plate(plate, margin, gap):
    for slot in plate:
        w, d = slot.size
        if min(slot.x, slot.y) < margin - TOL or max(slot.x + w, slot.y + d) > BED - margin + TOL:
            raise ValueError(f"{slot.part.name} is beyond the usable bed")
    for a, b in combinations(plate, 2):
        aw, ad = a.size
        bw, bd = b.size
        separation = max(b.x - a.x - aw, a.x - b.x - bw, b.y - a.y - ad, a.y - b.y - bd)
        if separation < gap - 2 * TOL:
            raise ValueError(f"{a.part.name} and {b.part.name} are too close")


def filament_label(filament):
    return " ".join(filament[key] for key in ("brand", "family", "color"))


def write_3mf(path, plate, filament):
    model = ET.Element("model", {"xmlns": CORE, "unit": "millimeter"})
    ET.SubElement(model, "metadata", name="Title").text = path.stem
    ET.SubElement(model, "metadata", name="Description").text = filament_label(filament)
    resources = ET.SubElement(model, "resources")
    materials = ET.SubElement(resources, "basematerials", id="1")
    ET.SubElement(materials, "base", name=filament_label(filament),
                  displaycolor=filament["preview_hex"].upper() + "FF")
    build = ET.SubElement(model, "build")
    for index, slot in enumerate(plate, start=2):
        obj = ET.SubElement(resources, "object", id=str(index), type="model", name=slot.part.name,
                            partnumber=slot.part.name, pid="1", pindex="0")
        mesh = ET.SubElement(obj, "mesh")
        vertices = ET.SubElement(mesh, "vertices")
        for x, y, z in slot.part.mesh.vertices:
            ET.SubElement(vertices, "vertex", x=f"{x:.7f}", y=f"{y:.7f}", z=f"{z:.7f}")
        triangles = ET.SubElement(mesh, "triangles")
        for a, b, c in slot.part.mesh.faces:
            ET.SubElement(triangles, "triangle", v1=str(a), v2=str(b), v3=str(c))
        if slot.rotated:
            transform = f"0 1 0 -1 0 0 0 0 1 {slot.x + slot.size[0]:.6f} {slot.y:.6f} 0"
        else:
            transform = f"1 0 0 0 1 0 0 0 1 {slot.x:.6f} {slot.y:.6f} 0"
        ET.SubElement(build, "item", objectid=str(index), partnumber=slot.part.name, transform=transform)
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        archive.writestr("3D/3dmodel.model", ET.tostring(model, encoding="utf-8", xml_declaration=True))
        archive.writestr("[Content_Types].xml", """\
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>""")
        archive.writestr("_rels/.rels", """\
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Target="/3D/3dmodel.model" Id="rel0"
   Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>""")


def write_overview(path, manifest):
    """Draw the measured part footprints for a quick packing check."""
    plates = manifest["plates"]
    width, height = 675, 54 + 226 * math.ceil(len(plates) / 3)
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                     height=str(height), viewBox=f"0 0 {width} {height}")
    ET.SubElement(svg, "rect", width=str(width), height=str(height), fill="#f6f4ef")
    labels = ET.SubElement(svg, "g", {"font-family": "Arial, sans-serif", "fill": "#252b29"})
    ET.SubElement(labels, "text", x="23", y="32", **{"font-size": "20"}).text = "Nordic Advent Village · A1 mini print plates"
    for index, plate in enumerate(plates):
        x, y = 23 + 222 * (index % 3), 76 + 226 * (index // 3)
        ET.SubElement(labels, "text", x=str(x), y=str(y - 11), **{"font-size": "13"}).text = (
            f"{Path(plate['file']).stem} · {len(plate['parts'])} parts"
        )
        ET.SubElement(labels, "rect", x=str(x), y=str(y), width=str(BED), height=str(BED),
                      fill="#fff", stroke="#9a9e96")
        for slot in plate["parts"]:
            left, front = slot["xy_mm"]
            w, d = slot["footprint_mm"]
            sx, sy = x + left, y + BED - front - d
            rect = ET.SubElement(labels, "rect", x=str(sx), y=str(sy), width=str(w), height=str(d),
                                 fill=plate["filament"]["preview_hex"], stroke="#635b49", **{"stroke-width": ".6"})
            ET.SubElement(rect, "title").text = slot["id"]
            if min(w, d) >= 17:
                name = slot["id"].split("-")
                label = f"{name[1]} {name[2]}" if name[0] == "house" else "stall"
                ET.SubElement(labels, "text", x=str(sx + w / 2), y=str(sy + d / 2 + 3),
                              **{"font-size": "9", "text-anchor": "middle"}).text = label
    path.write_bytes(ET.tostring(svg, encoding="utf-8"))


def generate(layout_path, output, margin=DEFAULT_MARGIN, gap=DEFAULT_GAP):
    layout = json.loads(layout_path.read_text())
    grouped, unassigned = printable_parts(layout)
    output.mkdir(parents=True, exist_ok=True)
    manifest = {"printer": "Bambu Lab A1 mini", "bed_mm": [BED] * 3, "margin_mm": margin,
                "part_gap_mm": gap, "roof_brim_allowance_mm": ROOF_BRIM,
                "layout": str(layout_path), "unassigned_parts": unassigned, "plates": []}
    with TemporaryDirectory(prefix=".build-", dir=output) as directory:
        staging = Path(directory)
        for filament_id, parts in sorted(grouped.items()):
            filament = layout["filaments"][filament_id]
            slug = filament["color"].lower().replace(" ", "-")
            roofs = [part for part in parts if part.name.startswith("house-") and part.name.endswith("-roof")]
            roof_names = {part.name for part in roofs}
            others = [part for part in parts if part.name not in roof_names]
            batches = [(slug, others, margin, gap)]
            if roofs:
                brim_margin = ROOF_BRIM + ROOF_BRIM_CLEARANCE
                batches = [(slug, roofs, max(margin, brim_margin), max(gap, 2 * brim_margin)),
                           (f"{slug}-accessories", others, margin, gap)]
            for label, batch, edge, spacing in batches:
                for index, plate in enumerate(pack(batch, edge, spacing), start=1):
                    verify_plate(plate, edge, spacing)
                    write_plate(staging, f"{label}-{index:02}.3mf", plate, filament_id, filament, manifest)
        write_overview(staging / "plate-layouts.svg", manifest)
        for path in staging.iterdir():
            path.replace(output / path.name)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def write_plate(staging, filename, plate, filament_id, filament, manifest):
    write_3mf(staging / filename, plate, filament)
    manifest["plates"].append({
        "file": filename, "filament_id": filament_id, "filament": filament,
        "parts": [{"id": slot.part.name, "xy_mm": [slot.x, slot.y],
                   "footprint_mm": list(slot.size), "z_rotation_deg": 90 if slot.rotated else 0}
                  for slot in plate],
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", type=Path, default=DEFAULT_LAYOUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--margin", type=float, default=DEFAULT_MARGIN, help="Minimum bed edge margin in mm")
    parser.add_argument("--gap", type=float, default=DEFAULT_GAP, help="Minimum gap between parts in mm")
    args = parser.parse_args()
    manifest = generate(args.layout, args.output, args.margin, args.gap)
    print(f"Wrote {len(manifest['plates'])} single-filament plates to {args.output}")
    for plate in manifest["plates"]:
        print(f"  {plate['file']}: {len(plate['parts'])} parts ({filament_label(plate['filament'])})")
    for row in manifest["unassigned_parts"]:
        print(f"  Skipped {row['quantity']} × {row['part_id']}: {row.get('material_note', 'no filament assigned')}")


if __name__ == "__main__":
    main()
