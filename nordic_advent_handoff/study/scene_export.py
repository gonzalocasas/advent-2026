"""Export the detailed COMPAS scene for the optional Blender still render."""
from .geometry import base_meshes
import argparse
import json
from pathlib import Path

from .geometry import fence_mesh, parts
from .base_station import scene_stations
from .construction import CROSSPIECE_COLOR
from .v2_scene import (EXPLODE_BASE_BOARD, EXPLODE_BOARD, EXPLODE_BODY, EXPLODE_LID, EXPLODE_ROOF,
                       base_station, chain_cables, house_boards)
from .facade import detailed_parts
from .materials import FILAMENTS, preview_color
from .model import Parameters, fence_runs, make_layout, reveal_order, square_bounds
from .scenery import SNOW, batch, scenery


def export_scene(output,houses,p,order,day,variant):
    """Write the v2 village as JSON meshes. Each mesh carries its explode offset."""
    detailed=variant=="clusters"
    boards, _ = scene_stations(houses,p) if detailed else (base_meshes(p), [])
    opaque=[]
    opaque.extend((fence_mesh(run),"#d9c29e") for run in fence_runs(houses,p,variant))
    if detailed:
        opaque.extend(scenery(houses,p))
    windows=[]
    house_meshes=[]
    if detailed:
        house_meshes.extend((m,c,0.,{"group":"House boards","explode":EXPLODE_BOARD})
                            for m,c in house_boards(houses,p))
        box,base_board,lid=base_station(p.depth)
        house_meshes.extend((m,c,0.,{"group":"Base board box"}) for m,c in box)
        house_meshes.extend((m,c,0.,{"group":"Base board box","explode":EXPLODE_BASE_BOARD})
                            for m,c in base_board)
        house_meshes.extend((m,c,0.,{"group":"Base board box","explode":EXPLODE_LID}) for m,c in lid)
        house_meshes.extend((m,c,0.,{"group":"Chain cables"}) for m,c in chain_cables(houses,p))
    for h in houses:
        body,roof,panes=detailed_parts(h,p,pcb=True) if detailed else parts(h,p)
        for component,mesh,filament,offset in (("body",body,h.body_filament,EXPLODE_BODY),
                                                ("roof",roof,h.roof_filament,EXPLODE_ROOF[h.band])):
            house_meshes.append((mesh,preview_color(filament),0,
                                 {"part_id":f"house-{h.id:02}-{component}","filament_id":filament,
                                  "group":"Lift-off houses","explode":offset}))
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
    for mesh,color,strength,metadata in wood+scenery_meshes+house_meshes+[(*pane,{"group":"Lift-off houses","explode":EXPLODE_BODY}) for pane in windows]:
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
