"""Deck holes, house clearances and the generated print and drill files."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

import trimesh

from study import prints
from study.construction import boards as wood_stock
from study.deck import drilled_deck
from study.drill_templates import read_holes
from study.facade import BAFFLE_WALL, hollow_body
from study.geometry import to_trimesh
from study.model import (FRONT_WELL_EXTENSION, PCB_SIZE, WIRE_HOLE_DIAMETER, Parameters,
                         front_light_depth, make_layout, wire_slots)
from study.prototype import solid_box


ROOT = Path(__file__).resolve().parents[1]


class DeckChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = Parameters()
        cls.houses = make_layout(cls.p)

    def test_gift_clears_the_board_pocket_and_light_well(self):
        p = self.p
        h = self.houses[0]
        body = hollow_body(h,p)
        self.assertEqual(body.extents.tolist(),[h.w,h.d,h.wall_h])
        reach = -h.d/2+p.wall+p.light_channel+FRONT_WELL_EXTENSION+2
        floor = h.floor_pocket+p.floor+.1
        gift = solid_box(-25,reach,floor,25,reach+50,floor+60)
        self.assertEqual(len(trimesh.boolean.intersection([body,gift],engine="manifold").faces),0)

    def test_front_divider_joins_both_walls(self):
        p = self.p
        for width in (65,68,69):
            h = next(h for h in self.houses if h.w == width)
            body = hollow_body(h,p)
            side_wall = h.w/2-p.wall
            back = -h.d/2+p.wall+front_light_depth(h,p)
            joint = solid_box(-side_wall-.1,back-BAFFLE_WALL+.1,20,side_wall+.1,back-.1,21)
            span = trimesh.boolean.intersection([body,joint],engine="manifold")
            self.assertAlmostEqual(span.volume,joint.volume,places=3)

    def test_lead_holes_stay_inside_the_house_and_reach_the_board(self):
        r = WIRE_HOLE_DIAMETER/2
        for h in self.houses:
            for x,y in wire_slots(h):
                self.assertLess(abs(x)+r,h.w/2,h.id)
                self.assertLess(abs(y)+r,h.d/2,h.id)
                # The lead's solder pads sit 25 mm from the board centre.
                self.assertLess(abs(abs(x)-25),r,h.id)
                self.assertLess(abs(x)-r,PCB_SIZE[0]/2,h.id)

    def test_lead_holes_clear_every_board_and_seam(self):
        p = self.p
        board_meshes = drilled_deck(self.houses,p)
        crosspieces = [mesh for mesh in board_meshes if mesh.attributes.get("board_role")=="crosspiece"]
        self.assertEqual([mesh.name for mesh in crosspieces],["B5c","B5d"])
        board_meshes = [to_trimesh(mesh) for mesh in board_meshes]
        r = WIRE_HOLE_DIAMETER/2
        for h in self.houses:
            for dx,dy in wire_slots(h):
                x,y = h.x+dx,h.y+dy
                layers = []
                for board in wood_stock(p):
                    bx,by,_ = board["origin"]
                    w,d,_ = board["size"]
                    if bx < x < bx+w and by < y < by+d:
                        self.assertGreater(min(x-bx,bx+w-x,y-by,by+d-y),r,(h.id,board["name"]))
                        layers.append(board)
                under_crosspiece = any(board.get("role")=="crosspiece" for board in layers)
                self.assertEqual(len(layers),1+bool(h.elevation)+under_crosspiece)
                bottom = min(board["origin"][2] for board in layers)
                bore = solid_box(x-r+.5,y-.5,bottom-1,x+r-.5,y+.5,h.body_z(p))
                for board in board_meshes:
                    overlap = trimesh.boolean.intersection([board,bore],engine="manifold")
                    self.assertEqual(len(overlap.faces),0)

    def test_drill_template_lists_every_hole_once(self):
        layout = json.loads((ROOT/"outputs/clusters/layout.json").read_text())
        holes = read_holes(layout)
        self.assertEqual(len(holes),48)
        self.assertEqual({(house,slot) for house,slot,*_ in holes},
                         {(i,slot) for i in range(1,25) for slot in ("IN","OUT")})
        self.assertTrue(all(diameter == WIRE_HOLE_DIAMETER for *_,diameter,_ in holes))
        self.assertTrue(any(crosspiece for *_,crosspiece in holes))

    def test_generated_bodies_and_roofs(self):
        p, items, _ = prints.houses()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            bodies = prints.export_house_bodies(p,items,root/"bodies")
            roofs = prints.export_house_roofs(p,items,root/"roofs")
            self.assertEqual(len(bodies),24)
            self.assertEqual(len(roofs),25)
            self.assertIn("house-23-spire.stl",roofs)
            beige = {name for name in bodies if name.endswith("-beige.stl")}
            self.assertEqual(beige,{f"house-{i:02}-body-beige.stl" for i in (6,9,17,23)})
            for name in bodies:
                self.assertTrue(trimesh.load_mesh(root/"bodies"/name).is_volume,name)


if __name__ == "__main__":
    unittest.main()
