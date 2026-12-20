"""Decorative COMPAS meshes for the clustered village presentation."""
from collections import defaultdict
from math import cos, sin
from random import Random

from compas.datastructures import Mesh
import trimesh

from .geometry import box, from_trimesh, radial
from .lamp import make_lamp
from .materials import LAMP_FILAMENTS, SCENERY_FILAMENTS, STALL_FILAMENTS, preview_color
from .stall import make_stall
from .model import fence_bounds, fence_runs, paving_bounds, rear_terrace, square_bounds, stall_position
from .paving import (HEIGHT as PAVING_HEIGHT, HOLE_FLOOR, PLANTER_TOP_HALF, RIM_OVERHANG,
                     SLAB as PAVING_SLAB, make_planter, paver_cells, planter_center)

SNOW = "#f1f4f5"
SNOW_CAP = preview_color(SCENERY_FILAMENTS["snow_caps"])
BENCH = preview_color(SCENERY_FILAMENTS["bench"])
CREAM = "#e5d4b6"
FIR = "#355b50"
FIR_SHADE = "#244339"
BERRY = "#943f37"
WOOD = "#74543d"
LANTERN_LENS = "#e8ddc8"


def batch(parts):
    """Join visual meshes of each color to keep browser scene messages small."""
    geometry = defaultdict(lambda: ([], []))
    for mesh, color in parts:
        vertices, faces = geometry[color]
        new_vertices, new_faces = mesh.to_vertices_and_faces()
        offset = len(vertices)
        vertices.extend(new_vertices)
        faces.extend([offset+i for i in face] for face in new_faces)
    return [(Mesh.from_vertices_and_faces(v,f), color) for color,(v,f) in geometry.items()]


def tree(x,y,z,height,variant):
    radius=height*.235
    yield radial(x,y,[(z,2.1,2.1),(z+height*.33,1.6,1.6)],8),WOOD
    for tier,(base,width,top) in enumerate(((.18,1,.62),(.34,.84,.76),(.49,.64,.88),(.64,.43,1))):
        r=radius*width
        phase=variant+tier*.23
        yield radial(x,y,[(z+height*base,r,r*.88),(z+height*base+2,r*.94,r*.84),
                          (z+height*top,.6,.6)],9,phase),FIR if tier%2 else FIR_SHADE
        yield radial(x,y,[(z+height*base+3.1,r*.975,r*.865),
                          (z+height*base+5,r*.955,r*.85),
                          (z+height*top+1.1,.4,.4)],9,phase),SNOW_CAP


def villager(x,y,z,coat,hat,height):
    def ring(profile, dx=0, dy=0):
        return radial(x+dx,y+dy,[(z+height*h,height*rx,height*ry) for h,rx,ry in profile],10)
    for dx in (-height*.09,height*.09):
        yield ring([(0,.067,.085),(.24,.055,.06)],dx), "#484248"
    yield ring([(.21,.205,.128),(.52,.15,.114),(.69,.113,.096)]),coat
    for dx in (-height*.178,height*.178):
        yield ring([(.31,.055,.058),(.58,.065,.065)],dx),coat
    yield ring([(.64,.135,.119),(.715,.125,.117)]),hat
    yield ring([(.71,.075,.075),(.77,.102,.094),(.87,.087,.082)]),"#dfb38c"
    yield ring([(.83,.11,.104),(.91,.103,.098),(.985,.045,.046)]),hat
    yield ring([(.974,.036,.036),(1.025,.027,.027)]),CREAM


def scenery(items,p):
    """Place props in the open courts and along the snow lane."""
    terrace=rear_terrace(items,p)
    fences=fence_runs(items,p,"clusters")
    rng=Random(28)

    def ground(y):
        if terrace is None:
            return p.base_height
        if terrace["deck_start_y"] == terrace["slope_start_y"]:
            return p.base_height + (terrace["rise"] if y >= terrace["deck_start_y"] else 0)
        fraction=(y-terrace["slope_start_y"])/(terrace["deck_start_y"]-terrace["slope_start_y"])
        return p.base_height+terrace["rise"]*max(0,min(1,fraction))

    occupied=[h.bounds(p) for h in items]
    occupied.extend(fence_bounds(f,half_width=3) for f in fences)

    def place(x,y,r):
        if x-r<2 or x+r>p.width-2 or y-r<2 or y+r>p.depth-2:
            return False
        if terrace and y-r<terrace["deck_start_y"] and y+r>terrace["slope_start_y"]:
            return False
        if any(x+r>x0 and x-r<x1 and y+r>y0 and y-r<y1 for x0,y0,x1,y1 in occupied):
            return False
        occupied.append((x-r,y-r,x+r,y+r))
        return True

    square=square_bounds(items,p)
    if square is None:
        return
    front=sorted((h for h in items if h.band=="row-1"),key=lambda h:h.x)
    courts=[(front[i].bounds(p)[2]+front[i+1].bounds(p)[0])/2 for i in (2,5,7)]
    lane_y=(max(h.bounds(p)[3] for h in front)+(terrace["slope_start_y"] if terrace else
             min(h.bounds(p)[1] for h in items if h.band!="row-1")))/2
    vertices=[]
    steps=32
    for index in range(steps+1):
        x=6+(p.width-12)*index/steps
        y=lane_y+2.8*sin(index*.47)
        half=5.7+.8*cos(index*.68)
        vertices.extend((x,yy,ground(yy)+.15) for yy in (y-half,y+half))
    yield Mesh.from_vertices_and_faces(vertices,[[2*i,2*i+2,2*i+3,2*i+1] for i in range(steps)]),"#d7d9d6"

    # The printed paving tile: snow-dusted pavers on a thin slab. Props stay at the edges.
    paving=paving_bounds(square)
    yield box(paving[0],paving[1],p.base_height,paving[2],paving[3],p.base_height+PAVING_SLAB),SNOW_CAP
    for xa,ya,xb,yb in paver_cells(paving):
        color=rng.choice(("#d8d8d0","#deddd5","#e3e1d9","#dcdad3"))
        yield box(xa,ya,p.base_height+PAVING_SLAB,xb,yb,p.base_height+PAVING_HEIGHT),color

    def on_paving(x,y):
        return paving[0]<x<paving[2] and paving[1]<y<paving[3]

    def floor(x,y):
        return ground(y)+(PAVING_HEIGHT if on_paving(x,y) else 0)

    # The printed planter in the middle of the square, with a stand-in for the model tree.
    px,py=planter_center(paving)
    planter,hole=make_planter(px,py,p.base_height)
    yield from_trimesh(trimesh.boolean.difference([planter,hole],engine="manifold")),SNOW_CAP
    yield from tree(px,py,p.base_height+HOLE_FLOOR,62,1.3)
    reach=PLANTER_TOP_HALF+RIM_OVERHANG
    occupied.append((px-reach,py-reach,px+reach,py+reach))

    stall_xy = stall_position(square)
    if stall_xy is not None:
        x,y = stall_xy
        occupied.append((x-17,y-11,x+17,y+11))
        for name,part in make_stall().items():
            part.apply_translation([x,y,floor(x,y)])
            yield from_trimesh(part),preview_color(STALL_FILAMENTS[name])

    square_west,square_east=square[0],square[2]
    for i,(x,y,height) in enumerate([
        (courts[0]-2,71,59),(courts[0]+4,99,35),
        (square_west+26,102,69),(square_east-24,107,42),
        (courts[2]+1,76,56),(courts[2]-5,104,34),
        (courts[0]+1,p.depth*.81,53),(courts[2]+5,p.depth*.82,49),
        (p.width*.025,lane_y+5,42),(p.width*.974,lane_y+4,46),
    ]):
        if place(x,y,height*.235+1):
            yield from tree(x,y,floor(x,y),height,i*.6)

    for x,y,coat,hat,height in [
        (courts[0]-10,43,BERRY,"#c2ad81",24),
        (courts[0]+2,33,"#394e5d","#ad6952",17),
        (square_west+24,38,"#466356","#d8bc86",25),
        (square_east-22,44,"#7d544d","#b7c1bd",19),
        (courts[2]+2,42,"#776251","#b55642",24),
        (p.width*.665,lane_y-1,"#6b4141","#c6b078",22),
    ]:
        if place(x,y,height*.22+1):
            yield from villager(x,y,floor(x,y),coat,hat,height)

    x,y=square_east-21,75
    if place(x,y,8):
        z=floor(x,y)
        for lower,r,upper in ((0,5.8,10),(8,4.5,16),(15,3.4,22)):
            yield radial(x,y,[(z+lower,r*.43,r*.43),(z+(lower+upper)/2,r,r),
                              (z+upper,r*.4,r*.4)]),SNOW
        yield radial(x,y,[(z+19.5,3.8,3.8),(z+20.5,3.8,3.8),
                          (z+24,2.6,2.6)],10),"#43464b"
        yield box(x-3.8,y-3.3,z+14.4,x+3.8,y+.5,z+15.6),BERRY
    x,y=square_west+31,lane_y-9
    if place(x,y,10):
        z=floor(x,y)
        for dx in (-7,7):
            yield box(x+dx-1,y-2,z,x+dx+1,y+2,z+5),WOOD
            yield box(x+dx-1,y+1,z,x+dx+1,y+2,z+10),WOOD
        yield box(x-9,y-3,z+4,x+9,y+2,z+5.6),BENCH
        yield box(x-9,y+1,z+7.7,x+9,y+2.2,z+10),BENCH
    lamp_parts=make_lamp()
    for x,y in ((square_west+12,28),(square_east-12,28),
                (p.width*.26,lane_y+11),(p.width*.80,lane_y+11)):
        if place(x,y,5.5):
            z=floor(x,y)
            for name,part in lamp_parts.items():
                mesh=part.copy()
                mesh.apply_translation([x,y,z])
                yield from_trimesh(mesh),LANTERN_LENS if name=="diffuser" else preview_color(LAMP_FILAMENTS[name])
    for _ in range(44):
        x,y=rng.uniform(7,p.width-7),rng.uniform(7,p.depth-7)
        r=rng.uniform(2,5)
        if not square[0]<x<square[2] and abs(y-lane_y)>9 and place(x,y,r*1.8):
            z=ground(y)
            yield radial(x,y,[(z,r*1.8,r),(z+.8,r*1.1,r*.65),(z+1.5,.3,.25)],7),SNOW
