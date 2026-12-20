"""Generate the house board with KiCad's own Python.

Run with KiCad's bundled interpreter:
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 build_house_board.py

Coordinates below are house coordinates in millimetres: origin at the house
centre, X to the right, Y towards the back (as in study/model.py). KiCad's Y
axis points down, so `at()` flips Y.
"""
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
KICAD_FP = Path("/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints")
OUT = HERE / "house_board.kicad_pcb"

ORIGIN = (150.0, 100.0)               # board centre on the KiCad sheet
BOARD_W, BOARD_D = 61.1, 64.1         # fits the 65 x 68 mm house pocket
CORNER = 1.0

# Light positions match the floor openings of a 65 x 68 mm house (study/model.py).
LEDS = {"LED1": (-23.0, -6.8, 0), "LED2": (0.0, -24.5, 180), "LED3": (23.0, -6.8, 180)}
SCREWS = [(-10.0, 16.0), (10.0, 16.0)]
WIRE_Y = 1.7                           # deck hole centres at (+-25, 1.7)
HOLE_PITCH = 3.5
RELIEF_DRILL = 1.6
PAD_W, PAD_H = 2.6, 4.0
PAD_Y = WIRE_Y + RELIEF_DRILL / 2 + 1.0 + PAD_H / 2

SIGNAL, POWER = 0.3, 0.8


def at(x, y):
    return pcbnew.VECTOR2I_MM(ORIGIN[0] + x, ORIGIN[1] - y)


board = pcbnew.BOARD()
board.SetCopperLayerCount(2)
settings = board.GetDesignSettings()
settings.m_TrackMinWidth = pcbnew.FromMM(0.15)
settings.m_MinClearance = pcbnew.FromMM(0.15)
settings.m_ViasMinSize = pcbnew.FromMM(0.5)
settings.m_MinThroughDrill = pcbnew.FromMM(0.3)

nets = {}
for name in ("+5V", "GND", "DIN", "D1", "D2", "D3", "D4", "DOUT"):
    net = pcbnew.NETINFO_ITEM(board, name)
    board.Add(net)
    nets[name] = net


def footprint(lib, name, ref, value, x, y, angle=0):
    fp = pcbnew.FootprintLoad(str(lib), name)
    fp.SetReference(ref)
    fp.SetValue(value)
    fp.SetPosition(at(x, y))
    fp.SetOrientationDegrees(angle)
    fp.Reference().SetVisible(False)   # assembly uses the position file
    board.Add(fp)
    return fp


def connect(fp, pin_nets):
    for pad in fp.Pads():
        if pad.GetNumber() in pin_nets:
            pad.SetNet(nets[pin_nets[pad.GetNumber()]])


def pad_xy(fp, number):
    pos = next(p for p in fp.Pads() if p.GetNumber() == number).GetPosition()
    return pcbnew.ToMM(pos.x) - ORIGIN[0], ORIGIN[1] - pcbnew.ToMM(pos.y)


def track(points, net, width=SIGNAL, layer=pcbnew.F_Cu):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(at(x1, y1))
        t.SetEnd(at(x2, y2))
        t.SetWidth(pcbnew.FromMM(width))
        t.SetLayer(layer)
        t.SetNet(nets[net])
        board.Add(t)


def via(x, y, net="GND"):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(at(x, y))
    v.SetWidth(pcbnew.FromMM(0.6))
    v.SetDrill(pcbnew.FromMM(0.3))
    v.SetNet(nets[net])
    board.Add(v)


def text(value, x, y, size=1.0, layer=pcbnew.F_SilkS, angle=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetMirrored(layer == pcbnew.B_SilkS)
    t.SetText(value)
    t.SetPosition(at(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I_MM(size, size))
    t.SetTextThickness(pcbnew.FromMM(size * 0.15))
    t.SetTextAngleDegrees(angle)
    board.Add(t)


# Outline with rounded corners.
hw, hd = BOARD_W / 2, BOARD_D / 2
outline = pcbnew.PCB_SHAPE(board)
outline.SetShape(pcbnew.SHAPE_T_RECT)
outline.SetStart(at(-hw, hd))
outline.SetEnd(at(hw, -hd))
outline.SetCornerRadius(pcbnew.FromMM(CORNER)) if hasattr(outline, "SetCornerRadius") else None
outline.SetLayer(pcbnew.Edge_Cuts)
outline.SetWidth(pcbnew.FromMM(0.1))
board.Add(outline)

lib = HERE / "village.pretty"
caps = KICAD_FP / "Capacitor_SMD.pretty"
res = KICAD_FP / "Resistor_SMD.pretty"
holes = KICAD_FP / "MountingHole.pretty"

# LEDs: 1 GND, 2 DIN, 3 VDD, 4 DOUT.
led_nets = {"LED1": ("D1", "D2"), "LED2": ("D2", "D3"), "LED3": ("D3", "D4")}
leds = {}
for ref, (x, y, angle) in LEDS.items():
    fp = footprint(lib, "SKC6812RGBW_5050", ref, "SKC6812RGBW-WS", x, y, angle)
    din, dout = led_nets[ref]
    connect(fp, {"1": "GND", "2": din, "3": "+5V", "4": dout})
    leds[ref] = fp

# One 100 nF capacitor beside each LED's VDD pad, GND end through a via.
for i, (ref, fp) in enumerate(leds.items(), start=1):
    vx, vy = pad_xy(fp, "3")
    gx, gy = pad_xy(fp, "1")
    cx = (vx + gx) / 2
    cy = vy + (2.6 if vy > gy else -2.6)
    c = footprint(caps, "C_0603_1608Metric", f"C{i}", "100nF", cx, cy, 0)
    connect(c, {"1": "+5V", "2": "GND"})

# Wire entries: three relief holes over each deck hole, pads towards the back.
order = {"IN": ("+5V", "GND", "DIN"), "OUT": ("+5V", "GND", "DOUT")}
entry_pads = {}
for side, sign in (("IN", -1), ("OUT", 1)):
    for k, net in enumerate(order[side]):
        x = sign * (25.0 + HOLE_PITCH) - sign * k * HOLE_PITCH  # outer to inner
        fp = pcbnew.FOOTPRINT(board)
        fp.SetReference(f"J{1 if side == 'IN' else 2}{k + 1}")
        fp.SetValue(f"{side} {net}")
        fp.SetPosition(at(x, WIRE_Y))
        fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        relief = pcbnew.PAD(fp)
        relief.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
        relief.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        relief.SetDrillSize(pcbnew.VECTOR2I_MM(RELIEF_DRILL, RELIEF_DRILL))
        relief.SetSize(pcbnew.VECTOR2I_MM(RELIEF_DRILL, RELIEF_DRILL))
        relief.SetLayerSet(pcbnew.LSET.AllCuMask())
        relief.SetPosition(at(x, WIRE_Y))
        fp.Add(relief)
        solder = pcbnew.PAD(fp)
        solder.SetNumber("1")
        solder.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        solder.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT)
        solder.SetRoundRectRadiusRatio(0.15)
        solder.SetSize(pcbnew.VECTOR2I_MM(PAD_W, PAD_H))
        layers = pcbnew.LSET()
        for layer in (pcbnew.F_Cu, pcbnew.F_Mask):
            layers.AddLayer(layer)
        solder.SetLayerSet(layers)
        solder.SetPosition(at(x, PAD_Y))
        solder.SetNet(nets[net])
        fp.Add(solder)
        board.Add(fp)
        entry_pads[(side, net)] = (x, PAD_Y)
        label = {"+5V": "5V", "GND": "G", "DIN": "D", "DOUT": "D"}[net]
        text(label, x, PAD_Y + PAD_H / 2 + 1.2, 1.0)
    text(f"{side}", sign * 25.0, PAD_Y + PAD_H / 2 + 3.2, 1.4)

# Series resistors at the board input and output (datasheet application circuit).
r1 = footprint(res, "R_0603_1608Metric", "R1", "330", -18.0, PAD_Y, 90)
connect(r1, {"1": "D1", "2": "DIN"})
r2 = footprint(res, "R_0603_1608Metric", "R2", "330", 18.0, PAD_Y, 90)
connect(r2, {"1": "D4", "2": "DOUT"})

# Bulk capacitor at the input.
c4 = footprint(caps, "C_0805_2012Metric", "C4", "10uF", -13.0, PAD_Y, 90)
connect(c4, {"1": "+5V", "2": "GND"})

for i, (x, y) in enumerate(SCREWS, start=1):
    footprint(holes, "MountingHole_3.2mm_M3", f"H{i}", "M3", x, y)

text("The Nordic Advent Village v2.0", 0, 26.5, 1.3)
text("gnz.io/advent-2026", 0, 24.0, 1.1)
text("IN > left > front > right > OUT", 0, 20.8, 0.9)
text("FRONT", 0, -30.0, 1.0)


# Data, top layer: IN pad > R1 > left > front > right > R2 > OUT pad.
track([(-21.5, 6.325), (-18.0, 6.325)], "DIN")
track([(-18.0, 4.675), (-18.0, -3.0), (-20.8, -5.2)], "D1")
track([(-25.2, -8.4), (-25.2, -11.0), (-10.5, -26.1), (-2.2, -26.1)], "D2")
track([(2.2, -22.9), (6.0, -22.9), (20.8, -8.4)], "D3")
track([(25.2, -5.2), (25.2, -3.2), (18.0, -3.2), (18.0, 4.675)], "D4")
track([(18.0, 6.325), (21.5, 6.325)], "DOUT")

# Ground: short stubs to vias into the bottom plane.
for (px, py), (vx, vy) in [((-20.8, -8.4), (-20.8, -9.9)), ((-2.2, -22.9), (-2.2, -21.4)),
                           ((20.8, -5.2), (18.9, -5.2)), ((-22.225, -2.6), (-22.225, -1.3)),
                           ((0.775, -28.7), (2.0, -28.7)), ((23.775, -11.0), (25.1, -11.0)),
                           ((-13.0, 6.45), (-13.0, 7.8)), ((-25.0, 5.5), (-25.0, 8.4)),
                           ((25.0, 5.5), (25.0, 8.4))]:
    track([(px, py), (vx, vy)], "GND", POWER if (px, py) in ((-25.0, 5.5), (25.0, 5.5)) else 0.4)
    via(vx, vy)


def zone(net, layer, priority=0):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(nets[net])
    z.SetAssignedPriority(priority)
    z.SetLocalClearance(pcbnew.FromMM(0.3))
    z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(pcbnew.FromMM(0.3))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.5))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    outline = z.Outline()
    outline.NewOutline()
    m = 0.3
    for x, y in ((-hw + m, -hd + m), (hw - m, -hd + m), (hw - m, hd - m), (-hw + m, hd - m)):
        outline.Append(at(x, y))
    board.Add(z)
    return z


zone("+5V", pcbnew.F_Cu)
zone("GND", pcbnew.B_Cu)
pcbnew.ZONE_FILLER(board).Fill(board.Zones())

def silk_poly(points, width=0.2, layer=pcbnew.F_SilkS, fill=False):
    shape = pcbnew.PCB_SHAPE(board)
    shape.SetShape(pcbnew.SHAPE_T_POLY)
    shape.SetPolyPoints([at(x, y) for x, y in points])
    shape.SetLayer(layer)
    shape.SetWidth(pcbnew.FromMM(width))
    shape.SetFilled(fill)
    board.Add(shape)


# Nordic eight-pointed star where the gift sits.
import math
STAR = (0.0, -1.5)
star = []
for i in range(16):
    r = 6.5 if i % 2 == 0 else 2.9
    a = math.pi / 2 + i * math.pi / 8
    star.append((STAR[0] + r * math.cos(a), STAR[1] + r * math.sin(a)))
silk_poly(star, 0.15, fill=True)

# Write-in field for the house number.
text("HOUSE", -4.2, 10.0, 1.2)
box = pcbnew.PCB_SHAPE(board)
box.SetShape(pcbnew.SHAPE_T_RECT)
box.SetStart(at(0.8, 12.0))
box.SetEnd(at(8.6, 8.0))
box.SetLayer(pcbnew.F_SilkS)
box.SetWidth(pcbnew.FromMM(0.2))
board.Add(box)

# QR code to the project page.
qr = pcbnew.PCB_BARCODE(board)
qr.SetKind(pcbnew.BARCODE_T_QR_CODE)
qr.SetText("https://gnz.io/advent-2026")
qr.SetErrorCorrection(pcbnew.BARCODE_ECC_T_M)
qr.SetShowText(False)
qr.SetLayer(pcbnew.F_SilkS)
qr.SetWidth(pcbnew.FromMM(10.0))
qr.SetHeight(pcbnew.FromMM(10.0))
qr.SetPosition(at(0.0, -14.3))
board.Add(qr)

# Hidden note on the underside, readable when a board comes out.
text("Printed in 2026,", 0, -12.0, 1.6, pcbnew.B_SilkS)
text("42 gigatokens before AI takeover", 0, -15.0, 1.4, pcbnew.B_SilkS)

pcbnew.SaveBoard(str(OUT), board)


# White solder mask and black silkscreen on both sides: the white board
# reflects more light up into the house. KiCad's Python does not expose the
# stackup, so it goes into the saved file in KiCad's own format.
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
assert "(stackup" not in pcb
pcb = pcb.replace("\t(setup\n", "\t(setup\n" + STACKUP, 1)
assert "(stackup" in pcb
OUT.write_text(pcb)
print("pads", {k: (round(a, 2), round(b, 2)) for k, a, b in
               [(f"{r}.{n}", *pad_xy(fp, n)) for r, fp in leds.items() for n in "1234"]})
print("r1", [pad_xy(r1, n) for n in "12"], "r2", [pad_xy(r2, n) for n in "12"],
      "c4", [pad_xy(c4, n) for n in "12"])
print("entries", entry_pads)
