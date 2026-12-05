"""Export a plywood drill template and under-deck LED carrier for House 01."""

import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import trimesh

from .facade import light_ports
from .geometry import base_meshes, from_trimesh, terrace_mesh, to_trimesh
from .model import House, Parameters
from .prototype import solid_box

LAYOUT = Path("outputs/clusters/layout.json")
OUTPUT = Path("outputs/base")
SAMPLE_SIZE = 97
TRAY_FLOOR = 2.6
TRAY_HEIGHT = 6.0
SCREW_CENTRES = ((-19, 12), (19, 12))
SCREW_CLEARANCE = 3.2
TAPE_WIDTH = 12.0
TAPE_CLEARANCE = .6


def station_pickups(house, parameters):
    names = ("Front", "Left", "Right")
    diameters = (5, 4, 4)
    return [(name, (x0 + x1) / 2, (y0 + y1) / 2, diameter)
            for name, diameter, (x0, y0, x1, y1) in zip(
                names, diameters, light_ports(house, parameters), strict=True)]


def make_carrier(pickups):
    """Flat carrier with open-ended tape seats and two mounting bosses."""
    tape_half_width = (TAPE_WIDTH + TAPE_CLEARANCE) / 2
    parts = [solid_box(-39, -37, 0, 39, 19, TRAY_FLOOR)]
    for _, x, y, _ in pickups:
        for direction in (-1, 1):
            edge = y + direction * tape_half_width
            outer = edge + direction * 1.3
            parts.append(solid_box(x - 4, min(edge, outer), TRAY_FLOOR - .2,
                                   x + 4, max(edge, outer), TRAY_FLOOR + 1))
    holes = []
    for x, y in SCREW_CENTRES:
        parts.append(solid_box(x - 4, y - 4, TRAY_FLOOR - .2, x + 4, y + 4, TRAY_HEIGHT))
        hole = trimesh.creation.cylinder(radius=SCREW_CLEARANCE / 2, height=TRAY_HEIGHT + 2, sections=32)
        hole.apply_translation((x, y, TRAY_HEIGHT / 2))
        holes.append(hole)
    tray = trimesh.boolean.union(parts, engine="manifold")
    tray = trimesh.boolean.difference([tray, *holes], engine="manifold")
    if not tray.is_volume or len(tray.split()) != 1:
        raise ValueError("The carrier must be a single closed solid")
    return tray


def scene_stations(houses, parameters):
    """Return the deck and named carriers, including provisional rear access openings."""
    deck = [to_trimesh(mesh) for mesh in base_meshes(parameters)]
    terrace = terrace_mesh(houses, parameters)
    if terrace is not None:
        deck.append(to_trimesh(terrace))
    cutters = []
    carriers = []
    shapes = {}
    for house in houses:
        pickups = tuple(station_pickups(house, parameters))
        if pickups not in shapes:
            shapes[pickups] = make_carrier(pickups)
        tray = shapes[pickups].copy()
        surface = house.floor_z(parameters)
        # Use the purchased 9 mm board, including the upper board at rear seats.
        underside = surface - 9
        tray.apply_translation((house.x, house.y, underside - TRAY_HEIGHT))
        carriers.append((house.id, from_trimesh(tray)))
        if house.elevation:
            (x0, y0, z0), (x1, y1, _) = tray.bounds
            cutters.append(solid_box(x0-1,y0-1,z0-10,x1+1,y1+1,underside))
        for _, x, y, diameter in pickups:
            drill = trimesh.creation.cylinder(radius=diameter/2, height=10, sections=24)
            drill.apply_translation((house.x+x, house.y+y, surface-4.5))
            cutters.append(drill)

    boards = []
    for board in deck:
        # Limit the boolean to cutters whose bounds overlap this board.
        nearby = [cut for cut in cutters if (cut.bounds[0] < board.bounds[1]).all()
                  and (board.bounds[0] < cut.bounds[1]).all()]
        if nearby:
            board = trimesh.boolean.difference([board, *nearby], engine="manifold")
        boards.append(from_trimesh(board))
    return boards, carriers


def write_template(path, house, pickups):
    """Top-view drill pattern in physical SVG millimetres, centered on a coupon."""
    width, height = 130, 154
    ox, oy = 65, 76
    svg = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg",
                             "width": f"{width}mm", "height": f"{height}mm",
                             "viewBox": f"0 0 {width} {height}"})
    ET.SubElement(svg, "rect", width=str(width), height=str(height), fill="white")
    labels = ET.SubElement(svg, "g", {"font-family": "sans-serif", "fill": "#202923"})
    drawing = ET.SubElement(svg, "g")
    ink = {"stroke": "#202923", "stroke-width": "0.25", "fill": "none"}

    def label(x, y, message, size=3):
        attributes = {"x": f"{x:g}", "y": f"{y:g}", "font-size": str(size), "text-anchor": "middle"}
        ET.SubElement(labels, "text", attributes).text = message

    def rectangle(w, d, **style):
        ET.SubElement(drawing, "rect", x=f"{ox-w/2:g}", y=f"{oy-d/2:g}",
                      width=f"{w:g}", height=f"{d:g}", **ink, **style)

    def line(x1, y1, x2, y2):
        ET.SubElement(drawing, "line", x1=f"{x1:g}", y1=f"{y1:g}",
                      x2=f"{x2:g}", y2=f"{y2:g}", **ink)

    label(ox, 10, "House 01 · plywood drill template", 5)
    label(ox, 17, "View from above · print at 100% scale")
    rectangle(SAMPLE_SIZE, SAMPLE_SIZE)
    rectangle(house.w, house.d, **{"stroke-dasharray": "1.2 1"})
    for name, x, y, diameter in pickups:
        sx, sy = ox + x, oy - y
        ET.SubElement(drawing, "circle", cx=f"{sx:g}", cy=f"{sy:g}", r=f"{diameter/2:g}", **ink)
        line(sx - 1, sy, sx + 1, sy)
        line(sx, sy - 1, sx, sy + 1)
        label(ox + .72 * x, sy - 4, f"{name} Ø{diameter:g}")
    label(ox, oy - 15, "House footprint")
    label(ox, 121, "FRONT OF SHELF", 3.5)
    line(40, 135, 90, 135)
    line(40, 133, 40, 137)
    line(90, 133, 90, 137)
    label(ox, 142, "Scale check · this line measures 50 mm")
    label(ox, 149, "Carrier screws go in from below. Use the tray as a guide.")
    path.write_bytes(ET.tostring(svg, encoding="utf-8"))


def generate(layout_path, output):
    layout = json.loads(layout_path.read_text())
    parameters = Parameters(**layout["parameters"])
    house = House(**next(row for row in layout["houses"] if row["id"] == 1))
    pickups = station_pickups(house, parameters)
    tray = make_carrier(pickups)
    output.mkdir(parents=True, exist_ok=True)
    tray.export(output / "house-01-led-carrier.stl")
    write_template(output / "house-01-drill-template.svg", house, pickups)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", type=Path, default=LAYOUT)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    generate(args.layout, args.output)
    print(f"Exported the House 01 carrier and drill template to {args.output}")


if __name__ == "__main__":
    main()
