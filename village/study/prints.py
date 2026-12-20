"""Every printed part of the village, as print-ready STL files.

Run from village/:  ../.venv/bin/python -m study.prints

Writes to outputs/:
  house-bodies/  24 house bodies. The side light openings sit over the house
                 board's LEDs, and the wider houses (04, 09, 16, 21) get ribs
                 that centre the board in the floor pocket. House 23 is the
                 finale chapel.
  house-roofs/   24 hollow roofs and the chapel's lantern tower and spire
  base-box/      enclosure and lid for the base board, behind the village
  clusters/square-paving/
                 paving tile for the public square
"""
from math import pi
from pathlib import Path
import json

import trimesh

from .facade import hollow_body, profile_prism, star_profile
from .geometry import box, to_trimesh
from .materials import house_body_filename
from .model import House, Parameters
from .paving import export_paving
from .prototype import make_hollow_roof, make_spire, orient_house_roof, orient_spire

OUTPUTS = Path(__file__).resolve().parents[1] / "outputs"
LAYOUT = OUTPUTS / "clusters/layout.json"

# Base board (electronics/base_board/build_base_board.py), board coordinates with Y down.
BOARD = (110.0, 70.0)
BOARD_HOLES = ((4, 34), (106, 40), (4, 66), (106, 66))
CHAIN_X = (16, 42, 68, 94)          # Push-in terminals J2-J5, wire entry at the Y=70 edge.
XIAO_X = 86.0 + 15.24 / 2           # USB-C at the Y=0 edge.
POWER_Y = 13.5                       # J1 screw terminal, left edge.

WALL, CLEAR, FLOOR, STANDOFF, PCB_T = 2.0, 1.5, 2.0, 5.0, 1.6
ABOVE = 24.0                         # Tallest part: the vertical TO-220 diode, about 19 mm.
LID, LIP, LIP_DEPTH, LID_FIT = 2.0, 1.2, 3.0, .3
TAB = 10.0                           # Shelf screw tabs, keeping the box within the 170 mm plate.

# Delock barrel inlet (drawing 90170), panel-mounted through the left wall:
# M8 x 0.75 thread 8.5 mm long, 2 mm nut and 1 mm lock washer outside. Behind
# the wall the Ø10.3 body runs 9.5 mm and the solder tabs reach 17.1 mm, in a
# pocket left of the board, pointing at J1.
INLET_HOLE = 8.4
INLET_BODY = (10.3, 17.1)
INLET_POCKET = 30.0                  # Pocket between the left wall and the board clearance.
INLET_Z = FLOOR + 8.0                # Axis height: clears the floor inside and the shelf under the nut.


def solid(*bounds):
    return to_trimesh(box(*bounds))


def cylinder(x, y, z0, z1, r):
    c = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=40)
    c.apply_translation((x, y, (z0 + z1) / 2))
    return c


def check(mesh, name):
    if not mesh.is_watertight or not mesh.is_volume or len(mesh.split()) != 1:
        raise ValueError(f"{name}: not a single closed volume")
    if max(mesh.extents) > 180:
        raise ValueError(f"{name}: larger than the 180 mm build volume")
    return mesh


def houses():
    layout = json.loads(LAYOUT.read_text())
    return Parameters(**layout["parameters"]), {h["id"]: House(**h) for h in layout["houses"]}, layout


def export_house_bodies(p, items, out):
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for h in items.values():
        name = house_body_filename(h.id, h.body_filament)
        check(hollow_body(h, p), name).export(out / name)
        files.append(name)
    return files


def export_house_roofs(p, items, out):
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for h in items.values():
        files[f"house-{h.id:02}-roof.stl"] = orient_house_roof(make_hollow_roof(h, p, fit=.35), h.roof)
        if h.spire_h:
            files[f"house-{h.id:02}-spire.stl"] = orient_spire(make_spire(h, p))
    for name, mesh in files.items():
        check(mesh, name).export(out / name)
    return list(files)


def board_to_box(x, y):
    """Board coordinates (Y down) to box coordinates: terminals face -Y (the village)."""
    return WALL + INLET_POCKET + CLEAR + x, WALL + CLEAR + (BOARD[1] - y)


def inlet_y():
    return board_to_box(0, POWER_Y)[1]


def base_box():
    inner_w, inner_d = INLET_POCKET + BOARD[0] + 2 * CLEAR, BOARD[1] + 2 * CLEAR
    outer_w, outer_d = inner_w + 2 * WALL, inner_d + 2 * WALL
    board_bottom = FLOOR + STANDOFF
    board_top = board_bottom + PCB_T
    height = board_top + ABOVE
    shell = trimesh.boolean.difference([
        solid(0, 0, 0, outer_w, outer_d, height),
        solid(WALL, WALL, FLOOR, WALL + inner_w, WALL + inner_d, height + 1),
    ], engine="manifold")

    pieces = [shell]
    pilots = []
    for x, y in BOARD_HOLES:
        bx, by = board_to_box(x, y)
        pieces.append(cylinder(bx, by, FLOOR - .5, board_bottom, 3.25))
        pilots.append(cylinder(bx, by, FLOOR + .6, board_bottom + 1, 1.3))  # M3 self-tapping
    # Screw tabs for fixing the box to the shelf.
    for x0 in (-TAB, outer_w):
        tab = solid(x0, outer_d / 2 - 8, 0, x0 + TAB, outer_d / 2 + 8, 3)
        pieces.append(tab)
        pilots.append(cylinder(x0 + TAB / 2, outer_d / 2, -1, 4, 2.1))

    cuts = list(pilots)
    # Feed wires leave the push-in terminals towards the village.
    for x in CHAIN_X:
        bx, _ = board_to_box(x, 0)
        cuts.append(solid(bx - 7, -1, board_top + 3, bx + 7, WALL + 1, height + 1))
    # USB-C plug overmold to the XIAO, with room for header height tolerances.
    ux, _ = board_to_box(XIAO_X, 0)
    cuts.append(solid(ux - 7, outer_d - WALL - 1, board_top + 7.5, ux + 7, outer_d + 1, board_top + 19.5))
    # Delock inlet through the left wall, level with J1.
    hole = trimesh.creation.cylinder(radius=INLET_HOLE / 2, height=WALL + 2, sections=48)
    hole.apply_transform(trimesh.transformations.rotation_matrix(pi / 2, [0, 1, 0]))
    hole.apply_translation((WALL / 2, inlet_y(), INLET_Z))
    cuts.append(hole)

    body = trimesh.boolean.difference([trimesh.boolean.union(pieces, engine="manifold"), *cuts],
                                      engine="manifold")
    return body, (outer_w, outer_d, height)


def base_lid(size):
    """Printed top face down; the eight-pointed star is engraved into that face."""
    outer_w, outer_d, _ = size
    plate = solid(0, 0, 0, outer_w, outer_d, LID)
    lip_out = (WALL + LID_FIT, outer_w - WALL - LID_FIT, WALL + LID_FIT, outer_d - WALL - LID_FIT)
    x0, x1, y0, y1 = lip_out
    lip = trimesh.boolean.difference([
        solid(x0, y0, LID - .1, x1, y1, LID + LIP_DEPTH),
        solid(x0 + LIP, y0 + LIP, LID - 1, x1 - LIP, y1 - LIP, LID + LIP_DEPTH + 1),
    ], engine="manifold")
    star = to_trimesh(profile_prism(star_profile(0, 16, 8, .45), -.6, .6))
    star.apply_transform(trimesh.transformations.rotation_matrix(pi / 2, [1, 0, 0]))
    star.apply_translation((outer_w / 2, outer_d / 2, 0))
    lid = trimesh.boolean.union([plate, lip], engine="manifold")
    return trimesh.boolean.difference([lid, star], engine="manifold")


def export_base_box(out):
    out.mkdir(parents=True, exist_ok=True)
    body, size = base_box()
    lid = base_lid(size)
    check(body, "base box").export(out / "base-board-box.stl")
    check(lid, "base box lid").export(out / "base-board-lid.stl")
    return size


def main():
    p, items, layout = houses()
    bodies = export_house_bodies(p, items, OUTPUTS / "house-bodies")
    roofs = export_house_roofs(p, items, OUTPUTS / "house-roofs")
    size = export_base_box(OUTPUTS / "base-box")
    export_paving(layout["public_square_paving_mm"], OUTPUTS / "clusters/square-paving")
    print(f"{len(bodies)} house bodies, {len(roofs)} roofs and spires, paving tile")
    print("Base box outer size: {:.0f} x {:.0f} x {:.1f} mm (+{:.0f} mm lid)".format(*size, LID))


if __name__ == "__main__":
    main()
