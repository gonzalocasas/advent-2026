"""Wiring drawings and cable list for village v2.

Run from nordic_advent_handoff:  ../.venv/bin/python -m v2.wiring.build_wiring

Writes to v2/wiring/:
  chains-plan.svg   plan view through the deck: the four chains, their feeds
                    from the base board box and every lead between houses
  connections.svg   connection diagram from the power adapter to the last house
  cables.csv        every cable run with its length and what it is made from
"""
import csv
import json
from html import escape
from itertools import pairwise
from pathlib import Path

from v2.prints.build_prints import CHAIN_X, base_box, board_to_box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LAYOUT = ROOT / "outputs/clusters/layout.json"
HOLES = ROOT / "wiring/wire-holes.csv"

CHAINS = {
    "A": (13, 14, 15, 16, 17, 18),
    "B": (1, 2, 6, 3, 4, 5),
    "C": (7, 19, 20, 21, 22, 23, 24),
    "D": (8, 9, 10, 11, 12),
}
PINS = {"A": "D0", "B": "D1", "C": "D2", "D": "D3"}
COLOURS = {"A": "#176e90", "B": "#bd3d48", "C": "#7550a6", "D": "#b07a12"}
INK, MUTED, PAPER, LINE = "#1c2e39", "#5a6b75", "#f4f6f5", "#b7c6c6"

LEAD = 100            # SparkFun CAB-14575: each half is about 10 cm of 20 AWG.
DROP = 25             # Down through the 9 mm deck into the 15 mm wiring space.
BOX_GAP = 10          # Box front wall behind the base's rear edge.
BOX_CENTRE_X = 575    # Board centred on X590 behind the old service bay (X521-658); the inlet pocket extends left.
FEED_EXTRA = 60 + 100  # Inside the box to the terminal, plus slack.
# Lanes under the deck for each feed: Y of the cross run, chosen to keep them apart.
FEED_LANES = {"A": 282, "B": 150, "C": 266, "D": 120}


def load():
    layout = json.loads(LAYOUT.read_text())
    holes = {}
    for row in csv.DictReader(HOLES.open()):
        holes[int(row["house_id"]), row["slot"]] = (float(row["x_mm"]), float(row["y_mm"]))
    return layout, holes


def box_geometry(layout):
    _, (w, d, _) = base_box()
    x0 = BOX_CENTRE_X - w / 2
    y0 = layout["base"]["depth"] + BOX_GAP
    terminals = {c: x0 + board_to_box(x, 0)[0] for c, x in zip(CHAINS, CHAIN_X)}
    return (x0, y0, w, d), terminals


def manhattan(points):
    return sum(abs(a - c) + abs(b - d) for (a, b), (c, d) in pairwise(points))


def feed_route(chain, layout, holes, terminals):
    tx = terminals[chain]
    hx, hy = holes[CHAINS[chain][0], "IN"]
    lane = FEED_LANES[chain]
    return [(tx, layout["base"]["depth"] + BOX_GAP), (tx, lane), (hx, lane), (hx, hy)]


def link_route(holes, a, b):
    (x1, y1), (x2, y2) = holes[a, "OUT"], holes[b, "IN"]
    return [(x1, y1), (x1, (y1 + y2) / 2), (x2, (y1 + y2) / 2), (x2, y2)]


def round_up(value, step=50):
    return int(-(-value // step) * step)


def cables(layout, holes, terminals):
    rows = []
    for chain, houses in CHAINS.items():
        run = manhattan(feed_route(chain, layout, holes, terminals)) + DROP
        cut = round_up(run + FEED_EXTRA)
        rows.append({
            "chain": chain, "step": 0, "from": f"Base board {chain} ({PINS[chain]})",
            "to": f"House {houses[0]:02} IN", "run_mm": round(run), "cut_mm": cut,
            "made_from": f"{cut} mm 3-core cable, female lead half spliced on at the house end",
        })
        for step, (a, b) in enumerate(pairwise(houses), 1):
            run = manhattan(link_route(holes, a, b)) + 2 * DROP
            if run <= 2 * LEAD - 40:
                made = "House leads plug together directly"
            else:
                made = "House leads plus one spare lead pair as an extension"
            rows.append({"chain": chain, "step": step, "from": f"House {a:02} OUT",
                         "to": f"House {b:02} IN", "run_mm": round(run), "cut_mm": "",
                         "made_from": made})
    return rows


class Svg:
    def __init__(self, width, height, title, description):
        self.width, self.height = width, height
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="desc">{escape(description)}</desc>',
            f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
        ]

    def rect(self, x, y, w, h, fill="#fff", stroke=LINE, radius=4, width=1.4, dash=None):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{radius}" '
                          f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"{extra}/>')

    def text(self, x, y, content, size=14, color=INK, weight=400, anchor="start"):
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial, Helvetica, sans-serif" '
                          f'font-size="{size}" font-weight="{weight}" fill="{color}" '
                          f'text-anchor="{anchor}">{escape(str(content))}</text>')

    def line(self, points, color, width=3, dash=None):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        d = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        self.parts.append(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
                          f'stroke-linejoin="round" stroke-linecap="round"{extra}/>')

    def circle(self, x, y, r, fill, stroke="none", width=1.4):
        self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" '
                          f'stroke="{stroke}" stroke-width="{width}"/>')

    def save(self, path):
        path.write_text("\n".join(self.parts + ["</svg>"]) + "\n", encoding="utf-8")


def plan_svg(layout, holes, box, terminals, rows):
    width, depth = layout["base"]["width"], layout["base"]["depth"]
    scale, ox, oy = 1.2, 60, 170
    svg = Svg(1440, 800, "Nordic Advent Village v2: chains under the deck",
              "Plan view through the deck. Four chains of house boards, each fed from "
              "its own terminal on the base board box behind the base.")

    def p(x, y):  # Plan coordinates: Y towards the back, drawn upwards.
        return ox + x * scale, oy + (depth + 120 - y) * scale

    def box_mm(x0, y0, x1, y1, **style):
        (ax, ay), (bx, by) = p(x0, y1), p(x1, y0)
        svg.rect(ax, ay, bx - ax, by - ay, **style)

    svg.text(60, 50, "Nordic Advent Village v2 · chains under the deck", 28, weight=700)
    svg.text(60, 78, "Plan view through the deck, seen from above. Each house's OUT lead plugs into "
             "the next house's IN lead under the deck.", 15, MUTED)
    for i, chain in enumerate(CHAINS):
        x, y = 60 + (i % 2) * 420, 108 + (i // 2) * 24
        svg.line([(x, y), (x + 30, y)], COLOURS[chain], 5)
        houses = " → ".join(f"{h:02}" for h in CHAINS[chain])
        svg.text(x + 40, y + 5, f"{chain} · {PINS[chain]} · {houses}", 14, weight=700)

    box_mm(0, 0, width, depth, fill="#fff", stroke="#99adaf")
    box_mm(1, layout["rear_terrace"]["deck_start_y"], width - 1, depth - 1, fill="#eaf0f1", stroke="none")
    for board in layout.get("wood_boards", ()):
        if board.get("role") == "crosspiece":
            x, y, _ = board["origin"]
            w, d, _ = board["size"]
            box_mm(x, y, x + w, y + d, fill="#ead7bc", stroke="#ad8a5b", radius=0)
    for h in layout["houses"]:
        box_mm(h["x"] - h["w"] / 2, h["y"] - h["d"] / 2, h["x"] + h["w"] / 2, h["y"] + h["d"] / 2,
               fill="#fcfcfb", stroke=LINE)
        cx, cy = p(h["x"], h["y"] + 6)
        svg.text(cx, cy, f"{h['id']:02}", 20, MUTED, 700, "middle")
    sx, sy = p(0, -14)
    svg.text(sx, sy, "FRONT", 13, weight=700)
    sx, sy = p(0, depth + 6)
    svg.text(sx, sy, "BACK · rear edge", 13, weight=700)
    sx, sy = p(width, -14)
    svg.text(sx, sy, "X → EAST", 13, weight=700, anchor="end")

    for chain, houses in CHAINS.items():
        colour = COLOURS[chain]
        svg.line([p(*pt) for pt in feed_route(chain, layout, holes, terminals)], colour, 4)
        for a, b in pairwise(houses):
            svg.line([p(*pt) for pt in link_route(holes, a, b)], colour, 3)
    for (house, slot), (x, y) in holes.items():
        chain = next(c for c, hs in CHAINS.items() if house in hs)
        cx, cy = p(x, y)
        if slot == "IN":
            svg.circle(cx, cy, 6, "#fff", COLOURS[chain], 2.2)
        else:
            svg.circle(cx, cy, 6, COLOURS[chain])

    x0, y0, w, d = box
    box_mm(x0, y0, x0 + w, y0 + d, fill="#fff", stroke=INK, width=2)
    cx, cy = p(x0 + w / 2, y0 + d / 2 + 4)
    svg.text(cx, cy, "Base board box", 14, weight=700, anchor="middle")
    cx, cy = p(x0 + w / 2, y0 + d / 2 - 12)
    svg.text(cx, cy, "USB-C and power at the back", 11, MUTED, anchor="middle")
    for chain, tx in terminals.items():
        cx, cy = p(tx, y0)
        svg.rect(cx - 9, cy - 16, 18, 16, COLOURS[chain], COLOURS[chain], 2)
        svg.text(cx, cy - 4, chain, 12, "#fff", 700, "middle")

    feeds = {r["chain"]: r for r in rows if r["step"] == 0}
    long_links = [r for r in rows if r["step"] and "extension" in r["made_from"]]
    ky = 712
    svg.circle(70, ky - 5, 6, "#fff", INK, 2.2)
    svg.text(84, ky, "IN hole (male lead)", 13)
    svg.circle(250, ky - 5, 6, INK)
    svg.text(264, ky, "OUT hole (female lead)", 13)
    svg.rect(450, ky - 13, 22, 12, "#ead7bc", "#ad8a5b", 0)
    svg.text(480, ky, "Underside crosspiece", 13)
    svg.text(70, ky + 30, "Feed cut lengths: " + " · ".join(
        f"{c} {feeds[c]['cut_mm']} mm" for c in CHAINS) + ". All other links are under 20 cm: "
        "the two 10 cm house leads plug straight together.", 13)
    for r in long_links:
        svg.text(70, ky + 52, f"Exception: {r['from']} → {r['to']}, {r['run_mm']} mm. "
                 "Add one spare lead pair between them as an extension.", 13, COLOURS[r["chain"]], 700)
    svg.save(HERE / "chains-plan.svg")


def connections_svg(rows):
    hx0, hw, hgap = 1000, 82, 18
    longest = max(len(houses) for houses in CHAINS.values())
    width = max(1660, hx0 + longest * (hw + hgap) + 40)
    svg = Svg(width, 1010, "Nordic Advent Village v2: connections",
              "Power adapter, Delock inlet and base board box, then four chains of "
              "house boards joined by JST-SM leads.")
    svg.text(50, 54, "Nordic Advent Village v2 · connections", 28, weight=700)
    svg.text(50, 82, "Each chain is a 3-wire run: +5 V, GND and DATA. Male JST-SM at every house IN, "
             "female at every OUT. Nothing joins one chain to another.", 15, MUTED)

    # Supply and base board.
    svg.rect(50, 130, 170, 70, "#fff", INK)
    svg.text(135, 160, "RS PRO adapter", 14, weight=700, anchor="middle")
    svg.text(135, 180, "5 V · 8 A", 13, MUTED, anchor="middle")
    svg.line([(220, 165), (270, 165)], "#ba2e42", 4)
    svg.rect(270, 130, 150, 70, "#fff", INK)
    svg.text(345, 160, "Delock 90174", 14, weight=700, anchor="middle")
    svg.text(345, 180, "panel inlet", 13, MUTED, anchor="middle")
    svg.line([(420, 165), (470, 165)], "#ba2e42", 4)
    svg.text(445, 155, "2 wires", 11, MUTED, anchor="middle")

    svg.rect(470, 110, 380, 850, "#fff", INK, 8, 2)
    svg.text(490, 140, "Base board box", 18, weight=700)
    items = [("J1", "screw terminal, + and −"), ("F1", "T5A slow-blow fuse"),
             ("D1", "reverse-polarity diode"), ("D2 · C1", "TVS · 1000 µF"),
             ("XIAO", "ESP32S3, USB-C to the back"), ("U1", "74AHCT125, 3.3 V → 5 V data")]
    for i, (ref, what) in enumerate(items):
        y = 175 + i * 34
        svg.text(490, y, ref, 13, weight=700)
        svg.text(560, y, what, 13)
    svg.text(490, 395, "Per chain: own fuse F2–F5 (MF-RHT200),", 13, MUTED)
    svg.text(490, 413, "470 µF, 100 Ω data resistor", 13, MUTED)

    feeds = {r["chain"]: r for r in rows if r["step"] == 0}
    links = {(r["chain"], r["step"]): r for r in rows if r["step"]}
    top, pitch = 450, 125
    for i, (chain, houses) in enumerate(CHAINS.items()):
        y = top + i * pitch
        colour = COLOURS[chain]
        svg.rect(760, y - 40, 90, 80, colour, colour, 4)
        svg.text(805, y - 14, f"J{2 + i} · {chain}", 15, "#fff", 700, "middle")
        svg.text(805, y + 4, f"GPIO {PINS[chain]}", 12, "#fff", anchor="middle")
        for k, name in enumerate(("5V", "G", "D")):
            svg.text(805 + (k - 1) * 24, y + 28, name, 11, "#fff", 700, "middle")
        # Feed cable and its female pigtail.
        svg.line([(850, y), (960, y)], colour, 6)
        svg.text(905, y - 12, f"cut {feeds[chain]['cut_mm']} mm", 12, colour, 700, "middle")
        svg.text(905, y + 22, "3-core cable", 11, MUTED, anchor="middle")
        svg.rect(956, y - 9, 14, 18, "#fff", INK, 2)
        svg.text(963, y + 26, "F", 10, MUTED, 700, "middle")
        for j, house in enumerate(houses):
            x = hx0 + j * (hw + hgap)
            svg.rect(x, y - 34, hw, 68, "#fff", colour, 5, 2)
            svg.text(x + hw / 2, y - 12, f"House {house:02}", 13, weight=700, anchor="middle")
            for k in range(3):
                svg.circle(x + 22 + k * 19, y + 6, 5, "#fff3c4", "#c79a2a")
            svg.text(x + hw / 2, y + 26, "L  F  R", 10, MUTED, anchor="middle")
            svg.rect(x - 12, y - 7, 12, 14, INK, INK, 2)  # male IN plug
            if j + 1 < len(houses):
                svg.rect(x + hw, y - 7, 12, 14, "#fff", INK, 2)  # female OUT
                link = links[chain, j + 1]
                if "extension" in link["made_from"]:
                    svg.line([(x + hw + 6, y + 40), (x + hw + 6, y + 52)], colour, 2)
                    svg.text(x + hw + 6, y + 64, f"{link['run_mm']} mm: add a spare pair",
                             11, colour, 700, "middle")
            else:
                svg.rect(x + hw, y - 7, 12, 14, "#fff", INK, 2)
                svg.text(x + hw + 6, y - 14, "end", 10, MUTED, anchor="middle")
                svg.text(x + hw + 6, y + 26, "tape", 10, MUTED, anchor="middle")

    # House board soldering inset.
    iy = 145
    svg.rect(900, iy - 20, 650, 255, "#fff", LINE, 8)
    svg.text(920, iy + 8, "House board, top view: one lead pair per board", 16, weight=700)
    bx, by, bw, bh = 1010, iy + 40, 430, 150
    svg.rect(bx, by, bw, bh, "#f9f9f6", "#9aa7a7", 6, 1.6)
    svg.text(bx + bw / 2, by + 78, "IN → left → front → right → OUT", 13, MUTED, anchor="middle")
    for side, sign, label, gender in ((bx + 38, -1, "IN", "male"), (bx + bw - 38, 1, "OUT", "female")):
        for k, pad in enumerate(("+5V", "GND", "DATA")):
            py = by + 34 + k * 38
            svg.rect(side - 14, py - 10, 28, 20, "#e8c66a", "#b18a28", 2)
            svg.text(side + sign * -24 if sign > 0 else side + 24, py + 5, pad, 11, INK, 700,
                     "end" if sign > 0 else "start")
            svg.line([(side + sign * 14, py), (side + sign * 80, py)], ("#c4302b", "#2f8a3a", "#d6b316")[k], 3)
        svg.text(side + sign * 80, by - 8, f"{label}: {gender} JST-SM", 12, weight=700,
                 anchor="end" if sign > 0 else "start")
    svg.text(920, iy + 214, "Wire colours are an example. Check which colour lands on which plug pin", 12, MUTED)
    svg.text(920, iy + 230, "before soldering, and solder all 24 boards the same way.", 12, MUTED)

    svg.text(50, 990, "The diagram is not to scale. Lengths come from the deck hole positions; "
             "see cables.csv and chains-plan.svg.", 13, MUTED)
    svg.save(HERE / "connections.svg")


def main():
    layout, holes = load()
    box, terminals = box_geometry(layout)
    rows = cables(layout, holes, terminals)
    with (HERE / "cables.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    plan_svg(layout, holes, box, terminals, rows)
    connections_svg(rows)
    for r in rows:
        if r["step"] == 0 or "extension" in r["made_from"]:
            print(f"{r['chain']} {r['from']} → {r['to']}: {r['run_mm']} mm  {r['made_from']}")


if __name__ == "__main__":
    main()
