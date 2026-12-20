"""Export the house board for JLCPCB: Gerbers + drill (zip), BOM and CPL.

Run with KiCad's bundled interpreter after build_house_board.py:
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 export_jlcpcb.py

The export stops if KiCad's design rule check finds any violation.
"""
import csv
import re
import shutil
import subprocess
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
BOARD = HERE / "house_board.kicad_pcb"
FAB = HERE / "fab"
GERBERS = FAB / "gerbers"
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
LAYERS = "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts"

# LCSC numbers by part value, checked on jlcpcb.com/partdetail.
LCSC = {
    "SKC6812RGBW-WS": "C5378724",  # OPSCO, warm white 2800-3200 K, Extended
    "100nF": "C14663",             # Yageo CC0603KRX7R9BB104, 50 V X7R, Basic
    "10uF": "C15850",              # Samsung CL21A106KAYNNNE, 25 V X5R
    "330": "C23138",               # UNI-ROYAL 0603WAF3300T5E, 1 %
}


def run(*args):
    result = subprocess.run([CLI, *args], capture_output=True, text=True)
    if result.returncode:
        sys.exit(result.stdout + result.stderr)
    return result.stdout


def check_drc():
    report = FAB / "drc.rpt"
    run("pcb", "drc", "--severity-all", "--format", "report", "-o", str(report), str(BOARD))
    text = report.read_text()
    counts = [int(n) for n in re.findall(r"Found (\d+) ", text)]
    if any(counts):
        sys.exit(f"DRC is not clean, see {report}")
    report.unlink()


def export_gerbers():
    shutil.rmtree(GERBERS, ignore_errors=True)
    GERBERS.mkdir(parents=True)
    run("pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask",
        "--check-zones", "-o", str(GERBERS), str(BOARD))
    run("pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm",
        "--excellon-separate-th", "-o", str(GERBERS), str(BOARD))
    archive = FAB / "house_board_gerbers.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(GERBERS.iterdir()):
            z.write(path, path.name)
    return archive


def export_bom_cpl():
    board = pcbnew.LoadBoard(str(BOARD))
    groups = defaultdict(list)
    placements = []
    for fp in board.GetFootprints():
        if fp.GetAttributes() & (pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_BOARD_ONLY):
            continue
        if fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_POS_FILES:
            continue
        value = fp.GetValue()
        if value not in LCSC:
            sys.exit(f"No LCSC number for {fp.GetReference()} ({value})")
        footprint = str(fp.GetFPID().GetLibItemName())
        groups[(value, footprint, LCSC[value])].append(fp.GetReference())
        pos = fp.GetPosition()
        placements.append((fp.GetReference(), pcbnew.ToMM(pos.x), -pcbnew.ToMM(pos.y),
                           "Top" if fp.GetLayer() == pcbnew.F_Cu else "Bottom",
                           fp.GetOrientationDegrees() % 360))

    def natural(ref):
        return re.sub(r"\d+", lambda m: m.group().zfill(4), ref)

    with (FAB / "house_board_bom.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Quantity"])
        for (value, footprint, lcsc), refs in sorted(groups.items(), key=lambda g: natural(g[1][0])):
            refs.sort(key=natural)
            w.writerow([value, ",".join(refs), footprint, lcsc, len(refs)])

    # Same coordinate frame as the Gerbers: KiCad absolute, Y up.
    with (FAB / "house_board_cpl.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for ref, x, y, layer, rot in sorted(placements, key=lambda p: natural(p[0])):
            w.writerow([ref, f"{x:.3f}mm", f"{y:.3f}mm", layer, f"{rot:g}"])
    return groups


def main():
    FAB.mkdir(exist_ok=True)
    check_drc()
    archive = export_gerbers()
    groups = export_bom_cpl()
    print(f"Gerbers: {archive.relative_to(HERE)} ({len(list(GERBERS.iterdir()))} files)")
    for (value, footprint, lcsc), refs in groups.items():
        print(f"  {lcsc:9} {value:15} {footprint:22} x{len(refs)}  {','.join(refs)}")


if __name__ == "__main__":
    main()
