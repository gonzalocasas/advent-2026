"""Fit checks for the v2 house board pocket, the finale house and the base board box."""
import unittest

import trimesh

from study.facade import hollow_body, light_ports
from study.geometry import box, to_trimesh
from study.model import FINALE_HOUSE, PCB_SIDE_LED_X, PCB_SIZE, Parameters, make_layout
from study.prototype import make_hollow_roof, make_spire
from v2.prints import build_prints as prints


def overlap(a, b):
    result = trimesh.boolean.intersection([a, b], engine="manifold")
    return abs(result.volume) if len(result.faces) else 0.0


def board_slab(dx=0.0, dy=0.0):
    w, d = PCB_SIZE
    return to_trimesh(box(-w / 2 + dx, -d / 2 + dy, .2, w / 2 + dx, d / 2 + dy, 1.8))


class HouseBoardPocket(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = Parameters()
        cls.items = make_layout(cls.p)

    def test_board_fits_every_house_and_is_centred(self):
        for h in self.items:
            body = hollow_body(h, self.p, pcb=True)
            self.assertTrue(body.is_volume, h.id)
            self.assertLess(overlap(body, board_slab()), 1e-3, h.id)
            # The board can shift at most the 0.35 mm clearance sideways.
            for dx in (-.6, .6):
                self.assertGreater(overlap(body, board_slab(dx=dx)), 1e-3, (h.id, dx))

    def test_side_openings_sit_over_the_board_leds(self):
        for h in self.items:
            front, left, right = light_ports(h, self.p, pcb=True)
            for (x0, y0, x1, y1), sign in ((left, -1), (right, 1)):
                self.assertAlmostEqual((x0 + x1) / 2, sign * PCB_SIDE_LED_X)
                self.assertAlmostEqual((y0 + y1) / 2, -6.8, places=6)
            self.assertAlmostEqual((front[1] + front[3]) / 2, -24.5, places=6)

    def test_v1_bodies_are_unchanged_without_pcb(self):
        h = next(h for h in self.items if h.id == 4)
        ports = list(light_ports(h, self.p))
        self.assertAlmostEqual((ports[2][0] + ports[2][2]) / 2, h.w / 2 - 9.5)


class FinaleHouse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = Parameters()
        cls.h = next(h for h in make_layout(cls.p) if h.id == FINALE_HOUSE)
        cls.roof = make_hollow_roof(cls.h, cls.p, fit=.35)
        cls.spire = make_spire(cls.h, cls.p)

    def test_parts_are_closed_and_printable(self):
        for mesh in (hollow_body(self.h, self.p), self.roof, self.spire):
            self.assertTrue(mesh.is_watertight and mesh.is_volume)
            self.assertEqual(len(mesh.split()), 1)
            self.assertLessEqual(max(mesh.extents), 180)

    def test_ornamented_parts_survive_stl_export(self):
        # STL stores float32 vertices: tiny slivers between ornaments can tear the mesh.
        import io
        for mesh in (self.roof, self.spire):
            data = trimesh.exchange.stl.export_stl(mesh)
            loaded = trimesh.load(io.BytesIO(data), file_type="stl")
            self.assertTrue(loaded.is_watertight)
            self.assertEqual(len(loaded.split()), 1)

    def test_spire_sits_on_the_ridge_within_its_allowance(self):
        ridge = self.h.wall_h + self.h.roof_h
        self.assertLess(overlap(self.roof, self.spire), 1e-2)
        self.assertLessEqual(self.spire.bounds[1, 2] - ridge, self.h.spire_h)
        # The tower foot meets the roof: its lowest points are below the ridge.
        self.assertLess(self.spire.bounds[0, 2], ridge - 5)

    def test_spigot_keeps_the_tower_in_place(self):
        for shift in ((.6, 0, 0), (-.6, 0, 0), (0, .6, 0), (0, -.6, 0)):
            moved = self.spire.copy()
            moved.apply_translation(shift)
            self.assertGreater(overlap(self.roof, moved), 1e-2, shift)
        # Lifted off its seat, the tower is still caught by the opening.
        raised = self.spire.copy()
        raised.apply_translation((.6, 0, 2))
        self.assertGreater(overlap(self.roof, raised), 1e-2)

    def test_gift_still_fits(self):
        cavity = self.h.cavity(self.p)
        for size, gift in zip(cavity, self.p.gift):
            self.assertGreaterEqual(size, gift + self.p.retrieval)


class BaseBoardBox(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.body, cls.size = prints.base_box()

    def test_board_drops_onto_the_standoffs(self):
        x0, y0 = prints.board_to_box(0, prints.BOARD[1])
        x1, y1 = prints.board_to_box(prints.BOARD[0], 0)
        bottom = prints.FLOOR + prints.STANDOFF
        board = to_trimesh(box(x0, y0, bottom + .01, x1, y1, bottom + prints.PCB_T))
        self.assertLess(overlap(self.body, board), 1e-3)
        lower = to_trimesh(box(x0, y0, bottom - .3, x1, y1, bottom + prints.PCB_T))
        self.assertGreater(overlap(self.body, lower), 1)  # resting on the standoffs

    def test_inlet_screws_through_the_left_wall_into_a_clear_pocket(self):
        diameter, length = prints.INLET_BODY
        y, z = prints.inlet_y(), prints.INLET_Z
        inlet = trimesh.creation.cylinder(radius=diameter / 2 + .3, sections=40, segment=(
            (prints.WALL + .01, y, z), (prints.WALL + length, y, z)))
        self.assertLess(overlap(self.body, inlet), 1e-3)
        thread = trimesh.creation.cylinder(radius=prints.INLET_HOLE / 2 - .05, sections=40, segment=(
            (-1, y, z), (prints.WALL + 1, y, z)))
        self.assertLess(overlap(self.body, thread), 1e-3)
        # Room to bend the leads between the inlet's terminals and J1 at the board edge.
        board_x, _ = prints.board_to_box(0, 0)
        self.assertGreaterEqual(board_x - (prints.WALL + length), 8)
        self.assertGreater(z - diameter / 2, prints.FLOOR)
        self.assertGreater(z, 6.5)  # nut outside clears the shelf
        self.assertLessEqual(self.body.extents[0], 170)  # A1 mini plate with margin

    def test_lid_lip_fits_inside_the_walls(self):
        lid = prints.base_lid(self.size)
        flipped = lid.copy()
        flipped.apply_transform(trimesh.transformations.rotation_matrix(3.141592653589793, [1, 0, 0]))
        flipped.apply_translation((0, self.size[1], self.size[2] + prints.LID))
        self.assertLess(overlap(self.body, flipped), 1e-3)


if __name__ == "__main__":
    unittest.main()
