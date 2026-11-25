import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

import trimesh

from study.base_station import generate


ROOT = Path(__file__).resolve().parents[1]
SVG = "{http://www.w3.org/2000/svg}"


class BaseStationChecks(unittest.TestCase):
    def test_template_matches_house_one_and_under_base_plan(self):
        layout_file = ROOT / "outputs/clusters/layout.json"
        layout = json.loads(layout_file.read_text())
        house = next(row for row in layout["houses"] if row["id"] == 1)
        with (ROOT / "wiring/pixel-centres.csv").open(newline="") as stream:
            positions = [p for p in csv.DictReader(stream) if p["house_id"] == "1"]

        with TemporaryDirectory() as directory:
            output = Path(directory)
            generate(layout_file, output)
            drawing = ET.parse(output / "house-01-drill-template.svg")
            holes = drawing.findall(f".//{SVG}circle")
            self.assertEqual(len(holes), len(positions))
            for hole, position, diameter in zip(holes, positions, (5, 4, 4), strict=True):
                x = float(hole.get("cx")) - 65
                y = 76 - float(hole.get("cy"))
                self.assertAlmostEqual(x + house["x"], float(position["x_mm"]), delta=.05)
                self.assertAlmostEqual(y + house["y"], float(position["y_mm"]), delta=.05)
                self.assertEqual(2 * float(hole.get("r")), diameter)
                self.assertLess(abs(x) + diameter / 2, house["w"] / 2)
                self.assertLess(abs(y) + diameter / 2, house["d"] / 2)

            tray = trimesh.load_mesh(output / "house-01-led-carrier.stl")
            self.assertTrue(tray.is_volume)
            self.assertEqual(len(tray.split()), 1)
            self.assertEqual(tray.euler_number, -2)  # Two screw holes pass through it.
            self.assertEqual(tray.extents.tolist(), [78, 56, 6])
