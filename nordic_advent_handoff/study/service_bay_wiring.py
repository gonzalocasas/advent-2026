"""Draw the power feeds that can be laid before wiring individual trays."""

from .harness import CLUSTERS, POWER_LANES, ROOT
from .wiring_diagram import DATA, GROUND, LOGIC, MUTED, POWER, Schematic


WIDTH, HEIGHT = 1400, 990
PAPER = "#f5f8f8"
FRONT_Y, REAR_Y = POWER_LANES.values()


def cluster_feed(s, x, name, branch):
    """One branch connector splits its positive and return into two rails."""
    positive, ground = x+139, x+163
    front_positive, front_ground = x+58, x+76
    rear_positive, rear_ground = x+224, x+242

    s.rect(x, 408, 300, 199, "#ffffff", "#bdd0d5", 10)
    s.label(x+17, 440, name, 19, weight=700)
    s.wire(POWER, (positive, 280), (positive, 470),
           (front_positive, 470), (front_positive, 535), bridge=True)
    s.wire(POWER, (positive, 470), (rear_positive, 470), (rear_positive, 535))
    s.wire(GROUND, (ground, 316), (ground, 497),
           (rear_ground, 497), (rear_ground, 535), bridge=True)
    s.wire(GROUND, (ground, 497), (front_ground, 497), (front_ground, 535))
    s.dot(positive, 280, POWER)
    s.dot(ground, 316, GROUND)
    s.dot(positive, 470, POWER)
    s.dot(ground, 497, GROUND)

    s.rect(positive-10, 340, 20, 31, "#fff0f1", POWER, 3)
    s.wire(POWER, (positive, 340), (positive, 371), size=1.7)
    s.label(positive-19, 361, f"F{branch}", 20, POWER, 700, "end")
    s.contact(positive, 395, POWER, vertical=True)
    s.contact(ground, 395, GROUND, vertical=True)
    s.label(ground+18, 401, f"P{branch}", 19, weight=700)

    for cx, a, b, row, lane in (
        (x+67, front_positive, front_ground, "Front rail", FRONT_Y),
        (x+233, rear_positive, rear_ground, "Rear rail", REAR_Y),
    ):
        for rx, color in ((a, POWER), (b, GROUND)):
            s.dot(rx, 535, color, open_contact=True, radius=4)
        s.label(cx, 562, row, 18, weight=700, anchor="middle")
        s.label(cx, 587, f"Y = {lane} mm", 16, MUTED, anchor="middle")


def permanent_harness(s):
    s.rect(36, 114, 1328, 526, "#ffffff", "#bdd0d5", 12)
    s.label(60, 147, "Permanent base power harness", 28, weight=700)
    s.rect(63, 167, 253, 66, "#eef4f5")
    s.label(80, 191, "J0 · 5 V DC inlet", 21, weight=700)
    s.label(152, 219, "Centre +", 16, POWER, 700, "middle")
    s.label(255, 219, "Sleeve −", 16, GROUND, 700, "middle")

    s.wire(POWER, (152, 233), (152, 280), (1184, 280), size=4)
    s.wire(GROUND, (255, 233), (255, 316), bridge=True, size=4)
    s.wire(GROUND, (219, 316), (1208, 316), size=4)
    s.dot(255, 316, GROUND)
    s.dot(152, 233, POWER)
    s.dot(255, 233, GROUND)
    s.rect(143, 244, 18, 24, "#fff0f1", POWER, 3)
    s.wire(POWER, (152, 244), (152, 268), size=1.6)
    s.label(130, 262, "F0", 20, POWER, 700, "end")

    s.label(370, 180, "Build with power off", 22, weight=700)
    s.label(370, 210, "J0 centre → F0 → +5 V block. J0 sleeve → common GND block.", 18)
    s.label(370, 239, "Run one +5 V / GND pair from each P connector. Split it into the front and rear rails.", 18)
    s.label(370, 263, "Y is measured from the front of the base. Open circles show the loose rail ends.", 16, MUTED)
    s.label(1220, 286, "+5 V block", 17, POWER, 700)
    s.label(1220, 322, "GND block", 17, GROUND, 700)
    for index, (name, _, _) in enumerate(CLUSTERS, 1):
        cluster_feed(s, 56+(index-1)*328, name, index)

    s.label(60, 628, "Insulate each loose conductor separately. Label both ends. Keep the unfinished base disconnected.", 17, MUTED)


def first_tray(s):
    s.rect(36, 658, 1328, 292, "#ffffff", "#bdd0d5", 12)
    s.label(60, 692, "Dec 1 · use the tested bench hookup for one tray", 27, weight=700)
    s.rect(62, 751, 221, 83, "#eef4f5")
    s.label(78, 784, "5.00 V bench supply", 19, weight=700)
    s.label(78, 810, "Current limit engaged", 17, MUTED)

    s.wire(POWER, (283, 771), (305, 771), (305, 737), (1301, 737))
    s.wire(GROUND, (283, 813), (318, 813), (318, 870), (1301, 870))
    s.dot(283, 771, POWER)
    s.dot(283, 813, GROUND)
    s.label(325, 728, "+5 V", 16, POWER, 700)
    s.label(326, 895, "Common GND", 16, GROUND, 700)

    s.rect(387, 765, 193, 69, "#eef4f5")
    s.label(403, 789, "XIAO ESP32S3", 18, weight=700)
    s.label(403, 815, "USB-C power", 16, MUTED)
    s.label(484, 851, "GND", 13, GROUND)
    s.wire(LOGIC, (580, 783), (668, 783))
    s.wire(DATA, (580, 819), (668, 819))
    s.label(624, 775, "3V3", 14, LOGIC, 700, "middle")
    s.label(624, 811, "D2", 14, DATA, 700, "middle")
    s.wire(GROUND, (484, 834), (484, 870))
    s.dot(484, 870, GROUND)

    s.rect(668, 765, 212, 69, "#eef4f5")
    s.label(774, 793, "Level shifter", 18, weight=700, anchor="middle")
    s.label(684, 784, "LV", 14, LOGIC, 700)
    s.label(684, 817, "LV1", 14, DATA, 700)
    s.label(865, 815, "HV1", 14, DATA, 700, "end")
    s.label(786, 755, "HV", 14, POWER, 700)
    s.wire(POWER, (774, 737), (774, 765))
    s.dot(774, 737, POWER)
    for x in (726, 822):
        s.wire(GROUND, (x, 834), (x, 870))
        s.dot(x, 870, GROUND)

    s.wire(DATA, (880, 819), (1090, 819))
    s.rect(968, 809, 46, 20, "#fff2d6", "#94764c", 4)
    s.label(991, 798, "330 Ω", 16, DATA, 700, "middle")
    s.tip(1084, 819)
    s.rect(1090, 763, 174, 77, "#eef4f5")
    s.label(1103, 787, "House 09 tray", 19, weight=700)
    s.label(1103, 822, "DIN", 15, DATA, 700)
    s.wire(POWER, (1119, 737), (1119, 763))
    s.wire(GROUND, (1176, 840), (1176, 870))
    s.dot(1119, 737, POWER)
    s.dot(1176, 870, GROUND)
    s.wire(POWER, (1301, 737), (1301, 799))
    s.wire(GROUND, (1301, 815), (1301, 870))
    s.wire(POWER, (1286, 799), (1316, 799), size=3.5)
    s.wire(GROUND, (1286, 815), (1316, 815), size=3.5)
    s.label(1322, 799, "+", 16, POWER, 700)
    s.label(1322, 824, "−", 16, GROUND, 700)
    s.label(1301, 892, "1000 µF", 15, MUTED, anchor="middle")
    s.label(60, 928, "Keep tray OUT insulated. Switch off before swapping in House 19. The existing firmware drives three pixels.", 17, MUTED)


def diagram():
    s = Schematic(WIDTH, HEIGHT, "Advent village service bay and power rails",
                  "One main fuse and four separately fused branches connect the service bay "
                  "to the front and rear rails of each cluster. The lower circuit shows the "
                  "temporary current-limited bench hookup for a single tray.")
    s.rect(0, 0, WIDTH, HEIGHT, PAPER, "none", 0)
    s.label(36, 55, "Service bay → cluster power rails", 39, weight=700)
    s.label(38, 89, "Lay the four cluster feeds now. Add house taps as the trays are ready.", 21, MUTED)
    for x, color, name in ((878, POWER, "+5 V"), (998, GROUND, "GND"),
                           (1110, DATA, "Data"), (1210, LOGIC, "3.3 V")):
        s.wire(color, (x, 51), (x+32, 51), size=3.5)
        s.label(x+42, 57, name, 18, color, 700)
    permanent_harness(s)
    first_tray(s)
    return s.finish()


if __name__ == "__main__":
    (ROOT/"wiring/service-bay-rails.svg").write_text(diagram(),encoding="utf-8")
