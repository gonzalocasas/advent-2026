"""Generate the build view and coordinates for the four-cluster LED harness."""
from __future__ import annotations

import csv
from html import escape
import json
from itertools import combinations, pairwise
from pathlib import Path

from .model import House, Parameters, WIRE_HOLE_DIAMETER, wire_slots
from .topside_tray import led_centres, tray_filename


ROOT = Path(__file__).resolve().parents[1]
CLUSTERS = (
    ("West", (1, 2, 6, 15, 14, 13), 95),
    ("Centre-west", (16, 17, 18, 5, 4, 3), 341),
    ("Centre-east", (7, 19, 20, 21, 9, 8), 674),
    ("East", (10, 11, 12, 24, 23, 22), 929),
)
TURNS = {(6, 15): 251, (18, 5): 502, (3, 7): 514, (21, 9): 841, (12, 24): 1090}
BYPASSES = {(13, 16): 178, (8, 10): 136}
DATA_LANES = {"row-1": 126, "row-2": 191}
POWER_LANES = {"row-1": 114, "row-2": 206}
BAY = (521, 88, 658, 158)
INLET_X = 593


def rounded(point):
    return tuple(round(value, 1) for value in point)


def sockets(house):
    return tuple(rounded((house.x+x,house.y+y)) for x,y in wire_slots(house))


def data_route(a, b, start, end, lane_offset=0):
    edge = a.id, b.id
    ax, ay = start
    bx, by = end
    if a.band == b.band:
        lane = BYPASSES.get(edge, DATA_LANES[a.band]) + lane_offset
        return [start, (ax, lane), (bx, lane), end]
    x = TURNS[edge]
    start_lane = 132 if edge == (3, 7) else DATA_LANES[a.band]
    return [start, (ax,start_lane), (x,start_lane),
            (x,DATA_LANES[b.band]), (bx,DATA_LANES[b.band]), end]


def shares_segment(points, other):
    for (a,b),(c,d) in ((ab,cd) for ab in pairwise(points) for cd in pairwise(other)):
        for axis in (0,1):
            if a[axis] == b[axis] == c[axis] == d[axis]:
                along = 1-axis
                if max(min(a[along],b[along]),min(c[along],d[along])) < min(
                    max(a[along],b[along]),max(c[along],d[along])
                ):
                    return True
    return False


def route_length(points):
    return sum(abs(a - c) + abs(b - d) for ((a, b), (c, d)) in pairwise(points))


def data_crossings(routes):
    """Find crossings between cable runs for the drawing's bridge marks."""
    segments = [(i, a, b) for i, (_, _, _, points) in enumerate(routes)
                for a, b in pairwise(points)]
    for (i, a, b), (j, c, d) in combinations(segments, 2):
        if i == j or (a[0] == b[0]) == (c[0] == d[0]):
            continue
        if a[1] == b[1]:
            a, b, c, d = c, d, a, b
        x, y = a[0], c[1]
        if min(a[1], b[1]) < y < max(a[1], b[1]) and min(c[0], d[0]) < x < max(c[0], d[0]):
            yield x, y


def plan(layout):
    houses = {item["id"]: House(**item) for item in layout["houses"]}
    params = Parameters(**layout["parameters"])
    chain = [number for _, ids, _ in CLUSTERS for number in ids]
    branch = {number: i for i, (_, ids, _) in enumerate(CLUSTERS, 1) for number in ids}
    contacts, pixels = {}, []
    for i, number in enumerate(chain):
        house = houses[number]
        contacts[number] = sockets(house)
        for j,(name,dx,dy) in enumerate(led_centres(house,params)):
            x,y = rounded((house.x+dx,house.y+dy))
            pixels.append((number,branch[number],i*3+j,name,x,y,house.elevation))
    first_x, first_y = contacts[chain[0]][0]
    first = [(521, 139), (first_x, 139), (first_x, first_y)]
    edges = list(pairwise(chain))
    paths = {("XIAO",chain[0]):first}
    # Reserve the cross-row corridors first. Reverse row runs share horizontal
    # spans when DIN must stay at the left slot, so give them separate lanes.
    for a,b in edges:
        if houses[a].band != houses[b].band:
            paths[a,b] = data_route(houses[a],houses[b],contacts[a][1],contacts[b][0])
    for a,b in edges:
        if (a,b) in paths:
            continue
        for offset in (0,5,-5,10,-10,15,-15):
            candidate = data_route(houses[a],houses[b],contacts[a][1],contacts[b][0],offset)
            if not any(shares_segment(candidate,other) for other in paths.values()):
                paths[a,b] = candidate
                break
        else:
            raise ValueError(f"No separate data lane for {a} → {b}")
    routes = [("XIAO",chain[0],"D0",first)]
    for a,b in edges:
        connector = f"D{branch[a]}" if branch[a] != branch[b] else ""
        routes.append((a,b,connector,paths[a,b]))
    # Each cluster has an independent home run and two rails covering its two rows.
    feeds = []
    for i, (_, ids, x) in enumerate(CLUSTERS, 1):
        y = 149 if i in (1, 3) else 154
        bay_x = BAY[0] if x < BAY[0] else BAY[2]
        home = [(bay_x, y), (x, y)]
        rails = []
        for row, lane in POWER_LANES.items():
            seats = [(n, contacts[n][0]) for n in ids if houses[n].band == row]
            limits = [x, *(sx for _, (sx, _) in seats)]
            rails.append(([(min(limits), lane), (max(limits), lane)], seats))
        feeds.append((i, home, x, rails))
    return houses, contacts, pixels, routes, feeds


def diagram(layout, design):
    houses, contacts, pixels, routes, feeds = design
    width, depth = (layout["base"][k] for k in ("width", "depth"))
    paper, ink, red, blue, purple, amber = "#f2f5f4", "#263942", "#bd3d48", "#176e90", "#7550a6", "#dea546"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="683" viewBox="0 0 1320 683" role="img" aria-labelledby="title desc">',
           '<title id="title">Nordic Advent Village underside cable routing</title>',
           '<desc id="desc">Plan view through deck with four fused house power branches, one data chain, 24 house stations, 72 LED seats and 48 wire-hole centers.</desc>']

    def rect(x, y, w, h, fill, border="none", radius=0):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{border}"/>')

    def path(points, color, thickness=2.6):
        for (x0, y0), (x1, y1) in pairwise(points):
            assert x0 == x1 or y0 == y1
            rect(min(x0, x1)-thickness/2, min(y0, y1)-thickness/2,
                 abs(x0-x1)+thickness, abs(y0-y1)+thickness, color, radius=thickness/2)

    def text(x, y, content, size=14, color=ink, weight=400):
        out.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(content)}</text>')

    def dot(x, y, radius, fill, stroke="none"):
        out.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" stroke="{stroke}"/>')

    def tag(x, y, label, color):
        rect(x-13, y-9, 26, 18, color, radius=4)
        text(x-8, y+4, label, 10, "#fff", 700)

    rect(0, 0, 1320, 683, paper)
    text(47, 53, "Nordic Advent Village", 33, weight=700)
    text(49, 82, f"Cable routing beneath the base  ·  {width:g} × {depth:g} mm  ·  View through deck", 17)
    for x, color, label in ((49, red, "Fused +5 V / GND pair"), (300, blue, "Data / GND pair"),
                            (530, purple, "Optional garland feed"), (749, amber, "Pixel light pickup")):
        path([(x, 111), (x+22, 111)], color, 4)
        text(x+30, 116, label)
    crosspiece_fill = "#ead7bc"
    rect(1018, 104, 22, 13, crosspiece_fill, "#ad8a5b")
    text(1048, 116, "Underside crosspiece", 14)
    ox, oy = 70, 169
    out.append(f'<g transform="translate({ox} {oy})">')
    text(0, -12, "BACK", 13, weight=700)
    text(0, depth+23, "FRONT · X/Y origin", 13, weight=700)
    text(width-77, depth+23, "X → EAST", 13, weight=700)

    def xy(point):
        x, y = point
        return x, depth-y

    def route(points, color, thickness=2.6):
        path([xy(point) for point in points], color, thickness)

    def footprint(x0, y0, x1, y1, fill, stroke, radius=0):
        rect(x0, depth-y1, x1-x0, y1-y0, fill, stroke, radius)

    footprint(0, 0, width, depth, "#fff", "#99adaf", 4)
    rear = layout["rear_terrace"]["deck_start_y"]
    footprint(1, rear, width-1, depth-1, "#eaf0f1", "none")
    square = layout["public_square_bounds_mm"]
    footprint(*square, "#f3eee6", "none")
    for board in layout.get("wood_boards", ()):
        if board.get("role") == "crosspiece":
            x, y, _ = board["origin"]
            w, d, _ = board["size"]
            footprint(x, y, x+w, y+d, crosspiece_fill, "#ad8a5b")
            text(x+w/2-13, 14, board["name"], 12, weight=700)
    for house in houses.values():
        footprint(house.x-house.w/2, house.y-house.d/2, house.x+house.w/2, house.y+house.d/2,
                  "#fcfcfb", "#b7c6c6", 4)

    # Power trunk, branch pairs and fixed branch labels.
    route([(INLET_X, depth), (INLET_X, BAY[3])], red, 5)
    tag(INLET_X, 1, "J0", ink)
    text(INLET_X+18, 12, "Delock inlet", 13, weight=700)
    for i, home, x, rails in feeds:
        route(home, red, 2.5)
    for i, home, x, rails in feeds:
        for _, other_home, _, _ in feeds:
            (a, y), (b, _) = other_home
            if min(a, b) < x < max(a, b):
                route([(x, y-4), (x, y+4)], "#f8faf9", 5.5)
        route([(x, POWER_LANES["row-1"]), (x, POWER_LANES["row-2"])], red)
        for line, seats in rails:
            route(line, red)
            for _, (sx, sy) in seats:
                route([(sx, line[0][1]), (sx, sy)], red, 1.9)
            dot(*xy((x, line[0][1])), 2.8, red)
        tag(x, depth-home[1][1], f"P{i}", red)

    # Halo under the data pair makes crossings with the lower power layer readable.
    connector_positions = {"D0": (435, 139), "D1": (270, 178), "D2": (514, 169), "D3": (817, 136)}
    for _, _, _, points in routes:
        route(points, "#f8faf9", 5.3)
        route(points, blue, 2.5)
    for x, y in data_crossings(routes):
        route([(x, y-4), (x, y+4)], "#f8faf9", 5.3)
        route([(x, y-5), (x, y+5)], blue, 2.5)
    for tag_name, point in connector_positions.items():
        tag(*xy(point), tag_name, blue)

    footprint(*BAY, "#283d45", "#1a3138", 5)
    # Signal and feed pads remain visible along the bay boundaries.
    dot(*xy((521, 139)), 3.3, blue, "#fff")
    for _, home, _, _ in feeds:
        dot(*xy(home[0]), 3.3, red, "#fff")
    dot(*xy((INLET_X, BAY[3])), 3.2, red, "#fff")
    text(532, depth-141, "SERVICE BAY", 13, "#fff", 700)
    text(532, depth-123, "F0 · F1–F4", 11, "#fff")
    text(532, depth-109, "XIAO ESP32S3", 10, "#fff")
    text(532, depth-97, "Level shifter", 10, "#fff")
    route([(INLET_X, BAY[1]), (INLET_X, 75)], purple, 1.8)
    dot(*xy((INLET_X, BAY[1])), 3, purple, "#fff")
    text(INLET_X+7, depth-74, "AUX", 10, purple, 700)

    for number, _, _, name, x, y, _ in pixels:
        dot(*xy((x, y)), 3.2, amber, "#946028")
        if number == 1:
            text(x+5, depth-y+3, name[0].upper(), 9, "#8a5c27", 700)
    for number, house in houses.items():
        sx, sy = contacts[number][0]
        for name,(x,y) in zip(("IN","OUT"),contacts[number],strict=True):
            dot(*xy((x, y)), 3.5, "#fff", blue)
            if number == 1:
                text(x+5,depth-y+4,name,9,blue,700)
        dot(*xy((sx, sy)), 1.8, red)
        ly = depth-house.y+2
        text(house.x-9, ly, f"{number:02}", 15, weight=700)
    route([(1080, 285), (1080, 308)], ink, 1.3)
    out.append('<path d="M 1077,18 L 1080,11 L 1083,18 Z" fill="#263942"/>')
    text(1061, 27, "Y", 13, weight=700)
    out.append("</g>")

    # Drawing notes stay outside the plan and retain the 1-unit-per-mm coordinate mapping.
    y = 555
    for x, heading, lines in [
        (48, "Power connectors P1–P4", ("Each disconnects one separately fused cluster.",
                                     "Run a pair from the bay and split it into two row rails.")),
        (458, "Data connectors D0–D3", ("D0: shifter → House 01 IN · D2/GPIO3.",
                                      "Each tray: IN → left → front → right → OUT.")),
        (863, "Cable crossings", ("Keep pairs clipped on separate levels at crossings.",
                                 "Leave the service bay accessible for testing.")),
    ]:
        text(x, y, heading, 16, weight=700)
        for dy, line in zip((24, 45), lines, strict=True):
            text(x, y+dy, line, 13)
    text(48, 643, "Transfer dimensions from the front-left datum. Mirror this view when working from the underside. Open circles are wire bores. Amber dots are LED positions.", 14)
    text(48, 665, "Drill overlapping wire bores through the crosspieces. Support the base high enough to leave room for wires underneath both crosspieces.", 14)
    out.append("</svg>")
    return "\n".join(out) + "\n"


def write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def route_coordinates(points):
    return " → ".join(f"({x:.1f}, {y:.1f})" for x, y in points)


def power_routes(feeds, depth):
    yield "Inlet", "J0 to service bay", [(INLET_X, depth), (INLET_X, BAY[3])]
    for i, home, x, rails in feeds:
        yield f"F{i}", "Bay to cluster plug", home
        for name, (rail, seats) in zip(("Front", "Rear"), rails, strict=True):
            y = rail[0][1]
            yield f"F{i}", f"Plug to {name.lower()} rail", [home[-1], (x, y)]
            yield f"F{i}", f"{name} rail", rail
            for number, (sx, sy) in seats:
                yield f"F{i}", f"House {number:02} tap", [(sx, y), (sx, sy)]
    yield "AUX", "Optional garland connector", [(INLET_X, BAY[1]), (INLET_X, 75)]


def main():
    layout = json.loads((ROOT / "outputs/clusters/layout.json").read_text())
    design = plan(layout)
    houses, contacts, pixels, routes, feeds = design
    out = ROOT / "wiring"
    (out / "base-harness.svg").write_text(diagram(layout, design), encoding="utf-8")
    write_csv(
        out / "pixel-centres.csv",
        ("house_id", "power_cluster", "pixel_index", "pickup", "x_mm", "y_mm", "deck_rise_mm"),
        pixels,
    )
    write_csv(
        out / "wire-holes.csv",
        ("house_id","slot","x_mm","y_mm","nominal_diameter_mm","tray"),
        ((number,name,x,y,WIRE_HOLE_DIAMETER,tray_filename(houses[number]))
         for number in sorted(houses) for name,(x,y) in zip(("IN","OUT"),contacts[number],strict=True)),
    )
    write_csv(
        out / "data-routes.csv",
        ("from", "to", "disconnect", "flat_route_mm", "route_xy_mm"),
        ((a, b, label, round(route_length(points), 1), route_coordinates(points))
         for a, b, label, points in routes),
    )
    write_csv(
        out / "power-routes.csv", ("feed", "section", "flat_route_mm", "route_xy_mm"),
        ((name, section, round(route_length(points), 1), route_coordinates(points))
         for name, section, points in power_routes(feeds, layout["base"]["depth"])),
    )


if __name__ == "__main__":
    main()
