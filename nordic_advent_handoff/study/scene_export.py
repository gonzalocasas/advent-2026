"""Export the detailed COMPAS scene for the optional Blender still render."""
from .geometry import base_meshes
import argparse
import json
from pathlib import Path

from .geometry import fence_mesh, parts
from .base_station import scene_stations
from .construction import CROSSPIECE_COLOR
from .topside_tray import scene_pixels
from .facade import detailed_parts
from .materials import FILAMENTS, preview_color
from .model import Parameters, fence_runs, make_layout, reveal_order, square_bounds
from .scenery import SNOW, batch, scenery


def export_scene(output,houses,p,order,day,variant):
    detailed=variant=="clusters"
    boards, carriers = scene_stations(houses,p) if detailed else (base_meshes(p), [])
    opaque=[]
    opaque.extend((fence_mesh(run),"#d9c29e") for run in fence_runs(houses,p,variant))
    if detailed:
        opaque.extend(scenery(houses,p))
    windows=[]
    house_meshes=[(mesh,"#bba47c",0,{"part_id":f"house-{number:02}-led-tray","group":"LED trays"})
                  for number,mesh in carriers]
    house_meshes.extend((m,c,0.,{"group":"LED trays"}) for m,c in scene_pixels(houses,p) if detailed)
    for h in houses:
        body,roof,panes=detailed_parts(h,p) if detailed else parts(h,p)
        for component,mesh,filament in (("body",body,h.body_filament),("roof",roof,h.roof_filament)):
            house_meshes.append((mesh,preview_color(filament),0,
                                 {"part_id":f"house-{h.id:02}-{component}","filament_id":filament,"group":"Lift-off houses"}))
        assigned=order.index(h.id)+1
        strength = 0 if assigned>day else 5.8 if assigned==day else 3.2
        windows.extend((pane,"#ffd18f" if strength else "#41464a",strength) for pane in panes)
    meshes=[]
    scenery_meshes=[(m,c,0,{}) for m,c in batch(opaque)]
    wood=[]
    for mesh in boards:
        if mesh.attributes.get("board_role")=="crosspiece":
            wood.append((mesh,CROSSPIECE_COLOR,0,{"group":"Wood base","part_id":mesh.name}))
        else:
            wood.append((mesh,SNOW,0,{"group":"Wood base"}))
    for mesh,color,strength,metadata in wood+scenery_meshes+house_meshes+[(*pane,{"group":"Lift-off houses"}) for pane in windows]:
        vertices,faces=mesh.to_vertices_and_faces()
        meshes.append({"vertices":vertices,"faces":faces,"color":color,
                       "emission":strength,**metadata})
    square=square_bounds(houses,p) if detailed else None
    center=(square[0]+square[2])/2 if square is not None else p.width/2
    output.write_text(json.dumps({"width_mm":p.width,"depth_mm":p.depth,
                                  "closeup_x_mm":center,"filaments":FILAMENTS,"meshes":meshes},
                                 separators=(",",":")))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--day",type=int,default=24,choices=range(25))
    args=parser.parse_args()
    p=Parameters()
    export_scene(args.output,make_layout(p),p,reveal_order(),args.day,"clusters")


if __name__ == "__main__":
    main()
