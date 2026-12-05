import csv
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

import trimesh

from study.base_station import generate, scene_stations
from study.construction import boards as wood_stock
from study.facade import BAFFLE_WALL, hollow_body
from study.geometry import to_trimesh
from study.model import FRONT_WELL_EXTENSION, SIDE_PICKUP_SIZE, TRAY_HEIGHT, TRAY_CLEARANCE, Parameters, WIRE_HOLE_DIAMETER, front_light_depth, make_layout, wire_slots
from study.prototype import solid_box
from study.topside_tray import LED_RAIL_HEIGHT, SEAT_FLOOR, led_centres, make_tray, tray_filename


ROOT = Path(__file__).resolve().parents[1]
SVG = "{http://www.w3.org/2000/svg}"


class BaseStationChecks(unittest.TestCase):
    def test_nested_trial_has_clearance_for_tray_wiring_and_gift(self):
        p = Parameters()
        h = make_layout(p)[0]
        body,tray,centres = hollow_body(h,p),make_tray(h,p),led_centres(h,p)
        self.assertEqual(body.extents.tolist(),[h.w,h.d,h.wall_h])
        self.assertAlmostEqual(tray.extents[0],h.w-2*(p.wall+TRAY_CLEARANCE),places=5)
        self.assertEqual(len(trimesh.boolean.intersection([body,tray],engine="manifold").faces),0)
        for name,x,y in centres:
            emitter = solid_box(x-1,y-1,SEAT_FLOOR+.1,x+1,y+1,TRAY_HEIGHT+p.floor+1)
            for part in (body,tray):
                self.assertEqual(len(trimesh.boolean.intersection([part,emitter],engine="manifold").faces),0)
        reach = -h.d/2+p.wall+p.light_channel+FRONT_WELL_EXTENSION+2
        floor = TRAY_HEIGHT+p.floor+.1
        gift = solid_box(-25,reach,floor,25,reach+50,floor+60)
        self.assertEqual(len(trimesh.boolean.intersection([body,gift],engine="manifold").faces),0)

    def test_three_trays_and_revised_bodies_fit(self):
        p = Parameters()
        houses = make_layout(p)
        self.assertEqual(Counter(tray_filename(h) for h in houses), {
            "tray-65x68.stl":20, "tray-68x68.stl":2, "tray-69x68.stl":2,
        })
        for width in (65,68,69):
            h = next(h for h in houses if h.w == width)
            tray, body = make_tray(h,p), hollow_body(h,p)
            self.assertAlmostEqual(tray.extents[0],width-2*(p.wall+TRAY_CLEARANCE),places=5)
            self.assertAlmostEqual(tray.extents[1],68-2*(p.wall+TRAY_CLEARANCE),places=5)
            self.assertAlmostEqual(tray.extents[2],SEAT_FLOOR+LED_RAIL_HEIGHT,places=5)
            self.assertEqual(len(trimesh.boolean.intersection([body,tray],engine="manifold").faces),0)
            side_wall = h.w/2-p.wall
            back = -h.d/2+p.wall+front_light_depth(h,p)
            joint = solid_box(-side_wall-.1,back-BAFFLE_WALL+.1,20,
                              side_wall+.1,back-.1,21)
            span = trimesh.boolean.intersection([body,joint],engine="manifold")
            self.assertAlmostEqual(span.volume,joint.volume,places=3)
            for name,x,y in led_centres(h,p):
                rx,ry = (3.47,6) if name == "front" else (6,3.47)
                tape = solid_box(x-rx,y-ry,SEAT_FLOOR+.01,x+rx,y+ry,SEAT_FLOOR+1)
                self.assertEqual(len(trimesh.boolean.intersection([tray,tape],engine="manifold").faces),0)
                bx,by = (1,1) if name=="front" else tuple(dim/2-.1 for dim in SIDE_PICKUP_SIZE)
                beam = solid_box(x-bx,y-by,TRAY_HEIGHT-.1,x+bx,y+by,TRAY_HEIGHT+p.floor+1)
                self.assertEqual(len(trimesh.boolean.intersection([body,beam],engine="manifold").faces),0)
            for x,y in wire_slots(h):
                probe = solid_box(x-1,y-1,-.1,x+1,y+1,SEAT_FLOOR+.1)
                self.assertEqual(len(trimesh.boolean.intersection([tray,probe],engine="manifold").faces),0)

    def test_scene_wire_holes_clear_every_board_and_seam(self):
        p = Parameters()
        houses = make_layout(p)
        board_meshes,trays = scene_stations(houses,p)
        crosspieces = [mesh for mesh in board_meshes if mesh.attributes.get("board_role")=="crosspiece"]
        self.assertEqual([mesh.name for mesh in crosspieces],["B5c","B5d"])
        board_meshes = [to_trimesh(mesh) for mesh in board_meshes]
        self.assertEqual([number for number,_ in trays],list(range(1,25)))
        r = WIRE_HOLE_DIAMETER/2
        for h,(_,mesh) in zip(houses,trays,strict=True):
            self.assertAlmostEqual(to_trimesh(mesh).bounds[1,2],h.body_z(p)+SEAT_FLOOR+LED_RAIL_HEIGHT,places=5)
            for dx,dy in wire_slots(h):
                x,y = h.x+dx,h.y+dy
                layers = []
                for board in wood_stock(p):
                    bx,by,_ = board["origin"]
                    w,d,_ = board["size"]
                    if bx < x < bx+w and by < y < by+d:
                        self.assertGreater(min(x-bx,bx+w-x,y-by,by+d-y),r)
                        layers.append(board)
                under_crosspiece = any(board.get("role")=="crosspiece" for board in layers)
                self.assertEqual(len(layers),1+bool(h.elevation)+under_crosspiece)
                bottom=min(board["origin"][2] for board in layers)
                bore = solid_box(x-1,y-1,bottom-1,x+1,y+1,h.body_z(p))
                for board in board_meshes:
                    overlap = trimesh.boolean.intersection([board,bore],engine="manifold")
                    self.assertEqual(len(overlap.faces),0)

    def test_generated_stls_and_template_match_wire_table(self):
        layout_file = ROOT / "outputs/clusters/layout.json"
        layout = json.loads(layout_file.read_text())
        house = layout["houses"][0]
        with (ROOT / "wiring/wire-holes.csv").open() as stream:
            holes = [row for row in csv.DictReader(stream) if row["house_id"]=="1"]
        self.assertEqual([row["slot"] for row in holes],["IN","OUT"])
        with TemporaryDirectory() as directory:
            root = Path(directory)
            generate(layout_file,root/"base")
            bodies = list((root/"house-bodies").glob("*.stl"))
            trays = list((root/"base/trays").glob("*.stl"))
            self.assertEqual((len(bodies),len(trays)),(24,3))
            beige = {part.name for part in bodies if part.name.endswith("-beige.stl")}
            self.assertEqual(beige,{f"house-{i:02}-body-beige.stl" for i in (6,9,17,23)})
            self.assertEqual(sum(part.name.endswith("-white-oak.stl") for part in bodies),20)
            for path in bodies+trays:
                self.assertTrue(trimesh.load_mesh(path).is_volume,path.name)
            drawing = ET.parse(root/"base/trays/tray-65x68-wood-template.svg")
            circles = drawing.findall(f".//{SVG}circle")
            for circle,row in zip(circles,holes,strict=True):
                self.assertAlmostEqual(float(circle.get("cx"))-65+house["x"],float(row["x_mm"]),delta=.05)
                self.assertAlmostEqual(73-float(circle.get("cy"))+house["y"],float(row["y_mm"]),delta=.05)
                self.assertEqual(2*float(circle.get("r")),WIRE_HOLE_DIAMETER)
