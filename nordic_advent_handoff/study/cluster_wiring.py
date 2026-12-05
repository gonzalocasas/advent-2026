"""Draw a bench-style wiring sheet for the West cluster."""

from .harness import CLUSTERS, ROOT
from .wiring_diagram import (
    BAY_GROUND, BAY_POSITIVE, COMPANION_Y, DATA, DATA_Y, GROUND, HOUSE_WIDTH,
    HOUSE_X, LOGIC, MUTED, POWER, RAIL_GROUND, RAIL_POSITIVE, Schematic,
    first_house_capacitor, tray, tray_link,
)


WIDTH, HEIGHT = 1580, 1544
UPPER_ROW, LOWER_ROW = 620, 1060
TRAY_PITCH = 340
FUSED_RETURN = 1442
RIGHTMOST = HOUSE_X + 2*TRAY_PITCH + HOUSE_WIDTH
PAPER = "#fbfaf7"
GOLD_PAD = "#e3bc68"


def board_pad(s, x, y):
    s.dot(x, y, GOLD_PAD, radius=5)


def controller(s):
    s.rect(36, 127, 1508, 442, "#f1efe9", "#d8d5cc", 14)
    s.label(58, 162, "Service bay", 24, weight=700)
    s.rect(175, 180, 323, 93, "#e0e5e6", "#a9b7ba")
    s.label(191, 208, "One regulated 5 V source", 20, weight=700)
    s.label(191, 233, "Bench at 5.00 V, current limited", 18)
    s.label(191, 256, "or RS PRO 5 V / 8 A", 18)
    s.wire(POWER, (245, 273), (245, 316))
    s.wire(GROUND, (399, 273), (399, 316))
    s.dot(245, 273, POWER)
    s.dot(399, 273, GROUND)
    s.rect(175, 316, 323, 78, "#e0e5e6", "#a9b7ba")
    s.label(191, 345, "J0 · Delock 90174 inlet", 21, weight=700)
    s.label(245, 380, "Center +", 17, POWER, 700, "middle")
    s.label(399, 380, "Sleeve −", 17, GROUND, 700, "middle")
    for x, color in ((245, POWER), (399, GROUND)):
        s.dot(x, 316, color)
        s.dot(x, 394, color)
    s.wire(POWER, (245, 394), (245, 511), (BAY_POSITIVE, 511), (BAY_POSITIVE, UPPER_ROW+RAIL_POSITIVE))
    s.wire(GROUND, (399, 394), (399, 543), (BAY_GROUND, 543), (BAY_GROUND, UPPER_ROW+RAIL_GROUND))
    s.rect(232, 420, 26, 49, "#fff0f1", POWER, 4)
    s.wire(POWER, (245, 420), (245, 469), size=1.8)
    s.label(220, 441, "F0 · main DC fuse", 19, POWER, 700, "end")
    s.label(220, 465, "Fit close to J0.", 16, MUTED, anchor="end")
    for x, y, w, color, label_x, label in (
        (100, 511, 125, POWER, 102, "+5 V distribution"),
        (154, 543, 220, GROUND, 424, "Common GND distribution"),
    ):
        s.rect(x, y-8, w, 16, PAPER, color, 4)
        s.wire(color, (x, y), (x+w, y))
        s.dot(x+8, y, color, radius=3)
        s.dot(x+w-8, y, color, radius=3)
        s.label(label_x, y-14, label, 16, color, 700)

    s.rect(578, 194, 291, 66, "#dce5ed", "#bbc7d2")
    s.label(595, 222, "5 V USB wall charger", 20, weight=700)
    s.label(595, 245, "Existing charger, if available", 17, MUTED)
    s.wire(POWER, (640, 260), (640, 301))
    s.wire(GROUND, (667, 260), (667, 301))
    s.label(688, 286, "USB-C", 17, MUTED)
    s.rect(578, 301, 291, 177, "#20383c", "#182c30", 12)
    s.rect(626, 298, 55, 14, "#c9d2d6", "#8c9ba2", 3)
    s.dot(640, 301, POWER, radius=3)
    s.dot(667, 301, GROUND, radius=3)
    s.label(600, 339, "XIAO ESP32S3", 25, PAPER, 700)
    s.label(848, 374, "3V3", 17, PAPER, 700, "end")
    s.label(848, 413, "D2 / GPIO3", 17, PAPER, 700, "end")
    s.label(600, 441, "Leave the 5V pad open.", 17, PAPER)
    s.label(758, 465, "GND", 17, PAPER, 700, "middle")

    s.rect(1000, 301, 305, 177, "#254b59", "#20383c", 12)
    s.label(1153, 336, "RUNCCI-YUN", 23, PAPER, 700, "middle")
    s.rect(1124, 354, 56, 48, "#202a2e", "#697a7d", 4)
    s.label(1018, 374, "LV", 17, PAPER, 700)
    s.label(1018, 413, "LV1", 17, PAPER, 700)
    s.label(1286, 370, "HV", 17, PAPER, 700, "end")
    s.label(1286, 417, "HV1", 17, PAPER, 700, "end")
    s.label(1153, 439, "Channels 2–4 left open", 16, PAPER, anchor="middle")
    for x in (1052, 1240):
        s.label(x, 465, "GND", 17, PAPER, 700, "middle")
    s.wire(LOGIC, (869, 368), (1000, 368))
    s.wire(DATA, (869, 407), (1000, 407))
    s.tip(991, 407)
    s.wire(GROUND, (399, 543), (1240, 543))
    for x in (758, 1052, 1240):
        s.wire(GROUND, (x, 478), (x, 543))
        s.dot(x, 543, GROUND)
    s.dot(399, 543, GROUND)
    for x in (869, 1000):
        for y in (368, 407):
            board_pad(s, x, y)
    for x, y in ((758,478), (1052,478), (1240,478)):
        board_pad(s, x, y)
    s.label(783, 503, "Both GND pads share the return.", 15, MUTED)
    s.label(783, 524, "Optional XIAO power: see full diagram.", 14, MUTED)


def cluster_rails(s):
    upper = UPPER_ROW+RAIL_POSITIVE
    lower = LOWER_ROW+RAIL_POSITIVE
    s.wire(POWER, (BAY_POSITIVE, upper), (FUSED_RETURN, upper),
           (FUSED_RETURN, lower), (HOUSE_X, lower), bridge=True)
    top_ground = UPPER_ROW+RAIL_GROUND
    bottom_ground = LOWER_ROW+RAIL_GROUND
    s.wire(GROUND, (BAY_GROUND, top_ground), (1372, top_ground))
    s.wire(GROUND, (327, bottom_ground), (1372, bottom_ground))
    s.wire(GROUND, (352, top_ground), (352, bottom_ground), bridge=True)
    for x, y in ((BAY_GROUND, top_ground), (352, top_ground), (352, bottom_ground)):
        s.dot(x, y, GROUND)
    for y in (UPPER_ROW, LOWER_ROW):
        s.label(1368, y+82, "F1 fused +5 V", 17, POWER, 700, "end")
        s.label(1368, y+335, "Common GND return", 16, GROUND, 700, "end")
    s.dot(BAY_POSITIVE, upper, POWER)
    s.horizontal_fuse(214, upper, "F1")
    s.label(156, UPPER_ROW+128, "2 A candidate", 14, POWER)
    s.contact(269, upper, POWER)
    s.contact(269, UPPER_ROW+RAIL_GROUND, GROUND)
    s.label(250, UPPER_ROW+81, "P1 +", 16, POWER, 700)
    s.label(250, UPPER_ROW+334, "P1 −", 16, GROUND, 700)
    s.label(FUSED_RETURN-20, 1044, "Same fused feed for both rows", 17, POWER, 700, "end")


def data_path(s):
    y = UPPER_ROW
    s.wire(POWER, (1305, 364), (1411, 364), (1411, y+RAIL_POSITIVE), bridge=True)
    s.dot(1411, y+RAIL_POSITIVE, POWER)
    s.label(1426, 392, "HV from F1", 16, POWER, 700)
    s.wire(DATA, (1305, 411), (1362, 411), (1362, 580), (293, 580),
           (293, y+DATA_Y), (HOUSE_X, y+DATA_Y), bridge=True)
    board_pad(s, 1305, 364)
    board_pad(s, 1305, 411)
    s.wire(GROUND, (1240, 543), (1267, 543), (1267, 599), (316, 599),
           (316, y+COMPANION_Y), (340, y+COMPANION_Y), (340, y+RAIL_GROUND), bridge=True)
    s.dot(1240, 543, GROUND)
    s.dot(340, y+RAIL_GROUND, GROUND)
    s.contact(293, y+162, DATA, vertical=True)
    s.contact(316, y+162, GROUND, vertical=True)
    s.label(259, y+169, "D0", 17, DATA, 700)
    s.rect(329, y+DATA_Y-10, 33, 20, "#ffeccd", "#987346", 4)
    s.label(345, y+DATA_Y-17, "R1", 15, weight=700, anchor="middle")
    s.label(345, y+DATA_Y-37, "330 Ω", 15, weight=700, anchor="middle")
    s.tip(HOUSE_X-4, y+DATA_Y)
    for row in (UPPER_ROW, LOWER_ROW):
        for x in (HOUSE_X, HOUSE_X+TRAY_PITCH):
            tray_link(s, x+HOUSE_WIDTH, x+TRAY_PITCH, row)

    s.wire(DATA, (RIGHTMOST, y+DATA_Y), (1466, y+DATA_Y), (1466, 994), (293, 994),
           (293, LOWER_ROW+DATA_Y), (HOUSE_X, LOWER_ROW+DATA_Y), bridge=True)
    s.wire(GROUND, (1372, y+RAIL_GROUND), (1372, y+COMPANION_Y),
           (1494, y+COMPANION_Y), (1494, 1019), (316, 1019),
           (316, LOWER_ROW+COMPANION_Y), (340, LOWER_ROW+COMPANION_Y),
           (340, LOWER_ROW+RAIL_GROUND), bridge=True)
    s.dot(1372, y+RAIL_GROUND, GROUND)
    s.dot(340, LOWER_ROW+RAIL_GROUND, GROUND)
    s.tip(625, 994, leftward=True)
    s.tip(HOUSE_X-4, LOWER_ROW+DATA_Y)
    s.label(630, 985, "House 06 OUT continues to House 15 IN", 17, DATA, 700)

    end_data = LOWER_ROW+DATA_Y
    end_gnd = LOWER_ROW+COMPANION_Y
    s.wire(DATA, (RIGHTMOST, end_data), (1518, end_data))
    s.wire(GROUND, (1372, LOWER_ROW+RAIL_GROUND), (1372, end_gnd), (1518, end_gnd))
    s.dot(1372, LOWER_ROW+RAIL_GROUND, GROUND)
    s.contact(1424, end_data, DATA)
    s.contact(1424, end_gnd, GROUND)
    s.dot(1518, end_data, DATA, open_contact=True, radius=3)
    s.dot(1518, end_gnd, GROUND, open_contact=True, radius=3)
    s.tip(1508, end_data)
    s.label(1530, end_data-16, "D1 → House 16", 17, DATA, 700, "end")
    s.label(1530, end_gnd+26, "Data + GND only", 16, MUTED, anchor="end")


def diagram():
    name, ids, _ = CLUSTERS[0]
    s = Schematic(WIDTH, HEIGHT, f"{name} cluster bench-style wiring",
                  "The service bay feeds West cluster fuse F1 and six keyed tray connectors. "
                  "Eighteen RGBW pixels run from House 01 through House 13, with D1 continuing to House 16.")
    s.rect(0, 0, WIDTH, HEIGHT, PAPER, "none", 0)
    s.label(41, 55, f"{name} cluster · bench-style wiring", 35, weight=700)
    s.label(43, 92, "One fused power feed · six plug-in trays · 18 SK6812 RGBW pixels", 21, MUTED)
    for x, color, label in (
        (1005, POWER, "5 V"), (1128, GROUND, "Ground"), (1286, DATA, "Data"), (1410, LOGIC, "3.3 V"),
    ):
        s.wire(color, (x, 56), (x+31, 56), size=4)
        s.label(x+40, 62, label, 17, color, 700)
    s.label(1005, 91, "Solid dot = splice   ·   white gap = insulated crossing", 17, MUTED)
    for y in (UPPER_ROW, LOWER_ROW):
        s.rect(36, y, 1508, 365, "#ffffff", "#d8d5cc", 14)
    s.label(376, UPPER_ROW+38, "Front row · start at House 01", 22, weight=700)
    s.label(376, LOWER_ROW+38, "Rear row · continue from House 15", 22, weight=700)
    controller(s)
    cluster_rails(s)
    first_house_capacitor(s, UPPER_ROW)
    data_path(s)
    for position, number in enumerate(ids):
        row, column = divmod(position, 3)
        y = (UPPER_ROW, LOWER_ROW)[row]
        tray(s, HOUSE_X+column*TRAY_PITCH, y, number, position*3, bench_style=True)
    s.rect(36, 1446, 1508, 78, "#f1efe9", "#d8d5cc", 11)
    s.label(57, 1477, "Each tray has one keyed plug", 18, weight=700)
    s.label(57, 1504, "1 +5 V   ·   2 GND   ·   3 DIN   ·   4 DOUT", 17)
    s.label(546, 1477, "IN hole carries pins 1–3. OUT hole carries pin 4.", 17, weight=700)
    s.label(546, 1504, "The other clusters get their own fused +5 V feeds.", 17, MUTED)
    s.label(1110, 1477, "When testing West on its own, leave D1 unmated.", 17)
    s.label(1110, 1504, "Switch off power before plugging or unplugging trays.", 16, MUTED)
    return s.finish()


if __name__ == "__main__":
    (ROOT/"wiring/cluster-west-wiring.svg").write_text(diagram(), encoding="utf-8")
