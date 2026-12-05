"""Export the base board for JLCPCB (bare board, hand-soldered): Gerber zip
and a parts list for ordering through-hole parts.

Run with KiCad's bundled interpreter after build_base_board.py:
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 export_fab.py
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
BOARD = HERE / "base_board.kicad_pcb"
FAB = HERE / "fab"
GERBERS = FAB / "gerbers"
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
LAYERS = "F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts"

# What to buy for each value. Exact parts where the pinout or fit matters.
PARTS = {
    "5V IN": "Phoenix Contact MKDS 1,5/ 2-5,08 screw terminal, 2-pole, 5.08 mm",
    "T5A 5x20": "Schurter OGN 0031.8201 5x20 mm fuse holder + 5x20 mm T5A (slow-blow) 250 V fuse, plus spares",
    "MBR1045": "Littelfuse MBR1045, 10 A 45 V Schottky, TWO-lead TO-220AC (pin 1 cathode). Not MBR1045CT",
    "SA5.0A": "Littelfuse SA5.0A TVS diode, 5.0 V, DO-15 (DO-204AC)",
    "1000uF 10V": "Aluminium electrolytic 1000 uF, >= 10 V, radial, 10 mm diameter, 5.0 mm pitch",
    "470uF 10V": "Aluminium electrolytic 470 uF, >= 10 V, radial, 8 mm diameter, 3.5 mm pitch",
    "100nF": "Ceramic capacitor 100 nF, 50 V, 5.0 mm pitch",
    "SN74AHCT125N": "Texas Instruments SN74AHCT125N (DIP-14) + 14-pin DIP socket",
    "10k": "Resistor 10 kOhm, 0.25 W, axial (DIN0207)",
    "100": "Resistor 100 Ohm, 0.25 W, axial (DIN0207)",
    "1N5819": "1N5819 Schottky diode, DO-41",
    "MF-RHT200": "Bourns MF-RHT200 resettable fuse, 2.0 A hold, 3.8 A trip, radial 5.1 mm",
    "CHAIN": "Phoenix Contact PTSA 1,5/ 3-3,5-F (1984976), push-in, 3-pole",
    "I2C": "Female header 1x4, 2.54 mm (optional, for a clock module)",
    "XIAO": "Female header 1x7, 2.54 mm (male headers soldered to the XIAO)",
}


def run(*args):
    result = subprocess.run([CLI, *args], capture_output=True, text=True)
    if result.returncode:
        sys.exit(result.stdout + result.stderr)


def main():
    FAB.mkdir(exist_ok=True)
    report = FAB / "drc.rpt"
    run("pcb", "drc", "--severity-all", "--format", "report", "-o", str(report), str(BOARD))
    if any(int(n) for n in re.findall(r"Found (\d+) ", report.read_text())):
        sys.exit(f"DRC is not clean, see {report}")
    report.unlink()

    shutil.rmtree(GERBERS, ignore_errors=True)
    GERBERS.mkdir(parents=True)
    run("pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask", "--check-zones",
        "-o", str(GERBERS), str(BOARD))
    run("pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm",
        "--excellon-separate-th", "-o", str(GERBERS), str(BOARD))
    with zipfile.ZipFile(FAB / "base_board_gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(GERBERS.iterdir()):
            z.write(path, path.name)

    board = pcbnew.LoadBoard(str(BOARD))
    groups = defaultdict(list)
    for fp in board.GetFootprints():
        if fp.GetReference().startswith("H"):
            continue
        value = fp.GetValue()
        key = next(k for k in PARTS if value.startswith(k))
        groups[key].append(fp.GetReference())

    def natural(ref):
        return re.sub(r"\d+", lambda m: m.group().zfill(4), ref)

    with (FAB / "base_board_parts.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Qty", "References", "Part"])
        for key, refs in sorted(groups.items(), key=lambda g: natural(sorted(g[1], key=natural)[0])):
            refs.sort(key=natural)
            w.writerow([len(refs), " ".join(refs), PARTS[key]])
    print((FAB / "base_board_parts.csv").read_text())


if __name__ == "__main__":
    main()
