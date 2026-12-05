"""Print the assembled wood base's wire-hole centers on four full-scale A4 sheets."""

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle


# Board X span and a registration mark measured from the left end. Both
# strips on a sheet use the same X mark, but register on different edges.
SHEETS = ((0, 260, 0), (260, 535, 300), (562, 835, 600), (832, 1097, 1000))
INK = "#202529"
GUIDE = "#666c70"


def read_holes(layout, csv_path):
    with csv_path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    crosspieces = [(board["origin"], board["size"]) for board in layout["wood_boards"]
                   if board.get("role") == "crosspiece"]
    holes = []
    for row in rows:
        x, y, diameter = (float(row[key]) for key in ("x_mm", "y_mm", "nominal_diameter_mm"))
        on_crosspiece = any(
            bx < x < bx+w and by < y < by+d
            for (bx, by, _), (w, d, _) in crosspieces
        )
        holes.append((int(row["house_id"]), row["slot"], x, y, diameter, on_crosspiece))
    expected = {(house["id"], slot) for house in layout["houses"] for slot in ("IN", "OUT")}
    if len(holes) != len(expected) or {(h[0], h[1]) for h in holes} != expected:
        raise ValueError("Wire-hole coordinates must include one IN and OUT for every house")
    return holes


def draw_strip(ax, holes, span, y_origin, paper_y, title, align_to, drilling):
    start, end, datum = span
    left = (297 - (end - start)) / 2
    right = 297 - left
    datum_x = left + datum - start
    ax.plot([left, right], [paper_y, paper_y], "--", color=GUIDE, lw=.7)
    ax.plot([datum_x, datum_x], [paper_y-3, paper_y+3], color=INK, lw=1.2)
    ax.text(datum_x, paper_y+4.6, f"X = {datum} mm", fontsize=8, weight="bold", va="bottom",
            ha="left" if datum == start else "center", color=INK)
    ax.text(148.5, paper_y-5.8, f"TRIM HERE  |  Align this edge with {align_to}",
            fontsize=8, ha="center", va="top", color=GUIDE)
    label_y = paper_y + (64 if y_origin else 44)
    ax.text(left, label_y, title, fontsize=10, weight="bold", va="bottom", color=INK)
    ax.text(left, label_y-6, drilling, fontsize=8,
            va="bottom", color=GUIDE)

    for house, slot, x, y, diameter, crosspiece in holes:
        cx, cy = left + x - start, paper_y + y - y_origin
        radius = diameter / 2
        ax.add_patch(Circle((cx, cy), radius, fill=False, edgecolor=INK, lw=.55))
        if crosspiece:
            ax.add_patch(Circle((cx, cy), radius+1.1, fill=False, edgecolor=INK, lw=.55))
        ax.plot([cx-1.5, cx+1.5], [cy, cy], color=INK, lw=.65)
        ax.plot([cx, cx], [cy-1.5, cy+1.5], color=INK, lw=.65)
        ax.text(cx,cy+4.5,f"{house:02} {slot}",fontsize=8,ha="center",va="bottom",color=INK)


def make_pdf(layout_path, csv_path, output):
    layout = json.loads(layout_path.read_text())
    base = layout["base"]
    step = layout["rear_terrace"]
    if (base["width"], base["depth"], step["deck_start_y"]) != (1097, 291, 194):
        raise ValueError("These four sheets are laid out for the 1097 x 291 mm stepped deck")
    holes = read_holes(layout, csv_path)
    if any(sum(start+4 < hole[2] < end-4 for start,end,_ in SHEETS) != 1 for hole in holes):
        raise ValueError("Each drill center must belong to exactly one sheet")

    output.parent.mkdir(parents=True, exist_ok=True)
    metadata = {"Title":"Advent Village - wood drill templates",
                "Subject":"Full-scale A4 landscape LED wire holes"}
    with PdfPages(output, metadata=metadata) as pdf:
        for number, span in enumerate(SHEETS, 1):
            start, end, datum = span
            visible = [hole for hole in holes if start+4 < hole[2] < end-4]
            front = [hole for hole in visible if hole[3] < step["deck_start_y"]]
            rear = [hole for hole in visible if hole[3] >= step["deck_start_y"]]
            fig = plt.figure(figsize=(297/25.4,210/25.4), facecolor="white")
            ax = fig.add_axes([0,0,1,1], xlim=(0,297), ylim=(0,210))
            ax.set_axis_off()
            ax.text(11,200,"Advent Village drill template",fontsize=16,weight="bold",va="center",color=INK)
            ax.text(286,200,f"{number} / {len(SHEETS)}",fontsize=11,weight="bold",ha="right",va="center",color=INK)
            ax.text(11,193,"A4 landscape  |  Actual size (100%)  |  Measure both scale bars  |  Check below for screws before drilling",
                    fontsize=9,va="center",color=GUIDE)
            draw_strip(ax,front,span,0,105,"FRONT ROW","the front of the main deck",
                       "5 mm bores through 9 mm of wood  |  Double ring through 18 mm")
            draw_strip(ax,rear,span,194,24,"REAR ROW","the front lip of the raised rear board",
                       "5 mm bores through 18 mm of wood  |  Double ring through 27 mm")
            ax.plot([224,274,274],[118,118,143],color=INK,lw=.8)
            ax.vlines([224,274],116,120,color=INK,lw=.8)
            ax.hlines(143,272,276,color=INK,lw=.8)
            ax.text(249,120,"50 mm",ha="center",va="bottom",fontsize=8,color=INK)
            ax.text(271,132,"25 mm",ha="right",va="center",fontsize=8,color=INK)
            split = "  |  House 07 IN on sheet 2, OUT on sheet 3" if number in (2,3) else ""
            ax.text(11,10,f"Mark X = {datum} mm from the left on both wood edges. Match the ticks, then mark the crosshairs.{split}",
                    fontsize=8,va="center",color=INK)
            pdf.savefig(fig)
            plt.close(fig)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    make_pdf(root/"outputs/clusters/layout.json", root/"wiring/wire-holes.csv",
             root/"outputs/base/village-drill-templates-a4.pdf")
