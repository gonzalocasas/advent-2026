"""Above-deck trial tray for the already printed House 01 body."""

import json

import trimesh

from .base_station import LAYOUT, OUTPUT, TAPE_WIDTH, TAPE_CLEARANCE, station_pickups
from .facade import hollow_body
from .geometry import radial, to_trimesh
from .model import House, Parameters
from .prototype import solid_box


STANDOFF = 6.0
SEAT_FLOOR = 2.4
FEED_X = -9.0
RETURN_X = 20.0
SCREW_X = 10.0
SCREW_Y = 16.0
PAD_NOTCH_DEPTH = 2.0
PAD_NOTCH_HALF_WIDTH = 5.0
ROTATED_SIDE_X = 25.0
ROTATED_RETURN_Y = 1.7


def make_trial_tray(house, parameters, *, rotated_sides=False):
    """Support the body on a flat tray with through-slots and edge-pad access."""
    half_w, half_d = house.w / 2, house.d / 2
    if house.id != 1:
        raise ValueError("This trial tray is laid out for House 01")
    # The front LED's tape extends beyond the wall, so leave a small front lip.
    front_edge = -half_d - 2.5
    pieces = [solid_box(-half_w, front_edge, 0, half_w, half_d, SEAT_FLOOR)]
    half_tape_seat = (TAPE_WIDTH + TAPE_CLEARANCE) / 2
    pickups = station_pickups(house, parameters)
    for index, (_, x, y, _) in enumerate(pickups):
        for direction in (-1, 1):
            if rotated_sides and index:
                center = -ROTATED_SIDE_X if index == 1 else ROTATED_SIDE_X
                edge = center + direction * half_tape_seat
                outside = edge + direction * 1.2
                pieces.append(solid_box(min(edge, outside), y-4, SEAT_FLOOR-.1,
                                        max(edge, outside), y+4, SEAT_FLOOR+1))
                continue
            edge = y + direction * half_tape_seat
            outside = edge + direction * 1.2
            pieces.append(solid_box(max(-half_w, x - 4), max(front_edge, min(edge, outside)), SEAT_FLOOR - .1,
                                    min(half_w, x + 4), min(half_d, max(edge, outside)), SEAT_FLOOR + 1))
    # Four pads at the corners carry the original house floor at +6 mm.
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (half_w - 2), sy * (half_d - 3)
            pieces.append(solid_box(cx-2, cy-3, SEAT_FLOOR-.1, cx+2, cy+3, STANDOFF))

    front_y, side_y = pickups[0][2], pickups[2][2]
    if rotated_sides:
        # The slots sit behind the left DIN and right DOUT pads.
        openings = [solid_box(x-3,ROTATED_RETURN_Y-2.5,-1,x+3,ROTATED_RETURN_Y+2.5,SEAT_FLOOR+.1)
                    for x in (-ROTATED_SIDE_X, ROTATED_SIDE_X)]
    else:
        openings = [solid_box(FEED_X-3,front_y-2.5,-1,FEED_X+3,front_y+2.5,SEAT_FLOOR+.1),
                    solid_box(RETURN_X-3,side_y-2.5,-1,RETURN_X+3,side_y+2.5,SEAT_FLOOR+.1)]
        for side in (-1, 1):
            x0, x1 = sorted((side * (half_w-PAD_NOTCH_DEPTH), side * (half_w+1)))
            # Open the area below the outer solder pads while keeping the seat and rails.
            openings.append(solid_box(x0, side_y-PAD_NOTCH_HALF_WIDTH, -1,
                                      x1, side_y+PAD_NOTCH_HALF_WIDTH, SEAT_FLOOR+.1))
    for x in (-SCREW_X, SCREW_X):
        # A single cutter for the Ø3.2 shank and the 90° flush screw seat.
        profile = [(-1, 1.6, 1.6), (SEAT_FLOOR-1.5, 1.6, 1.6),
                   (SEAT_FLOOR+1, 4.1, 4.1)]
        openings.append(to_trimesh(radial(x, SCREW_Y, profile, sides=32)))
    tray = trimesh.boolean.union(pieces, engine="manifold")
    tray = trimesh.boolean.difference([tray, *openings], engine="manifold")
    if not tray.is_volume or len(tray.split()) != 1:
        raise ValueError("The trial tray must be a single closed solid")
    return tray


def make_rotated_side_body(house, parameters):
    """Open the interior sides and place straight pickups above the tray LEDs."""
    body = hollow_body(house, parameters, side_pickups=False, side_dividers=False)
    y = station_pickups(house, parameters)[1][2]
    pickups = [solid_box(x-1.5,y-4,-1,x+1.5,y+4,parameters.floor+1)
               for x in (-ROTATED_SIDE_X, ROTATED_SIDE_X)]
    body = trimesh.boolean.difference([body, *pickups], engine="manifold")
    if not body.is_volume or len(body.split()) != 1:
        raise ValueError("The rotated-side body must be a single closed solid")
    return body


def main():
    layout = json.loads(LAYOUT.read_text())
    house = House(**next(h for h in layout["houses"] if h["id"] == 1))
    p = Parameters(**layout["parameters"])
    OUTPUT.mkdir(parents=True, exist_ok=True)
    make_trial_tray(house,p).export(OUTPUT / "house-01-topside-trial-tray.stl")
    make_trial_tray(house,p,rotated_sides=True).export(OUTPUT / "house-01-rotated-side-tray.stl")
    make_rotated_side_body(house,p).export(OUTPUT / "house-01-rotated-side-body.stl")


if __name__ == "__main__":
    main()
