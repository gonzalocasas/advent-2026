"""Four-piece wireable street lantern, with dimensions in millimetres."""

from math import pi
from pathlib import Path
import json

import compas
import trimesh

from .geometry import box, from_trimesh, radial, to_trimesh
from .materials import LAMP_FILAMENTS, part_record

SILL_Z = 25
DIFFUSER_HEIGHT = 8.6
BORE_DIAMETER = 2.2
SQUARE_PHASE = pi/4


def solid_box(*bounds):
    return to_trimesh(box(*bounds))


def solid_radial(rings,sides=16,phase=0):
    return to_trimesh(radial(0,0,rings,sides,phase))


def square_taper(z0,z1,half_base,half_top):
    # A four-sided radial ring at 45° has radius = half width × sqrt(2).
    root2=2**.5
    return solid_radial([(z0,half_base*root2,half_base*root2),
                         (z1,half_top*root2,half_top*root2)],4,SQUARE_PHASE)


def square_band(z0,z1,outer,inner):
    return trimesh.boolean.difference([
        solid_box(-outer,-outer,z0,outer,outer,z1),
        solid_box(-inner,-inner,z0-.1,inner,inner,z1+.1),
    ],engine="manifold")


def make_lamp():
    # Octagonal plinth with stepped toe, a tapered shaft and turned collars.
    post=solid_radial([
        (0,4.7,4.7),(.8,4.7,4.7),(1.2,4.35,4.35),(2,4.35,4.35),
        (2.4,3.8,3.8),(3.15,3.8,3.8),(3.65,2.85,2.85),(5.65,2.85,2.85),
        (6.1,3.02,3.02),(6.65,3.02,3.02),(7.03,2.46,2.46),
        (18.6,1.93,1.93),(19,2.24,2.24),(19.65,2.24,2.24),
        (20,1.95,1.95),(21.1,1.95,1.95),(21.55,2.33,2.33),
        (22.2,2.33,2.33),(23.8,3.25,3.25),(SILL_Z,3.3,3.3),
    ],8,SQUARE_PHASE)
    sill=solid_box(-3.55,-3.55,24.1,3.55,3.55,SILL_Z)
    post=trimesh.boolean.union([post,sill],engine="manifold")
    radius=BORE_DIAMETER/2
    bore=solid_radial([(-.2,radius,radius),(SILL_Z+.2,radius,radius)])
    notch=solid_box(-1.3,-.65,-.2,1.3,4.9,1.3)
    post=trimesh.boolean.difference([post,bore,notch],engine="manifold")

    top=SILL_Z+DIFFUSER_HEIGHT
    sleeve=trimesh.boolean.difference([
        square_taper(SILL_Z,top,3.2,4.1),
        square_taper(SILL_Z-.1,top+.1,2.4,3.3),
    ],engine="manifold")

    # Each bronze corner bar follows the glazing taper between opaque rails.
    bottom=square_band(SILL_Z-.45,SILL_Z+.85,4.42,3.77)
    upper=square_band(top-.9,top,5.15,4.28)
    bars=[]
    for sx in (-1,1):
        for sy in (-1,1):
            points=[]
            for z,center in ((SILL_Z+.2,3.95),(top-.2,4.92)):
                points.extend((sx*(center+dx),sy*(center+dy),z)
                              for dx in (-.47,.47) for dy in (-.47,.47))
            bars.append(trimesh.convex.convex_hull(points))
    # The lower rail slips around the square sill with 0.22 mm nominal clearance.
    cage=trimesh.boolean.union([bottom,upper,*bars],engine="manifold")

    roof=solid_radial([(top,7.6,7.6),(top+.65,7.6,7.6),
                       (top+1,7.2,7.2),(top+3.2,2.25,2.25),
                       (top+3.65,1,1),(top+4.35,1,1),
                       (top+4.65,.45,.45)],4,SQUARE_PHASE)
    plug=solid_box(-3.02,-3.02,top-.8,3.02,3.02,top+.2)
    cap=trimesh.boolean.union([roof,plug],engine="manifold")
    parts={"post":post,"diffuser":sleeve,"cage":cage,"cap":cap}
    for name,mesh in parts.items():
        if not mesh.is_volume or len(mesh.split())!=1:
            raise ValueError(f"Street lamp {name} is not a single closed solid")
    return parts


def export_lamp(output: Path):
    output.mkdir(parents=True,exist_ok=True)
    parts=make_lamp()
    compas.json_dump({name:from_trimesh(mesh) for name,mesh in parts.items()},
                     output/"assembly.compas.json")
    records=[]
    for name,assembled in parts.items():
        mesh=assembled.copy()
        mesh.apply_translation([0,0,-mesh.bounds[0,2]])
        filename=f"{name}.stl"
        mesh.export(output/filename)
        records.append(part_record(f"street-lamp-{name}",LAMP_FILAMENTS[name],file=filename))
    (output/"print-parts.json").write_text(json.dumps(records,indent=2)+"\n")
