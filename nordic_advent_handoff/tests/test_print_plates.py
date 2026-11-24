import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from study.print_plates import CORE, generate


class PrintPlateTests(unittest.TestCase):
    def test_cluster_parts_and_saved_placements(self):
        path = Path(__file__).resolve().parents[1] / "outputs/clusters/layout.json"
        layout = json.loads(path.read_text())
        expected = {}
        for row in layout["print_parts"]:
            name, filament, quantity = row["part_id"], row["filament_id"], row["quantity"]
            if filament is not None:
                for i in range(quantity):
                    expected[name if quantity == 1 else f"{name}-{i + 1:02}"] = filament

        with TemporaryDirectory() as directory:
            output = Path(directory)
            manifest = generate(path, output)
            actual = Counter()
            gap, margin = manifest["part_gap_mm"], manifest["margin_mm"]
            for plate in manifest["plates"]:
                with ZipFile(output / plate["file"]) as file:
                    model = ET.fromstring(file.read("3D/3dmodel.model"))
                self.assertEqual(model.get("unit"), "millimeter")
                objects = {obj.get("id"): obj for obj in model.findall(f"{{{CORE}}}resources/{{{CORE}}}object")}
                items = model.findall(f"{{{CORE}}}build/{{{CORE}}}item")
                parts = {part["id"]: part for part in plate["parts"]}
                self.assertEqual(len(items), len(parts))
                bounds = []
                for item in items:
                    obj = objects[item.get("objectid")]
                    name = obj.get("name")
                    actual[name] += 1
                    self.assertEqual(plate["filament_id"], expected[name])
                    self.assertEqual(obj.get("pid"), "1")
                    matrix = list(map(float, item.get("transform").split()))
                    vertices = obj.findall(f"{{{CORE}}}mesh/{{{CORE}}}vertices/{{{CORE}}}vertex")
                    points = []
                    for vertex in vertices:
                        point = [float(vertex.get(axis)) for axis in "xyz"]
                        points.append([sum(point[i] * matrix[3 * i + j] for i in range(3))
                                       + matrix[9 + j] for j in range(3)])
                    minimum, maximum = list(map(min, zip(*points))), list(map(max, zip(*points)))
                    self.assertAlmostEqual(minimum[2], 0.0, places=6)
                    self.assertLessEqual(maximum[2], 180)
                    for axis in range(2):
                        self.assertAlmostEqual(minimum[axis], parts[name]["xy_mm"][axis], places=5)
                        self.assertAlmostEqual(maximum[axis] - minimum[axis],
                                               parts[name]["footprint_mm"][axis], places=5)
                        self.assertGreaterEqual(minimum[axis], margin - 1e-5)
                        self.assertLessEqual(maximum[axis], 180 - margin + 1e-5)
                    bounds.append((minimum, maximum))
                for (a_min, a_max), (b_min, b_max) in combinations(bounds, 2):
                    separation = max(max(a_min[axis] - b_max[axis], b_min[axis] - a_max[axis])
                                     for axis in range(2))
                    self.assertGreaterEqual(separation, gap - 1e-5)
            self.assertEqual(actual, Counter(expected.keys()))
            self.assertEqual(manifest["unassigned_parts"],
                             [row for row in layout["print_parts"] if row["filament_id"] is None])
            self.assertEqual(json.loads((output / "manifest.json").read_text()), manifest)
