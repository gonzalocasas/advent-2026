"""Nordic Advent Village v0.1 — parametric COMPAS massing study.

Units: millimetres. x along shelf, y towards back, z up.
Run: python village.py               (exports data only)
     python village.py --view        (requires compas & compas_threejs)
The bodies are SOLID MASSING PROXIES, not hollow/print-ready shells.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import json, math, random, argparse
from pathlib import Path

SHELF_W = 1100
BASE_D = 320  # tentative, remeasure available depth
SHELF_H = 250
BASE_H = 12
SEED = 12

@dataclass
class House:
    id: int
    band: str
    x: float
    y: float
    w: float
    d: float
    wall_h: float
    roof_h: float
    roof: str
    tint: str
    # x/y are house footprint centers, z is supplied separately
    @property
    def height(self): return BASE_H + self.wall_h + self.roof_h


def houses():
    rng = random.Random(SEED)
    output = []
    # 12 houses across 1100 mm: 85 mm pitch, 20-40 mm side gaps.
    # Front row is slightly smaller; rear slightly taller for a legible skyline.
    for row, (band, y0) in enumerate((("front", 94), ("back", 226))):
        for i in range(12):
            id = row * 12 + i + 1
            w = [56,62,52,68,59,64,54,61,69,55,62,58][i]
            d = [57,65,61,63,58,66,59,64,62,60,65,58][i]
            # Staggering within each band without crossing the footprint boundaries.
            x = 76 + i * 86 + (5 if row and i%2 else -3 if row else 0)
            y = y0 + rng.choice((-9, -3, 3, 9))
            wall_h = rng.choice((58,65,72,78,84)) + (10 if row else 0)
            roof = "gable" if i not in (3, 8) else "flat"
            roof_h = rng.choice((16,21,25,29)) if roof == "gable" else 5
            if id in (17, 22): wall_h,roof_h,roof = 112,30,"gable"
            output.append(House(id,band,x,y,w,d,wall_h,roof_h,roof,
                                "oak" if id%6 else "white"))
    validate(output)
    return output


def validate(items):
    assert len(items)==24
    for h in items:
        assert h.x-h.w/2>=0 and h.x+h.w/2<=SHELF_W
        assert h.y-h.d/2>=0 and h.y+h.d/2<=BASE_D
        assert h.height<=SHELF_H
    for i,a in enumerate(items):
        for b in items[i+1:]:
            overlap_x = abs(a.x-b.x)<(a.w+b.w)/2+5
            overlap_y = abs(a.y-b.y)<(a.d+b.d)/2+5
            assert not (overlap_x and overlap_y),f"Too close: {a.id},{b.id}"


def box_vertices_faces(xmin,ymin,zmin,xmax,ymax,zmax):
    v=[[xmin,ymin,zmin],[xmax,ymin,zmin],[xmax,ymax,zmin],[xmin,ymax,zmin],
       [xmin,ymin,zmax],[xmax,ymin,zmax],[xmax,ymax,zmax],[xmin,ymax,zmax]]
    f=[[3,2,1,0],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]]
    return v,f


def roof_vertices_faces(h):
    z=BASE_H+h.wall_h; x0=h.x-h.w/2-3; x1=h.x+h.w/2+3
    y0=h.y-h.d/2-3; y1=h.y+h.d/2+3
    if h.roof=='flat': return box_vertices_faces(x0,y0,z,x1,y1,z+h.roof_h)
    mid=(x0+x1)/2; top=z+h.roof_h
    v=[[x0,y0,z],[x1,y0,z],[mid,y0,top],
       [x0,y1,z],[x1,y1,z],[mid,y1,top]]
    f=[[0,1,2],[5,4,3],[0,3,4,1],[0,2,5,3],[1,4,5,2]]
    return v,f


def facade_windows(h):
    """Warm window proxy panels in FRONT plane (negative Y)."""
    y=h.y-h.d/2-0.5
    z0=BASE_H+int(h.wall_h*.39)
    positions=([h.x- h.w*.20,h.x+h.w*.20] if h.w>55 else [h.x])
    for x in positions:
        w=10; ht=16
        yield box_vertices_faces(x-w/2,y-0.7,z0,x+w/2,y,z0+ht)


def to_compas_mesh(vertices_faces):
    from compas.datastructures import Mesh
    return Mesh.from_vertices_and_faces(*vertices_faces)


def view(items):
    from compas.colors import Color
    from compas.geometry import Point
    from compas_threejs.viewer import App
    from compas_threejs.materials import Material
    app=App()
    app.background_color=Color.from_hex('#25272B')
    app.world_axis=False
    app.show_edges=False
    oak=Material(color=Color.from_hex('#C7AE87'),roughness=1)
    white=Material(color=Color.from_hex('#F4EEE3'),roughness=1)
    roofmat=Material(color=Color.from_hex('#E8DCC8'),roughness=1)
    snow=Material(color=Color.from_hex('#F5F6F2'),roughness=1)
    lit=Material(color=Color.from_hex('#FFE3A2'),emissive=Color.from_hex('#FFC36B'),emissive_intensity=1.5)
    app.add_geometry(to_compas_mesh(box_vertices_faces(0,0,0,SHELF_W,BASE_D,BASE_H)),material=snow)
    for h in items:
        body=box_vertices_faces(h.x-h.w/2,h.y-h.d/2,BASE_H,h.x+h.w/2,h.y+h.d/2,BASE_H+h.wall_h)
        app.add_geometry(to_compas_mesh(body),material=white if h.tint=='white' else oak)
        app.add_geometry(to_compas_mesh(roof_vertices_faces(h)),material=roofmat)
        for window in facade_windows(h):
            app.add_geometry(to_compas_mesh(window),material=lit)
    app.camera_position=Point(550,-820,470)
    app.camera_target=Point(550,160,40)
    app.start(show=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--view',action='store_true')
    args=parser.parse_args()
    result=houses()
    here=Path(__file__).resolve().parent
    (here/'layout.json').write_text(json.dumps({
        'units':'mm', 'shelf':{'width':SHELF_W,'height':SHELF_H},
        'base':{'width':SHELF_W,'depth':BASE_D,'height':BASE_H},
        'houses':[asdict(x) for x in result]
    },indent=2))
    print(f'Exported {len(result)} houses to {here / "layout.json"}')
    if args.view: view(result)

if __name__=='__main__': main()
