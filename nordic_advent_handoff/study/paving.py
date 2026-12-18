"""One printed paving tile for the floor of the public square, with a tree planter."""
import json
import math

import trimesh

from .geometry import box, radial, to_trimesh
from .materials import PAVING_FILAMENT, part_record

SLAB = 1.2
PAVER_RISE = .8
HEIGHT = SLAB + PAVER_RISE
JOINT = .8
ROWS = 12
COLUMNS = 8

# A wooden planter box in the middle of the square holds a model tree. Its hole
# tapers so a trunk of about 5-6 mm wedges in.
PLANTER_HALF = 8.0      # Box at its foot; PLANTER_TOP_HALF under the rim.
PLANTER_TOP_HALF = 8.0
PLANTER_RISE = 7.0      # Above the pavers.
PLANTER_RIM = 1.2       # Rim band, chamfered underneath at 45 degrees.
RIM_OVERHANG = .6
HOLE_TOP = 6.0          # Diameters.
HOLE_BOTTOM = 4.8
HOLE_FLOOR = 1.0        # Solid tile left under the hole.
PLANTER_TOP = HEIGHT + PLANTER_RISE


def paver_cells(bounds):
    """Running-bond pavers as (x0, y0, x1, y1), with JOINT-wide grooves between them."""
    x0, y0, x1, y1 = bounds
    pitch = (x1-x0)/COLUMNS
    half = JOINT/2
    cells = []
    for row in range(ROWS):
        ya = y0+(y1-y0)*row/ROWS
        yb = y0+(y1-y0)*(row+1)/ROWS
        offset = .5 if row % 2 else 0
        joints = [x0]+[x0+(i+offset)*pitch for i in range(1-int(offset*2), COLUMNS)]+[x1]
        cells.extend((xa+half, ya+half, xb-half, yb-half) for xa, xb in zip(joints, joints[1:]))
    return cells


def planter_center(bounds):
    x0, y0, x1, y1 = bounds
    return (x0+x1)/2, (y0+y1)/2


def make_planter(x, y, z=0.0):
    """Planter box with plank grooves and a rim, standing on the slab top at z + SLAB."""
    foot, top = z+SLAB, z+PLANTER_TOP
    rim = top-PLANTER_RIM
    lip = PLANTER_TOP_HALF+RIM_OVERHANG

    def square(half, height):
        return [(x+sx*half, y+sy*half, height) for sx in (-1, 1) for sy in (-1, 1)]

    body = trimesh.convex.convex_hull(square(PLANTER_HALF, foot)+square(PLANTER_TOP_HALF, rim+.01))
    collar = trimesh.convex.convex_hull(square(PLANTER_TOP_HALF, rim-RIM_OVERHANG)+square(lip, rim)+square(lip, top))
    grooves = []
    for offset in (-2.7, 0, 2.7):
        for along_x in (True, False):
            for side in (-1, 1):
                if along_x:
                    a, b = (x+offset-.25, y+side*(PLANTER_TOP_HALF+1)), (x+offset+.25, y+side*(PLANTER_TOP_HALF-.4))
                else:
                    a, b = (x+side*(PLANTER_TOP_HALF+1), y+offset-.25), (x+side*(PLANTER_TOP_HALF-.4), y+offset+.25)
                grooves.append(to_trimesh(box(min(a[0], b[0]), min(a[1], b[1]), foot+HEIGHT-SLAB,
                                              max(a[0], b[0]), max(a[1], b[1]), rim-RIM_OVERHANG)))
    planter = trimesh.boolean.difference(
        [trimesh.boolean.union([body, collar], engine="manifold"), *grooves], engine="manifold")
    hole = to_trimesh(radial(x, y, [(z+HOLE_FLOOR, HOLE_BOTTOM/2, HOLE_BOTTOM/2),
                                    (top+.5, HOLE_TOP/2+(HOLE_TOP-HOLE_BOTTOM)/2*.5/(top-z-HOLE_FLOOR),
                                     HOLE_TOP/2+(HOLE_TOP-HOLE_BOTTOM)/2*.5/(top-z-HOLE_FLOOR))], 32))
    return planter, hole


def make_paving(bounds):
    """A slab with raised pavers and the planter, in village coordinates with its underside at z = 0."""
    x0, y0, x1, y1 = bounds
    solids = [to_trimesh(box(x0, y0, 0, x1, y1, SLAB+.01))]
    solids.extend(to_trimesh(box(a, b, SLAB, c, d, HEIGHT)) for a, b, c, d in paver_cells(bounds))
    planter, hole = make_planter(*planter_center(bounds))
    tile = trimesh.boolean.union([*solids, planter], engine="manifold")
    return trimesh.boolean.difference([tile, hole], engine="manifold")


def export_paving(bounds, output):
    output.mkdir(parents=True, exist_ok=True)
    mesh = make_paving(bounds)
    mesh.apply_translation(-mesh.bounds[0])
    mesh.export(output/"paving.stl")
    record = part_record("public-square-paving", PAVING_FILAMENT, file="paving.stl")
    (output/"print-parts.json").write_text(json.dumps([record], indent=2)+"\n")
