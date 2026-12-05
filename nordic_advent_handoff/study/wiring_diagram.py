"""Generate the full electrical schematic from the physical harness order."""

from html import escape
from itertools import pairwise

from .harness import CLUSTERS, ROOT


INK = "#1c2e39"
MUTED = "#506370"
POWER = "#ba2e42"
GROUND = "#394650"
DATA = "#007594"
LOGIC = "#976100"
WHITE = "#ffffff"
WIDTH, HEIGHT = 2560, 2600
BAY_POSITIVE, BAY_GROUND = 90, 142
HOUSE_X, HOUSE_PITCH, HOUSE_WIDTH = 376, 324, 272
FIRST_Y, ROW_PITCH = 680, 460
DATA_Y, COMPANION_Y = 224, 248
RAIL_POSITIVE, RAIL_GROUND = 93, 347


class Schematic:
    def __init__(self, width=WIDTH, height=HEIGHT,
                 title="Nordic Advent Village full electrical schematic",
                 description="One 5 V source feeds the inlet, main fuse and four separately "
                 "fused clusters. The XIAO and level shifter drive one serial chain of 24 trays. "
                 "Every tray shows its four contacts and its three SK6812 RGBW pixels."):
        self.elements = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="desc">{escape(description)}</desc>',
        ]

    def rect(self, x, y, w, h, fill=WHITE, stroke="#b6c8d0", radius=9):
        self.elements.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
        )

    def label(self, x, y, text, size=19, color=INK, weight=400, anchor="start"):
        self.elements.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial, sans-serif" '
            f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(text)}</text>'
        )

    def wire(self, color, *points, bridge=False, size=3):
        conductor = (color, size)
        passes = ((WHITE, size+7), conductor) if bridge else (conductor,)
        for stroke, width in passes:
            for (x0, y0), (x1, y1) in pairwise(points):
                self.elements.append(
                    f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" '
                    f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"/>'
                )

    def dot(self, x, y, color, open_contact=False, radius=4):
        fill = WHITE if open_contact else color
        self.elements.append(
            f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}" '
            f'stroke="{color}" stroke-width="1.7"/>'
        )

    def contact(self, x, y, color, vertical=False):
        if vertical:
            self.dot(x, y-4, color, open_contact=True, radius=3)
            self.dot(x, y+4, color, open_contact=True, radius=3)
        else:
            self.dot(x-4, y, color, open_contact=True, radius=3)
            self.dot(x+4, y, color, open_contact=True, radius=3)

    def tip(self, x, y, color=DATA, leftward=False):
        back = x+8 if leftward else x-8
        self.elements.append(f'<polygon points="{x},{y} {back},{y-4} {back},{y+4}" fill="{color}"/>')

    def horizontal_fuse(self, x, y, label):
        self.rect(x-24, y-11, 48, 22, "#fff0f1", POWER, 3)
        self.wire(POWER, (x-24, y), (x+24, y), size=1.8)
        self.label(x, y-19, label, 19, POWER, 700, "middle")

    def finish(self):
        return "\n".join([*self.elements, "</svg>", ""])


def header(s):
    s.rect(0, 0, WIDTH, HEIGHT, WHITE, "none", 0)
    s.label(52, 58, "Nordic Advent Village | Full electrical schematic", 41, weight=700)
    s.label(54, 96, "5 V DC  ·  24 keyed tray connectors  ·  72 SK6812 RGBW pixels", 23, MUTED)
    for x, color, label in (
        (1290, POWER, "5 V power"),
        (1492, GROUND, "Ground"),
        (1673, DATA, "Pixel data"),
        (1860, LOGIC, "3.3 V logic"),
    ):
        s.wire(color, (x, 50), (x+36, 50), size=4)
        s.label(x+45, 57, label, 19)
    s.wire(GROUND, (1290, 87), (1326, 87))
    s.dot(1308, 87, GROUND)
    s.label(1335, 94, "Junction", 19)
    s.wire(GROUND, (1498, 87), (1534, 87))
    s.wire(DATA, (1516, 76), (1516, 98), bridge=True)
    s.label(1543, 94, "Crossing with no splice", 19)
    s.wire(DATA, (1815, 87), (1851, 87))
    s.contact(1833, 87, DATA)
    s.label(1860, 94, "Mated connector contact", 19)


def power_and_controller(s):
    s.rect(48, 130, 2460, 476, "#f8fbfc")
    s.label(68, 169, "Power input and controller", 26, weight=700)
    s.rect(211, 199, 345, 105, WHITE)
    s.label(228, 226, "One regulated 5 V source", 22, weight=700)
    s.label(228, 253, "Bench at 5.00 V with current limit", 20)
    s.label(228, 277, "or RS PRO 5 V / 8 A", 20)
    s.label(272, 297, "+", 19, POWER, 700, "middle")
    s.label(414, 297, "−", 19, GROUND, 700, "middle")
    s.wire(POWER, (272, 304), (272, 346))
    s.wire(GROUND, (414, 304), (414, 346))
    s.rect(211, 346, 345, 88)
    s.label(228, 373, "J0 · Delock 90174 barrel inlet", 21, weight=700)
    s.label(272, 415, "Center +", 18, POWER, 700, "middle")
    s.label(414, 415, "Sleeve −", 18, GROUND, 700, "middle")
    for x, color in ((272, POWER), (414, GROUND)):
        s.dot(x, 346, color)
        s.dot(x, 434, color)
    s.wire(POWER, (272, 434), (272, 555), (BAY_POSITIVE, 555), (BAY_POSITIVE, 680))
    s.wire(GROUND, (414, 434), (414, 585), (BAY_GROUND, 585), (BAY_GROUND, 680))
    s.rect(260, 460, 24, 52, "#fff0f1", POWER, 3)
    s.wire(POWER, (272, 460), (272, 512), size=1.8)
    s.label(247, 482, "F0 · main DC fuse", 20, POWER, 700, "end")
    s.label(247, 506, "Fit near the inlet.", 17, MUTED, anchor="end")
    s.rect(100, 543, 142, 24, "#fff0f1", POWER, 4)
    s.wire(POWER, (100, 555), (242, 555))
    s.dot(110, 555, POWER)
    s.dot(232, 555, POWER)
    s.label(171, 534, "+5 V terminal block", 15, POWER, 700, "middle")
    s.rect(154, 573, 236, 24, "#edf1f3", GROUND, 4)
    s.wire(GROUND, (154, 585), (390, 585))
    s.dot(165, 585, GROUND)
    s.dot(379, 585, GROUND)
    s.label(434, 573, "Common GND terminal block", 15, GROUND, 700)

    s.rect(633, 199, 318, 74)
    s.label(652, 227, "5 V USB wall charger", 21, weight=700)
    s.label(652, 253, "Existing charger, if available", 18, MUTED)
    s.wire(POWER, (715, 273), (715, 326))
    s.wire(GROUND, (753, 273), (753, 326))
    s.label(781, 309, "USB-C cable", 17, MUTED)
    s.rect(633, 326, 359, 174, "#eff6f7")
    s.label(653, 366, "Seeed XIAO ESP32S3", 22, weight=700)
    s.rect(701, 326, 66, 19, "#dce7ec", "#8aa4b3", 4)
    s.dot(715, 326, POWER)
    s.dot(753, 326, GROUND)
    s.label(975, 385, "3V3", 18, LOGIC, 700, "end")
    s.label(975, 436, "D2 / GPIO3", 18, DATA, 700, "end")
    s.label(820, 486, "GND", 18, GROUND, 700, "middle")
    s.label(652, 463, "5V pad open with USB power", 17, MUTED)

    s.rect(1160, 326, 430, 174, "#eff6f7")
    s.label(1375, 354, "RUNCCI-YUN level shifter", 22, weight=700, anchor="middle")
    s.label(1175, 385, "LV", 18, LOGIC, 700)
    s.label(1175, 436, "LV1", 18, DATA, 700)
    s.label(1575, 394, "HV", 18, POWER, 700, "end")
    s.label(1575, 436, "HV1", 18, DATA, 700, "end")
    s.label(1250, 486, "GND (LV)", 17, GROUND, 700, "middle")
    s.label(1490, 486, "GND (HV)", 17, GROUND, 700, "middle")
    s.wire(LOGIC, (992, 379), (1160, 379))
    s.wire(DATA, (992, 430), (1160, 430))
    s.tip(1148, 430)
    for x in (992, 1160):
        s.dot(x, 379, LOGIC)
        s.dot(x, 430, DATA)
    s.dot(1590, 388, POWER)
    s.dot(1590, 430, DATA)
    s.wire(GROUND, (414, 585), (1490, 585))
    for x in (820, 1250, 1490):
        s.wire(GROUND, (x, 500), (x, 585))
        s.dot(x, 500, GROUND)
        s.dot(x, 585, GROUND)
    s.dot(414, 585, GROUND)

    s.rect(1875, 194, 604, 335, "#ffffff", "#9cb4bf")
    s.label(1900, 229, "Optional controller power from the base", 22, weight=700)
    s.label(1900, 258, "Use this circuit in place of USB-C power.", 18, MUTED)
    s.label(1900, 288, "Use a protected 5 V feed sized for the controller lead.", 17, MUTED)
    s.label(1900, 345, "Protected +5 V", 18, POWER, 700)
    s.label(1900, 438, "Common GND", 18, GROUND, 700)
    s.rect(2280, 321, 174, 145, "#eff6f7")
    s.label(2367, 351, "XIAO", 20, weight=700, anchor="middle")
    s.label(2300, 384, "5V pad", 17, POWER, 700)
    s.label(2300, 433, "GND", 17, GROUND, 700)
    s.wire(POWER, (1900, 377), (2118, 377))
    s.elements.append(
        f'<polygon points="2118,363 2118,391 2145,377" fill="{POWER}"/>'
    )
    s.wire(POWER, (2145, 362), (2145, 392), size=5)
    s.wire(POWER, (2145, 377), (2280, 377))
    s.label(2134, 352, "Schottky diode", 17, POWER, 700, "middle")
    s.label(2134, 416, "Band faces the XIAO", 17, MUTED, anchor="middle")
    s.wire(GROUND, (1900, 458), (2232, 458), (2232, 427), (2280, 427))
    for y, color in ((377, POWER), (427, GROUND)):
        s.dot(2280, y, color)
    s.dot(1900, 377, POWER, open_contact=True)
    s.dot(1900, 458, GROUND, open_contact=True)
    s.label(1900, 500, "The main supply above powers the LED harness in either setup.", 17, MUTED)

    s.label(1840, 575, "F1 supplies the shifter HV and the first six houses.", 18, MUTED)


def tray(s, x, y, number, first_index, bench_style=False):
    s.elements.append(f'<g id="J{number:02}" aria-label="House {number:02}, pixels {first_index} to {first_index+2}">')
    tray_fill, tray_edge = ("#f1f3e9", "#9aa98f") if bench_style else ("#f5f9fa", "#92b0bd")
    pixel_fill, pixel_text = ("#303b37", "#fff5d8") if bench_style else ("#fff5d8", INK)
    s.rect(x, y+135, HOUSE_WIDTH, 177, tray_fill, tray_edge, 9)
    s.label(x+HOUSE_WIDTH/2, y+162, f"House {number:02}  ·  J{number:02}", 21, weight=700, anchor="middle")

    # The four symbol positions describe one keyed connector electrically.
    # Three of its leads route through IN. Only DOUT uses the OUT bore.
    pin_x = x+33
    left, front, right = (x+offset for offset in (49, 136, 223))
    s.wire(POWER, (pin_x, y+RAIL_POSITIVE), (pin_x, y+181))
    s.wire(POWER, (pin_x, y+181), (right, y+181))
    s.wire(GROUND, (pin_x, y+268), (pin_x, y+RAIL_GROUND))
    s.wire(GROUND, (pin_x, y+268), (right, y+268))
    for rx, height, color in (
        (pin_x, y+RAIL_POSITIVE, POWER), (pin_x, y+181, POWER),
        (pin_x, y+268, GROUND), (pin_x, y+RAIL_GROUND, GROUND),
    ):
        s.dot(rx, height, color)
    s.label(pin_x+11, y+127, "1  +5 V", 15, POWER, 700)
    s.label(pin_x+11, y+330, "2  GND", 15, GROUND, 700)
    s.label(x+9, y+214, "3", 15, DATA, 700)
    s.label(x+HOUSE_WIDTH-9, y+214, "4", 15, DATA, 700, "end")
    s.contact(pin_x, y+135, POWER, vertical=True)
    s.contact(pin_x, y+312, GROUND, vertical=True)

    for start, end in zip((x,left+29,front+29,right+29),
                          (left-29,front-29,right-29,x+HOUSE_WIDTH), strict=True):
        s.wire(DATA, (start, y+DATA_Y), (end, y+DATA_Y))
    for position, cx, index in zip(("Left", "Front", "Right"), (left,front,right),
                                   range(first_index,first_index+3), strict=True):
        s.elements.append(f'<g id="pixel-{index:02}" aria-label="SK6812 pixel {index}, {position}">')
        s.wire(POWER, (cx, y+181), (cx, y+197))
        s.wire(GROUND, (cx, y+251), (cx, y+268))
        s.dot(cx, y+181, POWER)
        s.dot(cx, y+268, GROUND)
        s.rect(cx-29, y+197, 58, 54, pixel_fill, "#bb9e56", 5)
        s.dot(cx, y+197, POWER, radius=2.4)
        s.dot(cx, y+251, GROUND, radius=2.4)
        s.dot(cx-29, y+DATA_Y, DATA, radius=2.5)
        s.dot(cx+29, y+DATA_Y, DATA, radius=2.5)
        s.tip(cx-32, y+DATA_Y)
        s.label(cx, y+218, position, 14, color=pixel_text, weight=700, anchor="middle")
        s.label(cx, y+239, f"#{index:02}", 14, pixel_text if bench_style else MUTED, anchor="middle")
        s.elements.append("</g>")
    s.contact(x, y+DATA_Y, DATA)
    s.contact(x+HOUSE_WIDTH, y+DATA_Y, DATA)
    s.label(x+HOUSE_WIDTH/2, y+291, "3 × SK6812 RGBW", 15, MUTED, anchor="middle")
    s.elements.append("</g>")


def cluster_rails(s):
    for i, (name, _, _) in enumerate(CLUSTERS, 1):
        y = FIRST_Y + (i-1)*ROW_PITCH
        s.rect(48, y, 2460, 365, WHITE, "#c8d7de")
        s.label(360, y+38, f"Cluster {i}  ·  {name}", 24, weight=700)
        s.label(2268, y+38, f"Six house taps on F{i}", 18, POWER, 700, "end")
        s.wire(POWER, (BAY_POSITIVE, y+RAIL_POSITIVE), (2320, y+RAIL_POSITIVE), bridge=True)
        s.wire(GROUND, (BAY_GROUND, y+RAIL_GROUND), (2320, y+RAIL_GROUND))
        s.contact(269, y+RAIL_POSITIVE, POWER)
        s.contact(269, y+RAIL_GROUND, GROUND)
        s.horizontal_fuse(214, y+RAIL_POSITIVE, f"F{i}")
        s.label(153, y+129, "2 A candidate", 14, POWER)
        s.label(252, y+80, f"P{i} +", 16, POWER, 700)
        s.label(266, y+335, f"P{i} −", 16, GROUND, 700)
        s.label(2310, y+80, "Fused +5 V rail", 17, POWER, 700, "end")
        s.label(2310, y+334, "Common GND return", 17, GROUND, 700, "end")

    # Vertical distribution wires are continuous through the row panels.
    last_rail = FIRST_Y+3*ROW_PITCH
    s.wire(GROUND, (BAY_GROUND, 680), (BAY_GROUND, last_rail+RAIL_GROUND))
    s.wire(POWER, (BAY_POSITIVE, 680), (BAY_POSITIVE, last_rail+RAIL_POSITIVE))
    for i in range(4):
        y = FIRST_Y+i*ROW_PITCH
        # Restore the explicit insulated crossing where the positive feed passes GND.
        s.wire(POWER, (BAY_GROUND-8, y+RAIL_POSITIVE), (BAY_GROUND+8, y+RAIL_POSITIVE), bridge=True)
        s.dot(BAY_POSITIVE, y+RAIL_POSITIVE, POWER)
        s.dot(BAY_GROUND, y+RAIL_GROUND, GROUND)


def tray_link(s, left, right, y):
    s.wire(DATA, (left, y+DATA_Y), (right, y+DATA_Y))
    s.tip(right-5, y+DATA_Y)
    a, b = left+12, right-12
    s.wire(GROUND, (a, y+RAIL_GROUND), (a, y+COMPANION_Y),
           (b, y+COMPANION_Y), (b, y+RAIL_GROUND))
    s.dot(a, y+RAIL_GROUND, GROUND)
    s.dot(b, y+RAIL_GROUND, GROUND)


def data_links(s):
    rightmost = HOUSE_X + 5*HOUSE_PITCH + HOUSE_WIDTH
    y = FIRST_Y
    s.wire(POWER, (1590, 388), (1695, 388), (1695, y+RAIL_POSITIVE), bridge=True)
    s.dot(1695, y+RAIL_POSITIVE, POWER)
    s.wire(DATA, (1590, 430), (1630, 430), (1630, 625), (293, 625),
           (293, y+DATA_Y), (HOUSE_X, y+DATA_Y), bridge=True)
    s.wire(GROUND, (1490, 585), (1513, 585), (1513, 648), (316, 648),
           (316, y+COMPANION_Y), (340, y+COMPANION_Y), (340, y+RAIL_GROUND), bridge=True)
    s.dot(1490, 585, GROUND)
    s.dot(340, y+RAIL_GROUND, GROUND)
    s.contact(293, y+161, DATA, vertical=True)
    s.contact(316, y+161, GROUND, vertical=True)
    s.label(259, y+168, "D0", 17, DATA, 700)
    s.rect(329, y+DATA_Y-10, 33, 20, "#ffeccd", "#987346", 4)
    s.label(345, y+DATA_Y-17, "R1", 15, INK, 700, "middle")
    s.label(345, y+DATA_Y-37, "330 Ω", 15, INK, 700, "middle")
    s.tip(HOUSE_X-2, y+DATA_Y)

    for i in range(4):
        y = FIRST_Y + i*ROW_PITCH
        for number in range(5):
            left = HOUSE_X + number*HOUSE_PITCH + HOUSE_WIDTH
            right = left + HOUSE_PITCH-HOUSE_WIDTH
            tray_link(s, left, right, y)

        if i == 3:
            s.wire(DATA, (rightmost, y+DATA_Y), (rightmost+40, y+DATA_Y))
            s.dot(rightmost+40, y+DATA_Y, DATA, open_contact=True)
            s.label(rightmost+56, y+230, "Insulate end", 17, DATA, 700)
            continue

        following = y+ROW_PITCH
        s.wire(DATA, (rightmost, y+DATA_Y), (2399, y+DATA_Y), (2399, y+386),
               (293, y+386), (293, following+DATA_Y), (HOUSE_X, following+DATA_Y), bridge=True)
        s.wire(GROUND, (2320, y+RAIL_GROUND), (2320, y+COMPANION_Y),
               (2424, y+COMPANION_Y), (2424, y+413), (316, y+413),
               (316, following+COMPANION_Y), (340, following+COMPANION_Y),
               (340, following+RAIL_GROUND), bridge=True)
        s.dot(2320, y+RAIL_GROUND, GROUND)
        s.dot(340, following+RAIL_GROUND, GROUND)
        s.contact(1171, y+386, DATA)
        s.contact(1171, y+413, GROUND)
        s.tip(709, y+386, leftward=True)
        s.tip(HOUSE_X-5, following+DATA_Y)
        s.label(1190, y+378, f"D{i+1}  ·  two-pin data / GND disconnect", 17, DATA, 700)


def first_house_capacitor(s, y=FIRST_Y):
    x = 371
    # Put the capacitor across the West rails, left of the first tray.
    # Its return stays clear of the data pair at the tray entrance.
    s.wire(POWER, (x, y+RAIL_POSITIVE), (x, y+110), (253, y+110), (253, y+210), bridge=True)
    s.wire(GROUND, (253, y+235), (253, y+RAIL_GROUND))
    s.wire(POWER, (236, y+210), (270, y+210), size=3.6)
    s.wire(GROUND, (236, y+235), (270, y+235), size=3.6)
    s.label(277, y+240, "−", 16, GROUND, 700)
    s.dot(x, y+RAIL_POSITIVE, POWER)
    s.dot(253, y+RAIL_GROUND, GROUND)
    s.label(167, y+205, "C1  +", 17, POWER, 700)
    s.label(167, y+234, "1000 µF", 17, INK, 700)
    s.label(167, y+260, "10 V min.", 15, MUTED)
    s.label(167, y+286, "Near J01", 15, MUTED)


def footer(s):
    s.rect(48, 2448, 2460, 112, "#f8fbfc")
    s.label(70, 2480, "Each J01–J24 is one keyed four-pin connector", 21, weight=700)
    s.label(70, 2511, "1 +5 V   ·   2 GND   ·   3 DIN   ·   4 DOUT", 18)
    s.label(70, 2540, "Through IN bore: +5 V, GND, DIN. Through OUT bore: DOUT.", 18, MUTED)
    s.label(990, 2480, "Follow the blue data wire and its gray ground companion", 21, weight=700)
    s.label(990, 2511, "The inter-cluster links carry data and GND. The four fused positive rails stay separate.", 18)
    s.label(990, 2540, "Confirm fuse ratings before applying adapter power. Use the underside cable plan for physical routes.", 18, MUTED)
    s.label(2458, 2480, "24 trays / 72 pixels", 19, MUTED, 700, "end")


def diagram():
    s = Schematic()
    header(s)
    power_and_controller(s)
    cluster_rails(s)
    first_house_capacitor(s)
    data_links(s)
    for i, (_, ids, _) in enumerate(CLUSTERS):
        y = FIRST_Y+i*ROW_PITCH
        for column, number in enumerate(ids):
            tray(s, HOUSE_X+column*HOUSE_PITCH, y, number, (i*6+column)*3)
    footer(s)
    return s.finish()


if __name__ == "__main__":
    (ROOT/"wiring/village-wiring.svg").write_text(diagram(), encoding="utf-8")
