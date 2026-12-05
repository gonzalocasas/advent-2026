"""Generate the v2 base board with KiCad's own Python.

Run with KiCad's bundled interpreter:
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 build_base_board.py

All parts are through-hole for hand soldering. Coordinates are board
millimetres: origin at the top-left corner, X to the right, Y down (KiCad's
own orientation). The top edge faces the wall, the bottom edge the village.
"""
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
LIB = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints")
OUT = HERE / "base_board.kicad_pcb"
ORIGIN = (50.0, 50.0)
W, H = 110.0, 70.0

board = pcbnew.BOARD()
board.SetCopperLayerCount(2)
nets = {}


def net(name):
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        nets[name] = n
    return nets[name]


def at(x, y):
    return pcbnew.VECTOR2I_MM(ORIGIN[0] + x, ORIGIN[1] + y)


def place(lib, name, ref, value, x, y, angle=0, pins=None):
    path = HERE / "village.pretty" if lib == "village" else LIB / f"{lib}.pretty"
    fp = pcbnew.FootprintLoad(str(path), name)
    if fp is None:
        raise SystemExit(f"missing footprint {lib}:{name}")
    fp.SetReference(ref)
    fp.SetValue(value)
    fp.SetPosition(at(x, y))
    fp.SetOrientationDegrees(angle)
    board.Add(fp)
    for pad in fp.Pads():
        if pins and pad.GetNumber() in pins:
            pad.SetNet(net(pins[pad.GetNumber()]))
    return fp


def pads(fp):
    out = {}
    for p in fp.Pads():
        pos = p.GetPosition()
        out[p.GetNumber()] = (round(pcbnew.ToMM(pos.x) - ORIGIN[0], 2),
                              round(pcbnew.ToMM(pos.y) - ORIGIN[1], 2))
    return out


parts = {}

# Power input: Delock inlet leads -> J1 -> F1 (T5A 5x20) -> +5V rail.
parts["J1"] = place("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
                    "J1", "5V IN", 7, 16, 90, {"1": "VIN", "2": "GND"})
parts["F1"] = place("Fuse", "Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open",
                    "F1", "T5A 5x20", 14, 7, 0, {"1": "VIN", "2": "+5V"})
parts["D1"] = place("Package_TO_SOT_THT", "TO-220-2_Vertical", "D1", "MBR1045", 43, 7, 0,
                    {"1": "+5V", "2": "GND"})
parts["D2"] = place("Diode_THT", "D_DO-15_P12.70mm_Horizontal", "D2", "SA5.0A", 18, 24, 0,
                    {"1": "+5V", "2": "GND"})
parts["C1"] = place("Capacitor_THT", "CP_Radial_D10.0mm_P5.00mm", "C1", "1000uF 10V", 40, 22, 0,
                    {"1": "+5V", "2": "GND"})

# Buffer: SN74AHCT125N. Inputs 1A/2A/3A/4A from the XIAO, Y outputs to the chains.
U1_PINS = {"1": "GND", "2": "DA", "3": "YA", "4": "GND", "5": "DB", "6": "YB", "7": "GND",
           "8": "YC", "9": "DC", "10": "GND", "11": "YD", "12": "DD", "13": "GND", "14": "+5V"}
parts["U1"] = place("Package_DIP", "DIP-14_W7.62mm_Socket", "U1", "SN74AHCT125N", 60, 9, 0, U1_PINS)
parts["C6"] = place("Capacitor_THT", "C_Disc_D5.0mm_W2.5mm_P5.00mm", "C6", "100nF", 54, 30, 0,
                    {"1": "+5V", "2": "GND"})

# XIAO ESP32S3 in two 1x7 sockets, USB-C at the top (wall-side) edge.
LEFT = {"1": "DA", "2": "DB", "3": "DC", "4": "DD", "5": "SDA", "6": "SCL", "7": "D6"}
RIGHT = {"1": "XIAO5V", "2": "GND", "3": "+3V3", "4": "D10", "5": "D9", "6": "D8", "7": "D7"}
XL, XT = 86.0, 8.0
parts["J7"] = place("Connector_PinSocket_2.54mm", "PinSocket_1x07_P2.54mm_Vertical", "J7", "XIAO D0-D6",
                    XL, XT, 0, LEFT)
parts["J8"] = place("Connector_PinSocket_2.54mm", "PinSocket_1x07_P2.54mm_Vertical", "J8", "XIAO 5V-D7",
                    XL + 15.24, XT, 0, RIGHT)
parts["D3"] = place("Diode_THT", "D_DO-41_SOD81_P10.16mm_Horizontal", "D3", "1N5819", 94, 30, 0,
                    {"1": "XIAO5V", "2": "+5V"})
parts["J6"] = place("Connector_PinSocket_2.54mm", "PinSocket_1x04_P2.54mm_Vertical", "J6", "I2C", 82, 30, 90,
                    {"1": "+3V3", "2": "GND", "3": "SDA", "4": "SCL"})

# 10k pull-downs on the buffer inputs keep the chains dark while the XIAO boots.
for i, ch in enumerate("ABCD"):
    parts[f"R{i + 1}"] = place("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                               f"R{i + 1}", "10k", 71 + 3.2 * i, 18, 90, {"1": f"D{ch}", "2": "GND"})

# Four chains: series resistor, PTC fuse, bulk capacitor, push-in terminal.
for i, ch in enumerate("ABCD"):
    cx = 16 + 26 * i
    parts[f"R{i + 5}"] = place("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                               f"R{i + 5}", "100", cx - 6, 42, 0, {"1": f"Y{ch}", "2": f"OUT{ch}"})
    parts[f"F{i + 2}"] = place("Fuse", "Fuse_Bourns_MF-RHT200", f"F{i + 2}", "MF-RHT200", cx - 6, 49, 0,
                               {"1": "+5V", "2": f"V{ch}"})
    parts[f"C{i + 2}"] = place("Capacitor_THT", "CP_Radial_D8.0mm_P3.50mm", f"C{i + 2}", "470uF 10V",
                               cx + 6, 49, 0, {"1": f"V{ch}", "2": "GND"})
    parts[f"J{i + 2}"] = place("village", "Phoenix_PTSA_1,5-3-3,5-F", f"J{i + 2}", f"CHAIN {ch}",
                               cx, 63, 180, {"1": f"V{ch}", "2": "GND", "3": f"OUT{ch}"})

for i, (x, y) in enumerate([(4, 34), (106, 40), (4, 66), (106, 66)], start=1):
    parts[f"H{i}"] = place("MountingHole", "MountingHole_3.2mm_M3", f"H{i}", "M3", x, y)

outline = pcbnew.PCB_SHAPE(board)
outline.SetShape(pcbnew.SHAPE_T_RECT)
outline.SetStart(at(0, 0))
outline.SetEnd(at(W, H))
outline.SetLayer(pcbnew.Edge_Cuts)
outline.SetWidth(pcbnew.FromMM(0.1))
board.Add(outline)

def text(value, x, y, size=1.0, layer=pcbnew.F_SilkS, angle=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetTextAngleDegrees(angle)
    t.SetText(value)
    t.SetPosition(at(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I_MM(size, size))
    t.SetTextThickness(pcbnew.FromMM(max(0.12, size * 0.15)))
    board.Add(t)


# Labels for soldering and wiring.
for i in range(4):
    ref = parts[f"R{i + 1}"].Reference()
    ref.SetPosition(at(71 + 3.2 * i, 20.6))
    ref.SetTextAngleDegrees(0)
    ref.SetTextSize(pcbnew.VECTOR2I_MM(0.8, 0.8))
    ref.SetTextThickness(pcbnew.FromMM(0.12))
text("The Nordic Advent Village v2.0", 25, 32.5, 1.3)
text("base board  ·  gnz.io/advent-2026", 25, 35.0, 1.0)
text("+5V", 7, 20.2, 0.9)
text("GND", 7, 7.2, 0.9)
text("T5A", 25.25, 12.8, 1.0)
text("K", 43, 10.4, 1.0)   # MBR1045 two-lead TO-220AC: pin 1 cathode, pin 2 anode
text("A", 48.08, 10.4, 1.0)
for i in range(4):
    parts[f"J{i + 2}"].Reference().SetVisible(False)   # the big A-D letters name the chains
text("USB-C", XL + 7.62, 2.6, 1.0)
text("XIAO ESP32S3", XL + 7.62, 16.0, 0.9, angle=90)
for k, name in enumerate(("3V3", "GND", "SDA", "SCL")):
    text(name, 82 + 2.54 * k, 34.2, 0.9, angle=90)
for i, ch in enumerate("ABCD"):
    cx = 16 + 26 * i
    text(ch, cx - 9.5, 58.5, 2.2)
    for dx, name in ((-3.5, "D"), (0, "G"), (3.5, "5V")):
        text(name, cx + dx, 68.4, 0.9)

# Routing. Ground is not routed: both copper layers are filled with GND.
import sys
from router import Router

POWER_REFS = ["J1", "F1", "D1", "D2", "C1", "F2", "F3", "F4", "F5", "D3"]
router = Router(board, ORIGIN, W, H)
plan = [("VIN", 1.5, None), ("+5V", 1.5, POWER_REFS)]
plan += [(f"V{ch}", 1.2, None) for ch in "ABCD"]
plan += [(f"Y{ch}", 0.4, None) for ch in "ABCD"]
plan += [(f"OUT{ch}", 0.4, None) for ch in "ABCD"]
plan += [(f"D{ch}", 0.4, None) for ch in "ABCD"]
plan += [("XIAO5V", 0.8, None), ("+5V", 0.5, None), ("+3V3", 0.4, None), ("SDA", 0.4, None), ("SCL", 0.4, None)]
for name, width, refs in plan:
    try:
        router.route(name, width, refs=refs)
    except RuntimeError as error:
        print(error, file=sys.stderr)

for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net("GND"))
    z.SetLocalClearance(pcbnew.FromMM(0.4))
    z.SetMinThickness(pcbnew.FromMM(0.3))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(pcbnew.FromMM(0.4))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.6))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline()
    o.NewOutline()
    for x, y in ((0.4, 0.4), (W - 0.4, 0.4), (W - 0.4, H - 0.4), (0.4, H - 0.4)):
        o.Append(at(x, y))
    board.Add(z)
pcbnew.ZONE_FILLER(board).Fill(board.Zones())

pcbnew.SaveBoard(str(OUT), board)

# White solder mask and black silkscreen, as on the house boards. KiCad's
# Python does not expose the stackup, so it goes into the saved file.
STACKUP = """		(stackup
			(layer "F.SilkS" (type "Top Silk Screen") (color "Black"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "White") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "White") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen") (color "Black"))
			(copper_finish "HAL lead-free")
			(dielectric_constraints no)
		)
"""
pcb = OUT.read_text()
pcb = pcb.replace("\t(setup\n", "\t(setup\n" + STACKUP, 1)
assert "(stackup" in pcb
OUT.write_text(pcb)
