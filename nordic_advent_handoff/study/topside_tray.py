"""Printable above-deck LED trays shared by houses with the same footprint."""

import trimesh

from .facade import light_ports
from .geometry import box, radial, to_trimesh
from .model import LED_RAIL_WIDTH, LED_SEAT_HALF_WIDTH, WIRE_HOLE_DIAMETER, tray_inset, wire_slots
from .prototype import solid_box


SEAT_FLOOR = 2.4
LED_RAIL_HEIGHT = 1.0
SCREW_X = 10.0
SCREW_Y = 16.0


def led_centres(house, parameters):
    """Local centres in serial data order: left, front, right."""
    front, left, right = light_ports(house, parameters)
    return tuple((name, (x0+x1)/2, (y0+y1)/2)
                 for name, (x0,y0,x1,y1) in zip(("left", "front", "right"), (left,front,right)))


def tray_filename(house):
    return f"tray-{house.w:g}x{house.d:g}.stl"


def make_tray(house, parameters):
    """Screw-optional flat tray with rotated side seats and two wire slots."""
    inset = tray_inset(parameters)
    half_w, half_d = house.w/2-inset, house.d/2-inset
    pieces = [solid_box(-half_w, -half_d, 0, half_w, half_d, SEAT_FLOOR)]
    for name, x, y in led_centres(house,parameters):
        for sign in (-1, 1):
            if name == "front":
                edge = y + sign*LED_SEAT_HALF_WIDTH
                outer = edge + sign*LED_RAIL_WIDTH
                rail = (x-4,min(edge,outer),x+4,max(edge,outer))
            else:
                edge = x + sign*LED_SEAT_HALF_WIDTH
                outer = edge + sign*LED_RAIL_WIDTH
                rail = (min(edge,outer),y-4,max(edge,outer),y+4)
            x0,y0,x1,y1 = rail
            pieces.append(solid_box(x0,y0,SEAT_FLOOR-.1,x1,y1,SEAT_FLOOR+LED_RAIL_HEIGHT))

    half_hole = WIRE_HOLE_DIAMETER / 2
    openings = [solid_box(x-3,y-half_hole,-1,x+3,y+half_hole,SEAT_FLOOR+.1)
                for x,y in wire_slots(house)]
    for x in (-SCREW_X, SCREW_X):
        # A single cutter for the Ø3.2 shank and the 90° flush screw seat.
        profile = [(-1, 1.6, 1.6), (SEAT_FLOOR-1.5, 1.6, 1.6),
                   (SEAT_FLOOR+1, 4.1, 4.1)]
        openings.append(to_trimesh(radial(x, SCREW_Y, profile, sides=32)))
    tray = trimesh.boolean.union(pieces, engine="manifold")
    tray = trimesh.boolean.difference([tray, *openings], engine="manifold")
    if not tray.is_volume or len(tray.split()) != 1:
        raise ValueError("The tray must be a single closed solid")
    return tray



def scene_pixels(houses, params):
    """Placeholder tape and emitter shapes for the assembly views."""
    tape, emitters = [], []
    for house in houses:
        z = house.body_z(params)+SEAT_FLOOR
        for name,dx,dy in led_centres(house,params):
            x,y = house.x+dx,house.y+dy
            rx,ry = (3.47,6) if name == "front" else (6,3.47)
            tape.append(box(x-rx,y-ry,z,x+rx,y+ry,z+1))
            emitters.append(box(x-1.4,y-1.4,z+1,x+1.4,y+1.4,z+2.4))
    if tape:
        for board, emitter in zip(tape[1:],emitters[1:],strict=True):
            tape[0].join(board)
            emitters[0].join(emitter)
        return [(tape[0],"#456c59"), (emitters[0],"#ffdc7c")]
    return []
