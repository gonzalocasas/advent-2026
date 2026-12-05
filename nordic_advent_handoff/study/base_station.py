"""Export the above-deck trays, printable bodies, and wood wire-hole plan."""

import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import trimesh

from .facade import hollow_body
from .geometry import base_meshes, from_trimesh, terrace_mesh, to_trimesh
from .materials import BEIGE, WHITE_OAK, house_body_filename
from .model import House, Parameters, WIRE_HOLE_DIAMETER, wire_slots
from .topside_tray import make_tray, tray_filename


LAYOUT = Path("outputs/clusters/layout.json")
OUTPUT = Path("outputs/base")


def scene_stations(houses, params):
    """Return the deck with two wire bores per station, plus the placed trays."""
    deck = base_meshes(params)
    terrace = terrace_mesh(houses, params)
    if terrace is not None:
        deck.append(terrace)
    cutters, carriers, shapes = [], [], {}
    for house in houses:
        if not house.tray_height:
            continue
        filename = tray_filename(house)
        if filename not in shapes:
            shapes[filename] = make_tray(house, params)
        tray = shapes[filename].copy()
        tray.apply_translation((house.x, house.y, house.body_z(params)))
        carriers.append((house.id, from_trimesh(tray)))
        for x,y in wire_slots(house):
            # Reach through an underside crosspiece as well as the two rear layers.
            drill = trimesh.creation.cylinder(radius=WIRE_HOLE_DIAMETER/2, height=38, sections=16)
            drill.apply_translation((house.x+x, house.y+y, params.base_height))
            cutters.append(drill)

    boards = []
    for mesh in deck:
        board = to_trimesh(mesh)
        nearby = [c for c in cutters if (c.bounds[0] < board.bounds[1]).all()
                  and (board.bounds[0] < c.bounds[1]).all()]
        if nearby:
            board = trimesh.boolean.difference([board, *nearby], engine="manifold")
        drilled = from_trimesh(board)
        drilled.attributes.update(mesh.attributes)
        drilled.name = mesh.name
        boards.append(drilled)
    return boards, carriers


def write_template(path, house):
    """Full-size drill guide for one body parked centrally on a 97 mm sample."""
    ox,oy = 65,73
    svg = ET.Element("svg", {"xmlns":"http://www.w3.org/2000/svg", "width":"130mm",
                             "height":"150mm", "viewBox":"0 0 130 150"})
    ET.SubElement(svg,"rect",width="130",height="150",fill="white")
    ink = {"stroke":"#26373d","stroke-width":".25","fill":"none"}
    text = {"font-family":"sans-serif","text-anchor":"middle","fill":"#26373d"}

    def label(x,y,content,size=3):
        ET.SubElement(svg,"text",x=str(x),y=str(y),**text,
                      **{"font-size":str(size)}).text=content

    label(ox,12,f"Tray {house.w:g} × {house.d:g} mm · wood wire holes",5)
    label(ox,19,"Top view · print at 100%")
    for w,d,dashed in ((97,97,False),(house.w,house.d,True)):
        ET.SubElement(svg,"rect",x=str(ox-w/2),y=str(oy-d/2),width=str(w),
                      height=str(d),**ink,**({"stroke-dasharray":"1.2 1"} if dashed else {}))
    for name,(x,y) in zip(("IN","OUT"),wire_slots(house),strict=True):
        cx,cy = ox+x,oy-y
        ET.SubElement(svg,"circle",cx=str(cx),cy=str(cy),r=str(WIRE_HOLE_DIAMETER/2),**ink)
        ET.SubElement(svg,"path",d=f"M{cx-1},{cy}h2 M{cx},{cy-1}v2",**ink)
        label(cx,cy-5,f"{name} Ø{WIRE_HOLE_DIAMETER:g}")
    label(ox,115,"FRONT OF HOUSE")
    ET.SubElement(svg,"path",d="M40,132h50 M40,130v4 M90,130v4",**ink)
    label(ox,140,"Scale check · line measures 50 mm")
    path.write_bytes(ET.tostring(svg,encoding="utf-8"))


def generate(layout_path, output):
    layout = json.loads(layout_path.read_text())
    params = Parameters(**layout["parameters"])
    trays, bodies = output/"trays", output.parent/"house-bodies"
    trays.mkdir(parents=True,exist_ok=True)
    bodies.mkdir(parents=True,exist_ok=True)
    generated = set()
    obsolete_bodies = []
    for data in layout["houses"]:
        house = House(**data)
        if not house.tray_height:
            raise ValueError("Generate print files from the current tray layout")
        filename = house_body_filename(house.id,house.body_filament)
        hollow_body(house,params).export(bodies/filename)
        obsolete_bodies.append(bodies/f"house-{house.id:02}-body.stl")
        for filament_id in (BEIGE,WHITE_OAK):
            stale = house_body_filename(house.id,filament_id)
            if stale != filename:
                obsolete_bodies.append(bodies/stale)
        filename = tray_filename(house)
        if filename not in generated:
            make_tray(house,params).export(trays/filename)
            write_template(trays/filename.replace(".stl","-wood-template.svg"), house)
            generated.add(filename)
    for old in obsolete_bodies:
        old.unlink(missing_ok=True)
    return generated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout",type=Path,default=LAYOUT)
    parser.add_argument("--output",type=Path,default=OUTPUT)
    args = parser.parse_args()
    trays = generate(args.layout,args.output)
    print(f"Exported 24 house bodies and {len(trays)} tray patterns to {args.output.parent}")


if __name__ == "__main__":
    main()
