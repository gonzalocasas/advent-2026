"""Village v2 parts for the viewer: house boards, the base board box and the
chain cables under the deck. All coordinates are village millimetres."""
from math import pi

import trimesh

from .geometry import from_trimesh
from .model import PCB_SIDE_LED_X, PCB_SIZE, wire_slots

from v2.prints.build_prints import (BOARD, FLOOR, INLET_BODY, INLET_HOLE, INLET_Z, LID, PCB_T,
                                    STANDOFF, WALL, base_box, base_lid, board_to_box, inlet_y)
from v2.wiring.build_wiring import CHAINS, COLOURS, box_geometry, feed_route, link_route

PCB_WHITE = "#f1f1ea"
HOUSE_PCB = "#c9d6de"   # Cooler than the white deck so the boards read in the viewer.
LED_GLOW = "#ffc93c"
BOX_COLOR = "#59636b"
LID_COLOR = "#6b757d"
INLET_COLOR = "#c9c9c4"
CABLE_Z = 3.0         # Cables lie on the shelf under the deck.
CABLE_RADIUS = 2.2
FRONT_LED_Y = -24.5

# Explode offsets in millimetres. Bodies rise to uncover the house boards,
# which lift a little off the deck; the roofs move clear of the open bodies.
EXPLODE_BODY = (0,0,90)
EXPLODE_BOARD = (0,0,25)
# Front roofs drop forward, below the sight lines into the front bodies.
EXPLODE_ROOF = {"row-1":(0,-165,25),"row-2":(0,120,115)}
EXPLODE_LID = (0,0,70)
EXPLODE_BASE_BOARD = (0,0,32)
SIDE_LED_Y = -6.8


def _box(x0, y0, z0, x1, y1, z1):
    mesh = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    mesh.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return mesh


def _cylinder(x, y, z0, z1, r, sections=24):
    mesh = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=sections)
    mesh.apply_translation((x, y, (z0 + z1) / 2))
    return mesh


def _join(meshes):
    return from_trimesh(trimesh.util.concatenate(meshes))


def house_boards(houses, p):
    """One v2 house board per house, resting on the deck in the body's pocket."""
    boards, leds = [], []
    w, d = PCB_SIZE
    for h in houses:
        z = h.body_z(p)
        boards.append(_box(h.x - w / 2, h.y - d / 2, z, h.x + w / 2, h.y + d / 2, z + 1.6))
        for dx, dy in ((-PCB_SIDE_LED_X, SIDE_LED_Y), (0, FRONT_LED_Y), (PCB_SIDE_LED_X, SIDE_LED_Y)):
            leds.append(_box(h.x + dx - 2.5, h.y + dy - 2.5, z + 1.6, h.x + dx + 2.5, h.y + dy + 2.5, z + 3.2))
    return [(_join(boards), HOUSE_PCB), (_join(leds), LED_GLOW)]


def _base_board_parts():
    """Rough through-hole parts in board coordinates (Y down), as boxes and cylinders."""
    black, green, orange, blue, beige = "#2b2b2b", "#3f8a55", "#e08a2e", "#2f4f8f", "#d9c7a0"
    parts = [
        ("box", (2, 11, 12, 21, 10), green),        # J1 screw terminal
        ("box", (9, 3, 37, 11, 9), black),          # F1 fuse holder
        ("box", (41, 5, 51, 9.5, 19), black),       # D1 TO-220, standing
        ("box", (58.5, 7.5, 69, 25.5, 4), black),   # U1 DIP-14
        ("box", (83, 4, 104, 25.5, 12), "#1d6fb8"),  # XIAO on its headers
        ("box", (90, 1.5, 97, 6, 15), "#c8ccd0"),   # USB-C plug shell
    ]
    parts.append(("cyl", (42.5, 22, 5, 17), blue))   # C1 1000 µF
    for i in range(4):
        cx = 16 + 26 * i
        parts.append(("box", (cx - 6, 58, cx + 6, 70, 10), orange))       # J2-J5 push-in
        parts.append(("cyl", (cx + 7.75, 49, 4, 13), blue))               # C2-C5 470 µF
        parts.append(("box", (cx - 10, 47.5, cx - 2, 50.5, 11), "#d9a521"))  # F2-F5 PTC
    parts.append(("box", (18, 22.8, 30.7, 25.2, 3), beige))  # D2 TVS
    return parts


def base_station(depth):
    """The base board box behind the rear edge, its lid and the board inside.

    Returns (static, board, lid): lists of (mesh, colour)."""
    (x0, y0, _, _), _ = box_geometry({"base": {"depth": depth}})
    body, size = base_box()
    body = body.copy()
    body.apply_translation((x0, y0, 0))
    lid = base_lid(size)
    lid.apply_transform(trimesh.transformations.rotation_matrix(pi, (1, 0, 0)))
    lid.apply_translation((x0, y0 + size[1], size[2] + LID))

    board_z = FLOOR + STANDOFF

    def at(bx, by):
        lx, ly = board_to_box(bx, by)
        return x0 + lx, y0 + ly

    ax, ay = at(0, BOARD[1])
    bx, by = at(BOARD[0], 0)
    board = [(_box(ax, ay, board_z, bx, by, board_z + PCB_T), PCB_WHITE)]
    top = board_z + PCB_T
    for kind, values, colour in _base_board_parts():
        if kind == "box":
            u0, v0, u1, v1, height = values
            (px0, py1), (px1, py0) = at(u0, v0), at(u1, v1)
            board.append((_box(px0, py0, top, px1, py1, top + height), colour))
        else:
            u, v, r, height = values
            px, py = at(u, v)
            board.append((_cylinder(px, py, top, top + height, r), colour))
    static = [(from_trimesh(body), BOX_COLOR), (from_trimesh(_inlet(x0, y0)), INLET_COLOR)]
    by_colour = {}
    for mesh, colour in board:
        by_colour.setdefault(colour, []).append(mesh)
    board = [(_join(meshes), colour) for colour, meshes in by_colour.items()]
    return static, board, [(from_trimesh(lid), LID_COLOR)]


def _inlet(x0, y0):
    """The Delock inlet: body inside the left wall, thread and nut outside."""
    y, z = y0 + inlet_y(), INLET_Z
    diameter, length = INLET_BODY
    parts = [
        trimesh.creation.cylinder(radius=diameter / 2, segment=((x0 + WALL, y, z), (x0 + WALL + length, y, z)),
                                  sections=24),
        trimesh.creation.cylinder(radius=INLET_HOLE / 2 - .3, segment=((x0 - 6.5, y, z), (x0 + WALL, y, z)),
                                  sections=24),
        trimesh.creation.cylinder(radius=6.2, segment=((x0 - 2.5, y, z), (x0, y, z)), sections=6),
    ]
    return trimesh.util.concatenate(parts)


def _pipe(points, radius=CABLE_RADIUS):
    pieces = []
    for a, b in zip(points, points[1:]):
        if sum((u - v) ** 2 for u, v in zip(a, b)) < 1e-6:
            continue
        pieces.append(trimesh.creation.cylinder(radius=radius, segment=(a, b), sections=10))
        pieces.append(trimesh.creation.icosphere(subdivisions=1, radius=radius).apply_translation(b))
    return pieces


def chain_cables(houses, p):
    """The four chains as pipes: feeds from the box, then house to house."""
    by_id = {h.id: h for h in houses}
    holes = {}
    for h in houses:
        (ix, iy), (ox, oy) = wire_slots(h)
        holes[h.id, "IN"] = (h.x + ix, h.y + iy)
        holes[h.id, "OUT"] = (h.x + ox, h.y + oy)
    layout = {"base": {"depth": p.depth}}
    (_, y0, _, _), terminals = box_geometry(layout)
    out = []
    for chain, ids in CHAINS.items():
        pieces = []

        def up(hole_key, z_top):
            x, y = holes[hole_key]
            return [(x, y, CABLE_Z), (x, y, z_top)]

        route = feed_route(chain, layout, holes, terminals)
        tx = terminals[chain]
        terminal_z = FLOOR + STANDOFF + PCB_T + 4
        first = by_id[ids[0]]
        path = [(tx, y0 + 8, terminal_z), (tx, y0 - 6, terminal_z), (tx, p.depth - 8, CABLE_Z)]
        path += [(x, y, CABLE_Z) for x, y in route[1:]]
        path.append(up((first.id, "IN"), first.body_z(p))[1])
        pieces += _pipe(path)
        for a, b in zip(ids, ids[1:]):
            ha, hb = by_id[a], by_id[b]
            flat = [(x, y, CABLE_Z) for x, y in link_route(holes, a, b)]
            path = [up((a, "OUT"), ha.body_z(p))[1], *flat, up((b, "IN"), hb.body_z(p))[1]]
            pieces += _pipe(path, CABLE_RADIUS * .8)
        out.append((_join(pieces), COLOURS[chain]))
    return out
